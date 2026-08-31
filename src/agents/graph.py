from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver

from src.agents.state import FraudInvestigationState
from src.agents.detection_node import detection_node
from src.agents.retriever_agent import retrieval_node
from src.agents.investigator_agent import investigator_node
from src.agents.report_agent import report_node
from src.agents.human_review import human_review_node
from src.agents.auto_agent import auto_clear_node, auto_log_node
from src.agents.route_agent import route_after_detection, route_after_report

from src.db.repository import save_case

def persist_node(state):
    save_case(state)
    return state

def build_graph(pipeline, explainer, search_fn):
    graph = StateGraph(FraudInvestigationState)

    graph.add_node("detection", lambda s: detection_node(s, pipeline, explainer))
    graph.add_node("retrieval", lambda s: retrieval_node(s, search_fn))
    graph.add_node("investigator", investigator_node)
    graph.add_node("report", lambda s: report_node(s, language=s.get("language", "English")))
    graph.add_node("human_review", human_review_node)
    graph.add_node("auto_clear", auto_clear_node)
    graph.add_node("auto_log", auto_log_node)
    graph.add_node("persist", persist_node)


    graph.set_entry_point("detection")

    graph.add_conditional_edges(
        "detection",
        route_after_detection,
        {
            "auto_clear": "auto_clear",
            "retrieval": "retrieval"
        }
    )

    graph.add_edge("retrieval", "investigator")
    graph.add_edge("investigator", "report")

    graph.add_conditional_edges(
        "report",
        route_after_report,
        {
            "human_review": "human_review",
            "auto_log": "auto_log"
        }
    )

    graph.add_edge("auto_clear", "persist")
    graph.add_edge("human_review", "persist")
    graph.add_edge("auto_log", "persist")
    graph.add_edge("persist", END)


    graph.add_edge("auto_clear", END)
    graph.add_edge("human_review", END)
    graph.add_edge("auto_log", END)


    checkpointer = MemorySaver()
    return graph.compile(checkpointer=checkpointer)