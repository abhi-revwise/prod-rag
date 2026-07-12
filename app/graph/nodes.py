"""The three node functions of the agentic RAG graph.

Each node is a pure function: it takes the current GraphState and returns a
partial dict that LangGraph merges back into the state.
"""

import json

from google import genai

from app.config import settings
from app.graph.state import GraphState
from app.observability import logfire
from app.retrieval import vector_store
from app.retrieval.embeddings import embed_query
from app.retrieval.reranker import rerank

client = genai.Client(api_key=settings.gemini_api_key)

PLANNER_TEMPLATE = """You are the planner for a Kubernetes Q&A assistant. Decide whether
the user's latest message needs a lookup in the documentation knowledge base.

- Use "retrieve" for anything that asks about Kubernetes concepts, how-tos, or facts.
- Use "direct" for greetings, thanks, small talk, or meta-questions that need no docs.

If the route is "retrieve", also rewrite the message into a standalone question using
the conversation history, resolving pronouns like "it", "that", or "they" to the actual
subject. If the route is "direct", the standalone_question may just repeat the message.

Return ONLY strict JSON, no prose and no code fences:
{{"route": "retrieve" | "direct", "standalone_question": "..."}}

Conversation history:
{history}

User message: {question}"""

GROUNDED_TEMPLATE = """You are a helpful assistant answering questions about Kubernetes.
Answer the question using ONLY the context below. If the answer is not contained
in the context, say "I don't know" — do not use outside knowledge. Use the
conversation history only to understand what the user means, not as a source of facts.

Conversation history:
{history}

Context:
{context}

Question: {question}

Answer:"""

DIRECT_TEMPLATE = """You are a helpful, friendly assistant for a Kubernetes Q&A tool.
Respond conversationally to the user's message. Use the conversation history for
context. This message does not require looking anything up in the documentation.

Conversation history:
{history}

User message: {question}

Answer:"""


def _parse_planner_json(raw: str) -> dict:
    """Strip optional code fences and parse the planner's JSON output."""
    text = raw.strip()
    if text.startswith("```"):
        # Drop the opening fence (optionally ```json) and the closing fence.
        text = text.split("\n", 1)[-1] if "\n" in text else text
        text = text.rsplit("```", 1)[0]
    return json.loads(text)


def planner_node(state: GraphState) -> dict:
    """Classify whether to retrieve and rewrite the question in one LLM call.

    The planner is what makes this agentic — it decides whether retrieval is even
    needed instead of always running it.
    """
    with logfire.span("planner_node") as span:
        prompt = PLANNER_TEMPLATE.format(
            history=state["history"], question=state["question"]
        )
        response = client.models.generate_content(
            model=settings.generation_model,
            contents=prompt,
        )
        try:
            parsed = _parse_planner_json(response.text)
            route = parsed["route"]
            standalone = parsed.get("standalone_question") or state["question"]
            if route not in {"retrieve", "direct"}:
                raise ValueError(f"unexpected route: {route}")
        except (json.JSONDecodeError, KeyError, ValueError):
            # On any parse failure, prefer to look something up rather than miss it.
            route = "retrieve"
            standalone = state["question"]
        span.set_attribute("route", route)
        span.set_attribute("standalone_question", standalone)
        return {"route": route, "standalone_question": standalone}


def retriever_node(state: GraphState) -> dict:
    """Embed the standalone question, search a wide pool, and rerank to top_k."""
    with logfire.span("retriever_node") as span:
        query_vector = embed_query(state["standalone_question"])
        candidates = vector_store.search(query_vector, limit=settings.rerank_candidates)
        reranked = rerank(state["standalone_question"], candidates)
        span.set_attribute("num_candidates", len(candidates))
        span.set_attribute("num_sources", len(reranked))
        return {"context": reranked, "sources": reranked}


def responder_node(state: GraphState) -> dict:
    """Generate the final answer, grounded in context when retrieval happened."""
    with logfire.span("responder_node") as span:
        context = state.get("context") or []
        if context:
            context_text = "\n\n".join(
                f"[{chunk['source']}] {chunk['text']}" for chunk in context
            )
            prompt = GROUNDED_TEMPLATE.format(
                history=state["history"],
                context=context_text,
                question=state["standalone_question"],
            )
        else:
            prompt = DIRECT_TEMPLATE.format(
                history=state["history"], question=state["question"]
            )
        response = client.models.generate_content(
            model=settings.generation_model,
            contents=prompt,
        )
        span.set_attribute("has_context", bool(context))
        span.set_attribute("answer_length", len(response.text))
        return {"answer": response.text}
