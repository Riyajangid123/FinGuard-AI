from typing import TypedDict, Optional

class FraudInvestigationState(TypedDict):
    transaction: dict
    transaction_id: str
    language: str
    fraud_probability: float
    shap_features: list[dict]
    similar_cases: list[dict]
    investigation_notes: str
    final_report: str
    human_decision: Optional[str]   # "approve" / "reject" / None until reviewed