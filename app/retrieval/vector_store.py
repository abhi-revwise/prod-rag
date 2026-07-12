"""Local, on-disk Qdrant vector store wrapper."""

import atexit

from qdrant_client import QdrantClient
from qdrant_client.models import Distance, PointStruct, VectorParams

from app.config import settings
from app.observability import logfire

client = QdrantClient(path=settings.qdrant_path)

# Close the local client cleanly at exit; otherwise its __del__ runs during
# interpreter shutdown and logs a harmless ImportError.
atexit.register(client.close)


def ensure_collection() -> None:
    """Create the collection if it does not already exist."""
    if not client.collection_exists(settings.qdrant_collection):
        client.create_collection(
            collection_name=settings.qdrant_collection,
            vectors_config=VectorParams(
                size=settings.embedding_dim,
                distance=Distance.COSINE,
            ),
        )


def upsert_chunks(chunks: list[dict], vectors: list[list[float]]) -> None:
    """Store each chunk with its vector and a {text, source} payload."""
    points = [
        PointStruct(
            id=idx,
            vector=vector,
            payload={"text": chunk["text"], "source": chunk["source"]},
        )
        for idx, (chunk, vector) in enumerate(zip(chunks, vectors))
    ]
    client.upsert(collection_name=settings.qdrant_collection, points=points)


def search(query_vector: list[float], limit: int = settings.rerank_candidates) -> list[dict]:
    """Return the `limit` most similar payloads, each with its similarity score.

    Defaults to the wider rerank_candidates pool so a reranker can re-score them
    down to top_k; pass a smaller limit for direct (non-reranked) retrieval.
    """
    with logfire.span("vector_store.search") as span:
        span.set_attribute("limit", limit)
        results = client.query_points(
            collection_name=settings.qdrant_collection,
            query=query_vector,
            limit=limit,
            with_payload=True,
        ).points
        span.set_attribute("num_results", len(results))
        return [{**point.payload, "score": point.score} for point in results]
