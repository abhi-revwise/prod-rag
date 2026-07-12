"""Streamlit chat UI for the agentic RAG pipeline.

Thin presentation layer only: it calls the existing answer_agentic() and reuses
ConversationMemory + setup_observability(). No RAG logic lives here.
"""

import streamlit as st

from app.memory.conversation import ConversationMemory
from app.observability import setup_observability
from app.rag.pipeline import answer_agentic


@st.cache_resource
def _init_observability():
    """Configure Logfire exactly once, even though Streamlit reruns the script."""
    setup_observability()
    return True


def _is_quota_error(exc: Exception) -> bool:
    """Detect Gemini free-tier rate-limit / quota errors from the exception text."""
    text = str(exc).lower()
    return "429" in text or "resource_exhausted" in text or "quota" in text


def _render_assistant_turn(result: dict) -> None:
    """Render one assistant reply: answer, route badge, rewrite, and sources."""
    st.markdown(result["answer"])

    route = result.get("route", "unknown")
    st.caption(f"🧭 route: **{route}**")

    # Only surface the rewrite when the planner actually changed the question.
    standalone = result.get("standalone_question")
    if standalone and standalone != result.get("question"):
        st.caption(f"🔎 searched for: _{standalone}_")

    sources = result.get("sources") or []
    if sources:
        with st.expander(f"Sources ({len(sources)})"):
            for source in sources:
                st.write(f"- `{source['source']}` — rerank score {source['score']:.4f}")


# --- One-time init -----------------------------------------------------------
_init_observability()

st.set_page_config(page_title="Production RAG", page_icon="🤖")

# Persist a single memory + message log across Streamlit reruns.
if "memory" not in st.session_state:
    st.session_state.memory = ConversationMemory()
if "messages" not in st.session_state:
    st.session_state.messages = []  # list of {"role", "content"(str) | "result"(dict)}

# --- Sidebar -----------------------------------------------------------------
with st.sidebar:
    st.title("Production RAG")
    st.write("Agentic Kubernetes Q&A — planner decides whether to retrieve, then answers from your docs.")
    if st.button("Clear conversation"):
        st.session_state.memory = ConversationMemory()
        st.session_state.messages = []
        st.rerun()

# --- Replay prior messages on each rerun -------------------------------------
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        if message["role"] == "user":
            st.markdown(message["content"])
        else:
            _render_assistant_turn(message["result"])

# --- Handle new input --------------------------------------------------------
if question := st.chat_input("Ask about Kubernetes..."):
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        try:
            result = answer_agentic(question, st.session_state.memory)
            result["question"] = question  # for the rewrite comparison above
            _render_assistant_turn(result)
            st.session_state.messages.append({"role": "assistant", "result": result})
        except Exception as exc:  # keep the app alive on any pipeline error
            if _is_quota_error(exc):
                st.warning(
                    "Gemini daily free-tier quota hit — resets at midnight Pacific. "
                    "(This is exactly what the Phase 4b gateway will fix.)"
                )
            else:
                st.error(f"Something went wrong: {exc}")
