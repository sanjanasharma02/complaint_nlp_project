import streamlit as st
import pandas as pd
import re
import io
st.markdown("""
<style>
/* App background */
.main {
    background-color: #f5f7fb;
}

/* Title */
h1 {
    color: #1f2937;
    font-weight: 700;
}

/* Card style */
.card {
    background-color: white;
    padding: 20px;
    border-radius: 14px;
    box-shadow: 0 8px 20px rgba(0,0,0,0.06);
    margin-bottom: 20px;
}

/* Section header */
.section-title {
    font-size: 22px;
    font-weight: 600;
    margin-bottom: 12px;
    color: #111827;
}

/* Badge */
.badge {
    display: inline-block;
    padding: 6px 12px;
    border-radius: 999px;
    background-color: #eef2ff;
    color: #3730a3;
    font-size: 14px;
    font-weight: 600;
}

/* Solution box */
.solution {
    background-color: #ecfeff;
    border-left: 6px solid #06b6d4;
    padding: 14px;
    border-radius: 10px;
}

/* Footer */
.footer {
    text-align: center;
    color: #6b7280;
    font-size: 14px;
    margin-top: 40px;
}
</style>
""", unsafe_allow_html=True)


st.set_page_config(page_title="Complaint Resolution Platform", layout="wide")

st.title("Customer Complaint Analysis & Solution App")
st.write("Upload a CSV file and get intelligent, explainable complaint solutions.")

# ---------------- LOGIC ---------------- #

KEYWORDS = {
    "Credit Report Issue": ["credit", "report", "score", "dispute"],
    "Payment Issue": ["payment", "refund", "charged", "unauthorized"],
    "Debt Collection Issue": ["debt", "collection", "collector"],
    "Account Issue": ["account", "login", "blocked"]
}

SOLUTIONS = {
    "Credit Report Issue": "Check your credit report and raise a dispute with the credit bureau.",
    "Payment Issue": "Verify transaction details and contact customer support with proof.",
    "Debt Collection Issue": "Request written validation of the debt and avoid verbal commitments.",
    "Account Issue": "Contact bank support to verify and correct account details.",
    "General Complaint": "Escalate the issue via official grievance channels."
}

ACTIONS = {
    "Credit Report Issue": [
        "Download credit report from all bureaus",
        "Identify incorrect entries",
        "Submit online dispute with proof",
        "Track resolution within 30 days"
    ],
    "Payment Issue": [
        "Collect transaction ID and statement",
        "Contact bank/merchant support",
        "Escalate if unresolved",
        "Block card if fraud suspected"
    ],
    "Debt Collection Issue": [
        "Ask for written debt validation",
        "Do not agree verbally",
        "Maintain communication records",
        "File complaint if harassment continues"
    ],
    "Account Issue": [
        "Verify identity with bank",
        "Reset credentials securely",
        "Check for suspicious activity",
        "Update contact information"
    ]
}

def analyze_complaint(text):
    text_l = text.lower()
    matches = {}

    for cat, kws in KEYWORDS.items():
        found = [w for w in kws if re.search(rf"\b{w}\b", text_l)]
        if found:
            matches[cat] = found

    if matches:
        best = max(matches.items(), key=lambda x: len(x[1]))
        category = best[0]
        keywords = best[1]
        confidence = min(0.5 + 0.12 * len(keywords), 0.95)
    else:
        category = "General Complaint"
        keywords = []
        confidence = 0.55

    return category, confidence, SOLUTIONS[category], keywords

def generate_email(text, category):
    return f"""Subject: Complaint regarding {category}

Dear Support Team,

I am facing the following issue:

{text}

I request you to please investigate and resolve this matter at the earliest.

Regards,
Customer
"""

# ---------------- UI ---------------- #

uploaded_file = st.file_uploader("Upload CSV file", type=["csv"])

if uploaded_file:
    df = pd.read_csv(uploaded_file)
    st.success("File loaded successfully!")
    st.subheader("Data Preview")
    st.dataframe(df.head())

    text_col = st.selectbox("Select the complaint text column", df.columns)

    complaints = df[text_col].dropna().astype(str)

    st.divider()
    st.subheader("Sample Complaints with Suggested Solutions")

    for i, text in enumerate(complaints.head(3)):
        category, conf, solution, kws = analyze_complaint(text)

        st.markdown(f"### Complaint {i+1}")
        st.write(text)

        st.write(f"🟡 **Category:** {category}")
        st.write(f"📊 **Confidence:** {int(conf*100)}%")

        if kws:
            st.write("🔎 **Matched keywords:**", ", ".join(kws))

        st.success(f"💡 **Suggested Solution:** {solution}")

        st.write("✅ **Action Checklist:**")
        for step in ACTIONS.get(category, ["Contact support for assistance."]):
            st.checkbox(step, key=f"{i}_{step}")

        email = generate_email(text, category)
        st.text_area("📧 Auto Email Template", value=email, height=150)

        st.download_button(
            "Download Email",
            email,
            file_name=f"complaint_{i+1}_email.txt"
        )

        st.divider()

    if st.button("Generate Bulk Suggestions (first 500)"):
        rows = []
        for txt in complaints.head(500):
            cat, conf, sol, kws = analyze_complaint(txt)
            rows.append({
                "complaint": txt,
                "category": cat,
                "confidence": conf,
                "solution": sol,
                "matched_keywords": ";".join(kws)
            })

        out_df = pd.DataFrame(rows)
        csv = out_df.to_csv(index=False).encode("utf-8")

        st.download_button(
            "Download Bulk Solutions CSV",
            csv,
            "complaint_solutions.csv",
            "text/csv"
        )
