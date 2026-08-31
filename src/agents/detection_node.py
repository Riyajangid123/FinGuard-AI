from src.ShapeExplainer import ShapeExplainer
import pandas as pd

def detection_node(state, pipeline, explainer: ShapeExplainer):
    df = pd.DataFrame([state["transaction"]])
    prob = pipeline.predict_proba(df)[0][1]
    shap_result = explainer.explain(df, top_n=5)[0]

    state["fraud_probability"] = round(float(prob), 4)
    state["shap_features"] = shap_result
    return state