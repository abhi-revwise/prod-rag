"""Split loaded documents into overlapping text chunks."""

from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.config import settings


def chunk_documents(documents: list[dict]) -> list[dict]:
    """Split each {source, text} document into smaller {source, text} chunks."""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
    )
    chunks = []
    for doc in documents:
        for piece in splitter.split_text(doc["text"]):
            chunks.append({"source": doc["source"], "text": piece})
    return chunks
