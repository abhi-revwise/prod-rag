"""End-to-end RAG pipeline: ingest documents and answer questions."""

from google import genai

from app.config import settings
from app.ingestion.chunker import chunk_documents
from app.ingestion.loader import load_documents
from app.retrieval import vector_store
from app.retrieval.embeddings import embed_documents, embed_query

client = genai.Client(api_key=settings.gemini_api_key)

PROMPT_TEMPLATE = """You are a helpful assistant answering questions about Kubernetes.
Answer the question using ONLY the context below. If the answer is not contained
in the context, say "I don't know" — do not use outside knowledge.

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
    sources = vector_store.search(query_vector)

    context = "\n\n".join(
        f"[{source['source']}] {source['text']}" for source in sources
    )
    prompt = PROMPT_TEMPLATE.format(context=context, question=question)

    response = client.models.generate_content(
        model=settings.generation_model,
        contents=prompt,
    )
    return {"answer": response.text, "sources": sources}
