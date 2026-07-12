"""Entry point: ingest all documents into the vector store."""

from app.rag.pipeline import ingest

if __name__ == "__main__":
    ingest()
