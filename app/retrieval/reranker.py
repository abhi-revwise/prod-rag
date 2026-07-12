"""Cross-encoder reranking of retrieved candidates with FlashRank."""

from flashrank import Ranker, RerankRequest

from app.config import settings
from app.observability import logfire

# Build the ranker once at module load (it loads an ONNX model on first use).
ranker = Ranker(model_name=settings.rerank_model)


def rerank(query: str, candidates: list[dict]) -> list[dict]:
    """Reorder candidates by true query relevance, keeping the top_k.

    Vector search finds topically-near chunks; the cross-encoder reranker jointly
    scores each query+chunk pair for true relevance, so the best chunks lead.
    """
    with logfire.span("rerank") as span:
        span.set_attribute("num_candidates", len(candidates))
        request = RerankRequest(
            query=query,
            passages=[
                {"id": i, "text": c["text"], "meta": {"source": c["source"]}}
                for i, c in enumerate(candidates)
            ],
        )
        ranked = ranker.rerank(request)
        result = [
            {
                "text": item["text"],
                "source": item["meta"]["source"],
                "score": float(item["score"]),
            }
            for item in ranked[: settings.top_k]
        ]
        span.set_attribute("num_kept", len(result))
        return result
