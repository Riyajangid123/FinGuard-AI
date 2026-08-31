from langgraph.types import interrupt

def human_review_node(state):
    decision = interrupt({
        "message": "Please review this fraud case and approve or reject.",
        "transaction_id": state["transaction_id"],
        "fraud_probability": state["fraud_probability"],
        "report": state["final_report"]
    })
    state["human_decision"] = decision
    return state