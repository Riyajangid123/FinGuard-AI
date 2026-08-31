from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from langgraph.types import Command

from src.api.schemas import TransactionRequest, ResumeRequest, InvestigationResponse
from src.api.dependencies import get_app_state
from fastapi import Depends
from src.api.auth import verify_api_key

app = FastAPI(title="FinGuard AI - Fraud Investigation API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def startup_event():
    get_app_state()


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.post("/investigate", response_model=InvestigationResponse)
def investigate_transaction(request: TransactionRequest, _: None = Depends(verify_api_key)):
    graph = get_app_state()
    config = {"configurable": {"thread_id": request.transaction_id}}

    initial_state = {
        "transaction": request.transaction,
        "transaction_id": request.transaction_id,
        "language": request.language
    }

    try:
        result = graph.invoke(initial_state, config=config)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Investigation failed: {str(e)}")

    # Check if the graph paused at human_review (interrupt)
    if "__interrupt__" in result:
        return InvestigationResponse(
            transaction_id=request.transaction_id,
            fraud_probability=result.get("fraud_probability"),
            shap_features=result.get("shap_features"),
            similar_cases=result.get("similar_cases"),
            investigation_notes=result.get("investigation_notes"),
            final_report=result.get("final_report"),
            status="awaiting_review",
            language=result.get("language")
        )

    status = "auto_cleared" if result.get("human_decision") == "auto_cleared" else "completed"

    return InvestigationResponse(
        transaction_id=request.transaction_id,
        fraud_probability=result.get("fraud_probability"),
        shap_features=result.get("shap_features"),
        similar_cases=result.get("similar_cases"),
        investigation_notes=result.get("investigation_notes"),
        final_report=result.get("final_report"),
        human_decision=result.get("human_decision"),
        status=status,
        language=result.get("language")
    )


@app.post("/resume", response_model=InvestigationResponse)
def resume_investigation(request: ResumeRequest, _: None = Depends(verify_api_key)):
    graph = get_app_state()
    config = {"configurable": {"thread_id": request.transaction_id}}

    try:
        result = graph.invoke(Command(resume=request.decision), config=config)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Resume failed: {str(e)}")

    return InvestigationResponse(
        transaction_id=request.transaction_id,
        fraud_probability=result.get("fraud_probability"),
        shap_features=result.get("shap_features"),
        similar_cases=result.get("similar_cases"),
        investigation_notes=result.get("investigation_notes"),
        final_report=result.get("final_report"),
        human_decision=result.get("human_decision"),
        status="completed",
        language=result.get("language")
    )