

def retrieval_node(state, search_fn):
    query_parts = [f"{f['feature']}: {f['impact']}" for f in state["shap_features"]]
    query_text = "Transaction with " + ", ".join(query_parts)
    state["similar_cases"] = search_fn(query_text, k=3)
    return state