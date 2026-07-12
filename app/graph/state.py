"""Shared state passed between nodes of the agentic RAG graph."""

from typing import TypedDict


class GraphState(TypedDict):
    """The evolving state threaded through Planner → Retriever → Responder.

    Each node reads what it needs and returns a partial dict that LangGraph
    merges into this state.
    """

    question: str  # the raw user message for this turn
    history: str  # formatted conversation history
    route: str  # planner decision: "retrieve" or "direct"
    standalone_question: str  # history-resolved, self-contained question
    context: list[dict]  # reranked chunks used to ground the answer
    sources: list[dict]  # same chunks, surfaced to the caller as citations
    answer: str  # the final generated answer
