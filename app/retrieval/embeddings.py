"""Embed text with Gemini for storage and querying."""

from google import genai
from google.genai import types

from app.config import settings
from app.observability import logfire

client = genai.Client(api_key=settings.gemini_api_key)


def embed_documents(texts: list[str]) -> list[list[float]]:
    """Embed a list of document chunks in batches, returning one vector each."""
    with logfire.span("embed_documents") as span:
        span.set_attribute("num_texts", len(texts))
        span.set_attribute("batch_size", settings.embed_batch_size)
        vectors: list[list[float]] = []
        for start in range(0, len(texts), settings.embed_batch_size):
            batch = texts[start : start + settings.embed_batch_size]
            response = client.models.embed_content(
                model=settings.embedding_model,
                contents=batch,
                # Docs and queries use different task_types because Gemini optimizes
                # each side of the retrieval pair separately.
                config=types.EmbedContentConfig(task_type="RETRIEVAL_DOCUMENT"),
            )
            vectors.extend(embedding.values for embedding in response.embeddings)
        return vectors


def embed_query(text: str) -> list[float]:
    """Embed a single query string, returning one vector."""
    with logfire.span("embed_query") as span:
        span.set_attribute("text_length", len(text))
        response = client.models.embed_content(
            model=settings.embedding_model,
            contents=text,
            config=types.EmbedContentConfig(task_type="RETRIEVAL_QUERY"),
        )
        return response.embeddings[0].values
