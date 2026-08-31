import joblib
from src.ShapeExplainer import ShapeExplainer
from src.rag.retriever import RagRetriever
from src.agents.graph import build_graph

_pipeline = None
_explainer = None
_retriever = None
_graph_app = None


def get_app_state():
    global _pipeline, _explainer, _retriever, _graph_app

    if _graph_app is None:
        print("Loading model, retriever, and building graph...")
        _pipeline = joblib.load("model/fraud_pipeline.pkl")
        _explainer = ShapeExplainer(_pipeline)

        _retriever = RagRetriever()
        _retriever.load_index()

        _graph_app = build_graph(_pipeline, _explainer, _retriever.search)
        print("Startup complete.")

    return _graph_app