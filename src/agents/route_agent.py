

def route_after_detection(state):
    prob = state["fraud_probability"]
    if prob < 0.2:
        return "auto_clear"
    else:
        return "retrieval"


def route_after_report(state):
    prob = state["fraud_probability"]
    if prob >= 0.6:
        return "human_review"
    else:
        return "auto_log"