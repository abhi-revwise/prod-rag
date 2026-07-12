"""End-to-end RAG pipeline: ingest documents and answer questions."""

from google import genai

from app.config import settings
from app.ingestion.chunker import chunk_documents
from app.ingestion.loader import load_documents
from app.retrieval import vector_store
from app.retrieval.embeddings import embed_documents, embed_query
from app.retrieval.reranker import rerank

client = genai.Client(api_key=settings.gemini_api_key)

PROMPT_TEMPLATE = """You are a helpful assistant answering questions about Kubernetes.
Answer the question using ONLY the context below. If the answer is not contained
in the context, say "I don't know" — do not use outside knowledge.

Context:
{context}

Question: {question}

Answer:"""

CONTEXTUALIZE_TEMPLATE = """Given the conversation history and a follow-up message,
rewrite the follow-up into a standalone question that can be understood without the
history. Resolve any references (pronouns like "it", "that", "they") to the actual
subject. Do NOT answer the question — output only the rewritten standalone question.

Conversation history:
{history}

Follow-up message: {question}

Standalone question:"""

CONVERSATIONAL_TEMPLATE = """You are a helpful assistant answering questions about Kubernetes.
Answer the question using ONLY the context below. If the answer is not contained
in the context, say "I don't know" — do not use outside knowledge. Use the
conversation history only to understand what the user means, not as a source of facts.

Conversation history:
{history}

Context:
{context}

Question: {question}

Answer:"""


def ingest() -> None:
    """Load, chunk, embed, and store all documents, printing counts per stage."""
    documents = load_documents()
    print(f"Loaded {len(documents)} documents")

    chunks = chunk_documents(documents)
    print(f"Split into {len(chunks)} chunks")

    vectors = embed_documents([chunk["text"] for chunk in chunks])
    print(f"Embedded {len(vectors)} chunks")

    vector_store.ensure_collection()
    vector_store.upsert_chunks(chunks, vectors)
    print(f"Upserted {len(chunks)} chunks into '{settings.qdrant_collection}'")


def answer(question: str) -> dict:
    """Retrieve relevant chunks and generate a grounded answer with sources."""
    query_vector = embed_query(question)
    sources = vector_store.search(query_vector, limit=settings.top_k)

    context = "\n\n".join(
        f"[{source['source']}] {source['text']}" for source in sources
    )
    prompt = PROMPT_TEMPLATE.format(context=context, question=question)

    response = client.models.generate_content(
        model=settings.generation_model,
        contents=prompt,
    )
    return {"answer": response.text, "sources": sources}


def contextualize(question: str, history_text: str) -> str:
    """Rewrite a follow-up into a standalone question using conversation history.

    Returns the question unchanged when there is no history to resolve against.
    """
    if not history_text.strip():
        return question

    prompt = CONTEXTUALIZE_TEMPLATE.format(history=history_text, question=question)
    response = client.models.generate_content(
        model=settings.generation_model,
        contents=prompt,
    )
    return response.text.strip()


def answer_conversational(question: str, memory) -> dict:
    """Answer a (possibly follow-up) question using history-aware retrieval + reranking."""
    # 1. Resolve the follow-up into a standalone question BEFORE retrieval.
    standalone = contextualize(question, memory.history_text())

    # 2. Retrieve a wide candidate pool, then rerank down to top_k.
    query_vector = embed_query(standalone)
    candidates = vector_store.search(query_vector)  # limit defaults to rerank_candidates
    sources = rerank(standalone, candidates)

    # 3. Generate a grounded answer, giving the model the history for reference.
    context = "\n\n".join(
        f"[{source['source']}] {source['text']}" for source in sources
    )
    prompt = CONVERSATIONAL_TEMPLATE.format(
        history=memory.history_text(),
        context=context,
        question=standalone,
    )
    response = client.models.generate_content(
        model=settings.generation_model,
        contents=prompt,
    )
    answer_text = response.text

    # 4. Record both turns so future follow-ups can resolve against them.
    memory.add_turn("user", question)
    memory.add_turn("assistant", answer_text)

    return {
        "answer": answer_text,
        "sources": sources,
        "rewritten_question": standalone,
    }


def answer_agentic(question: str, memory) -> dict:
    """Answer via the LangGraph agent, which decides whether to retrieve at all."""
    from app.graph.builder import graph
    from app.observability import logfire

    with logfire.span("answer_agentic") as span:
        span.set_attribute("question", question)
        result = graph.invoke({"question": question, "history": memory.history_text()})

        answer_text = result["answer"]
        # Record both turns so future follow-ups can resolve against them.
        memory.add_turn("user", question)
        memory.add_turn("assistant", answer_text)

        span.set_attribute("route", result["route"])
        return {
            "answer": answer_text,
            "sources": result.get("sources", []),
            "route": result["route"],
            "standalone_question": result["standalone_question"],
        }
