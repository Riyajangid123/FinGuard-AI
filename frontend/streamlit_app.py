import streamlit as st
import requests
import json
import os
from dotenv import load_dotenv
import time

load_dotenv()

API_SECRET_KEY = os.getenv("API_SECRET_KEY")
HEADERS = {"x-api-key": API_SECRET_KEY}
API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")


def check_password() -> bool:
    if st.session_state.get("authenticated", False):
        return True

    left, center, right = st.columns([1, 1.2, 1])

    with center:
        st.markdown(
            """
            <div style="text-align:center; margin-top: 60px; margin-bottom: 10px;">
                <span style="font-size: 42px;">🛡️</span>
                <h2 style="margin-bottom:0;">FinGuard AI</h2>
                <p style="color: gray; margin-top:4px;">Fraud Intelligence Dashboard</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        with st.form("login_form", clear_on_submit=False):
            password = st.text_input("Password", type="password", placeholder="Enter access password")
            submitted = st.form_submit_button("🔓 Unlock Dashboard", use_container_width=True, type="primary")

        if submitted:
            correct_password = os.getenv("DASHBOARD_PASSWORD")

            if not correct_password:
                st.error("Server misconfigured: DASHBOARD_PASSWORD not set.")
                return False

            if password == correct_password:
                st.session_state["authenticated"] = True
                with st.spinner("Access granted. Loading dashboard..."):
                    time.sleep(0.6)
                st.rerun()
            else:
                st.session_state["auth_attempts"] = st.session_state.get("auth_attempts", 0) + 1
                st.error("❌ Incorrect password. Please try again.")

                if st.session_state["auth_attempts"] >= 3:
                    st.warning("Multiple failed attempts. Double-check your access credentials.")

        st.markdown(
            """
            <div style="text-align:center; margin-top: 20px; color: gray; font-size: 13px;">
                Portfolio demo — request access from the project owner.
            </div>
            """,
            unsafe_allow_html=True,
        )

    return False


st.set_page_config(page_title="FinGuard AI", page_icon="🛡️", layout="wide")

# ---------------------------------------------------------------------------
# Gate the entire app behind the password screen
# ---------------------------------------------------------------------------
if not check_password():
    st.stop()

# ---------------------------------------------------------------------------
# Session state setup
# ---------------------------------------------------------------------------
if "result" not in st.session_state:
    st.session_state.result = None
if "transaction_id" not in st.session_state:
    st.session_state.transaction_id = None

# ---------------------------------------------------------------------------
# Sidebar — input
# ---------------------------------------------------------------------------
st.sidebar.title("🛡️ FinGuard AI")
st.sidebar.caption("Fraud Intelligence System")

language = st.sidebar.selectbox("Report language", ["English", "Hindi", "Spanish", "French", "Arabic"])

st.sidebar.subheader("Submit a transaction")

input_mode = st.sidebar.radio("Input method", ["Upload JSON file", "Paste JSON"])

transaction_payload = None

if input_mode == "Upload JSON file":
    uploaded_file = st.sidebar.file_uploader("Transaction JSON", type=["json"])
    if uploaded_file is not None:
        try:
            transaction_payload = json.load(uploaded_file)
        except Exception as e:
            st.sidebar.error(f"Invalid JSON: {e}")
else:
    pasted_json = st.sidebar.text_area("Paste transaction JSON", height=200)
    if pasted_json.strip():
        try:
            transaction_payload = json.loads(pasted_json)
        except Exception as e:
            st.sidebar.error(f"Invalid JSON: {e}")

investigate_clicked = st.sidebar.button("🔍 Investigate Transaction", type="primary", use_container_width=True)

st.sidebar.divider()
st.sidebar.caption("Backend: " + API_BASE_URL)

if st.sidebar.button("🔒 Log out", use_container_width=True):
    st.session_state["authenticated"] = False
    st.rerun()

# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------
st.title("Fraud Investigation Dashboard")
st.caption("ML detection + SHAP explainability + multi-agent investigation, with human-in-the-loop review.")

# ---------------------------------------------------------------------------
# Trigger investigation
# ---------------------------------------------------------------------------
if investigate_clicked:
    if not transaction_payload:
        st.sidebar.error("Provide a valid transaction JSON first.")
    else:
        tx_id = transaction_payload.get("transaction_id")
        tx_data = transaction_payload.get("transaction")

        payload = {
                "transaction_id": tx_id,
                "transaction": tx_data,
                "language": language
            }

        if not tx_id or not tx_data:
            st.sidebar.error("JSON must contain 'transaction_id' and 'transaction' keys.")
        else:
            with st.spinner("Running detection, retrieval, and investigation agents..."):
                try:
                    response = requests.post(
                        f"{API_BASE_URL}/investigate",
                        json=payload,
                        headers=HEADERS,
                        timeout=60
                    )
                    st.write("Request payload:")
                    st.json(payload)

                    st.write("Status:", response.status_code)
                    st.write("Backend response:")
                    st.code(response.text)

                    response.raise_for_status()
                    st.session_state.result = response.json()
                    st.session_state.transaction_id = tx_id
                except requests.exceptions.RequestException as e:
                    st.error(f"Request failed: {e}")

# ---------------------------------------------------------------------------
# Display result
# ---------------------------------------------------------------------------
result = st.session_state.result

if result is None:
    st.info("Submit a transaction from the sidebar to begin an investigation.")
else:
    prob = result.get("fraud_probability")
    status = result.get("status")

    col1, col2, col3 = st.columns(3)
    col1.metric("Transaction ID", result.get("transaction_id", "—"))
    col2.metric("Fraud Probability", f"{prob:.2%}" if prob is not None else "—")

    status_labels = {
        "auto_cleared": "🟢 Auto-cleared",
        "awaiting_review": "🟡 Awaiting human review",
        "completed": "✅ Completed",
    }
    col3.metric("Status", status_labels.get(status, status))

    st.divider()

    # --- SHAP feature importance ---
    if result.get("shap_features"):
        st.subheader("Top contributing factors (SHAP)")
        shap_features = result["shap_features"]
        chart_data = {f["feature"]: f["impact"] for f in shap_features}
        st.bar_chart(chart_data)

    # --- Similar past cases ---
    if result.get("similar_cases"):
        st.subheader("Similar past cases")
        for case in result["similar_cases"]:
            st.markdown(f"- {case.get('text', case)}")

    # --- Investigation notes ---
    if result.get("investigation_notes"):
        st.subheader("Investigator agent notes")
        st.write(result["investigation_notes"])

    # --- Final report ---
    if result.get("final_report"):
        st.subheader("Final report")
        st.info(result["final_report"])

    # --- Human-in-the-loop review ---
    if status == "awaiting_review":
        st.divider()
        st.subheader("⚖️ Human review required")
        st.write("This transaction was flagged as high-risk. Review the report above and make a decision.")

        rcol1, rcol2 = st.columns(2)
        with rcol1:
            if st.button("✅ Approve (mark as legitimate)", use_container_width=True):
                with st.spinner("Recording decision..."):
                    try:
                        resp = requests.post(
                            f"{API_BASE_URL}/resume",
                            json={"transaction_id": st.session_state.transaction_id, "decision": "approve"},
                            headers=HEADERS,
                            timeout=60
                        )
                        resp.raise_for_status()
                        st.session_state.result = resp.json()
                        st.rerun()
                    except requests.exceptions.RequestException as e:
                        st.error(f"Request failed: {e}")

        with rcol2:
            if st.button("🚫 Reject (confirm as fraud)", use_container_width=True):
                with st.spinner("Recording decision..."):
                    try:
                        resp = requests.post(
                            f"{API_BASE_URL}/resume",
                            json={"transaction_id": st.session_state.transaction_id, "decision": "reject"},
                            headers=HEADERS,
                            timeout=60
                        )
                        resp.raise_for_status()
                        st.session_state.result = resp.json()
                        st.rerun()
                    except requests.exceptions.RequestException as e:
                        st.error(f"Request failed: {e}")

    elif result.get("human_decision"):
        st.divider()
        decision = result["human_decision"]
        if decision == "approve":
            st.success("✅ This case was reviewed and approved (marked legitimate).")
        elif decision == "reject":
            st.error("🚫 This case was reviewed and rejected (confirmed fraud).")
        elif decision == "auto_cleared":
            st.success("🟢 This transaction was auto-cleared — no review needed.")
        elif decision == "logged_no_review_needed":
            st.info("📋 This case was logged for records — below the human review threshold.")

    with st.expander("Raw response JSON"):
        st.json(result)