"""Entry point: answer a question from the command line."""

import sys

from app.rag.pipeline import answer

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print('Usage: uv run scripts/query.py "your question"')
        sys.exit(1)

    question = sys.argv[1]
    result = answer(question)

    print("Answer:")
    print(result["answer"])
    print("\nSources:")
    for source in result["sources"]:
        print(f"  - {source['source']} (score={source['score']:.4f})")
