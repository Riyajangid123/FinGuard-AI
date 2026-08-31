from pydantic import BaseModel
from typing import Optional, Any


class TransactionRequest(BaseModel):
    transaction_id: str
    transaction: dict[str, Any]
    language: str = "English" 


class ResumeRequest(BaseModel):
    transaction_id: str
    decision: str  # "approve" or "reject"


class InvestigationResponse(BaseModel):
    transaction_id: str
    fraud_probability: Optional[float] = None
    shap_features: Optional[list[dict]] = None
    similar_cases: Optional[list[dict]] = None
    investigation_notes: Optional[str] = None
    final_report: Optional[str] = None
    human_decision: Optional[str] = None
    status: str  # "auto_cleared" | "awaiting_review" | "completed"