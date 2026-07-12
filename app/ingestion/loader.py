"""Load raw markdown documents from disk."""

from pathlib import Path

RAW_DIR = Path("data/raw")


def load_documents(raw_dir: Path = RAW_DIR) -> list[dict]:
    """Read every .md file under raw_dir, returning [{source, text}, ...]."""
    documents = []
    for path in sorted(raw_dir.glob("*.md")):
        text = path.read_text(encoding="utf-8")
        documents.append({"source": path.name, "text": text})
    return documents
