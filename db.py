from src.db.repository import save_case


test_state = {
    "transaction_id": "TEST001",
    "fraud_probability": 0.72,
    "shap_features": [{"feature": "Amount", "impact": 0.3}],
    "investigation_notes": "Test note",
    "final_report": "Test report",
    "human_decision": "approve"
}
save_case(test_state)
print("Saved successfully")