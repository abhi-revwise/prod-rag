from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application configuration loaded from environment variables / .env."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    gemini_api_key: str

    # Model selection
    embedding_model: str = "gemini-embedding-001"
    generation_model: str = "gemini-3.5-flash"
    embedding_dim: int = 3072

    # Chunking
    chunk_size: int = 1000
    chunk_overlap: int = 150

    # Embedding / retrieval
    embed_batch_size: int = 50
    top_k: int = 5  # final chunks kept after reranking

    # Reranking
    rerank_candidates: int = 20  # candidates pulled from Qdrant before reranking
    rerank_model: str = "ms-marco-MiniLM-L-12-v2"

    # Conversational memory
    max_history_turns: int = 5

    # Qdrant (local, on-disk)
    qdrant_path: str = "./qdrant_data"
    qdrant_collection: str = "kb_docs"

    # Observability (Pydantic Logfire)
    logfire_token: str | None = None  # optional; enables the Logfire cloud dashboard
    service_name: str = "prod-rag"
    observability_enabled: bool = True


settings = Settings()
