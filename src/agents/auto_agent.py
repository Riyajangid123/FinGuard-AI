

def auto_clear_node(state):
    state["final_report"] = f"Transaction {state['transaction_id']} auto-cleared — low fraud probability ({state['fraud_probability']})."
    state["human_decision"] = "auto_cleared"
    return state


def auto_log_node(state):
    state["human_decision"] = "logged_no_review_needed"
    return state