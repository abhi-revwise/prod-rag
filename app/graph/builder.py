"""Assemble and compile the agentic RAG graph."""

from langgraph.graph import END, START, StateGraph

from app.graph.nodes import planner_node, responder_node, retriever_node
from app.graph.state import GraphState


def _route_from_planner(state: GraphState) -> str:
    """Read the planner's decision to pick the next node."""
    return "retrieve" if state["route"] == "retrieve" else "direct"


def _build_graph():
    builder = StateGraph(GraphState)
    builder.add_node("planner", planner_node)
    builder.add_node("retriever", retriever_node)
    builder.add_node("responder", responder_node)

    builder.add_edge(START, "planner")
    # Branch on the planner's route: retrieve → retriever, otherwise straight to responder.
    builder.add_conditional_edges(
        "planner",
        _route_from_planner,
        {"retrieve": "retriever", "direct": "responder"},
    )
    builder.add_edge("retriever", "responder")
    builder.add_edge("responder", END)

    return builder.compile()


# Module-level compiled graph, ready to .invoke(...).
graph = _build_graph()
