import streamlit as st
import re

# --- Configuration ---
st.set_page_config(
    page_title="Password Strength Checker",
    page_icon="🔐",
    layout="centered"
)

# --- Common password blacklist (expandable) ---
COMMON_PASSWORDS = {
    "123456", "password", "123456789", "12345678", "12345", "1234567", "qwerty",
    "abc123", "111111", "123123", "admin", "letmein", "welcome", "password1"
}

# --- Password evaluation logic ---
def evaluate_password(pw: str):
    pw_lower = pw.lower()
    length = len(pw)
    suggestions = []
    score = 0

    # length
    if length >= 8:
        score += 1
    else:
        suggestions.append("Use at least 8 characters (12+ is better).")
    if length >= 12:
        score += 1

    # character variety
    if re.search(r"[a-z]", pw): score += 1
    else: suggestions.append("Add lowercase letters.")
    if re.search(r"[A-Z]", pw): score += 1
    else: suggestions.append("Add uppercase letters.")
    if re.search(r"\d", pw): score += 1
    else: suggestions.append("Add numbers (0–9).")
    if re.search(r"[^A-Za-z0-9]", pw): score += 1
    else: suggestions.append("Add special characters (e.g. !@#$%).")

    # Penalize for repetitive characters
    if re.search(r"(.)\1{2,}", pw):
        suggestions.append("Avoid using repetitive characters (e.g. 'aaa', '111').")
        score = max(0, score - 1)

    # Penalize for sequential characters
    for i in range(len(pw_lower) - 2):
        if pw_lower[i:i+3] in "abcdefghijklmnopqrstuvwxyz" or pw_lower[i:i+3] in "0123456789":
            suggestions.append("Avoid using sequential characters (e.g. 'abc', '123').")
            score = max(0, score - 1)
            break

    # common passwords
    if pw_lower in COMMON_PASSWORDS:
        suggestions.insert(0, "❌ This is a common password — do NOT use it.")
        score = min(score, 1)

    # percentage score
    max_score = 6
    percent = int((score / max_score) * 100)

    # strength label
    if pw_lower in COMMON_PASSWORDS or score <= 1:
        label = "Very Weak"
    elif score <= 3:
        label = "Weak"
    elif score <= 4:
        label = "Medium"
    else:
        label = "Strong"

    return {"score": score, "label": label, "suggestions": suggestions, "percent": percent, "length": length}

# --- UI ---
st.markdown(
    """
    <h1 style='text-align: center; color: #2E86C1;'>🔐 Password Strength Checker</h1>
    <p style='text-align: center; color: gray;'>
        Test your password’s strength and get tips to improve it.<br>
        <b>Note:</b> This app runs locally. Your password is never stored or sent.
    </p>
    """,
    unsafe_allow_html=True
)

with st.form("password_form"):
    pwd = st.text_input("Enter a password to test:", type="password")
    submitted = st.form_submit_button("Check Strength")

if submitted and pwd:
    result = evaluate_password(pwd)

    # Show strength score + progress bar in columns
    col1, col2 = st.columns([1, 2])
    with col1:
        st.metric("Strength", result["label"], f"{result['score']}/6")
    with col2:
        st.progress(result["percent"])

    # Feedback box
    if result["label"] in ["Very Weak", "Weak"]:
        st.error("❌ Your password is weak. See suggestions below.")
    elif result["label"] == "Medium":
        st.warning("⚠ Your password is medium. Could be stronger.")
    else:
        st.success("✅ Your password is strong!")

    # Suggestions
    st.markdown("### 💡 Suggestions")
    if result["suggestions"]:
        for s in result["suggestions"]:
            st.markdown(f"- 🔹 {s}")
    else:
        st.markdown("- ✅ No suggestions — looks good!")

    # Extra info
    st.markdown("---")
    st.write(f"🔢 Length: *{result['length']} characters*")
    st.caption("Tip: Use a passphrase (3–4 random words) or a password manager for unique, strong passwords.")

elif submitted and not pwd:
    st.error("Please enter a password.")

else:
    st.info("👆 Type a password and click 'Check Strength' to evaluate it.")

# 