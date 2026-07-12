"""Interactive chat REPL with conversational memory over the RAG pipeline."""

import logging

# Quiet the SDK/HTTP INFO logs so they don't interleave with the REPL prompt.
for noisy in ("httpx", "google_genai", "flashrank"):
    logging.getLogger(noisy).setLevel(logging.WARNING)

from app.memory.conversation import ConversationMemory
from app.rag.pipeline import answer_conversational


def main() -> None:
    memory = ConversationMemory()
    print("RAG chat — type 'exit' or 'quit' to stop.\n")

    while True:
        try:
            question = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            break

        if question.lower() in {"exit", "quit"}:
            break
        if not question:
            continue

        result = answer_conversational(question, memory)

        print(f"\n[rewritten question] {result['rewritten_question']}")
        print(f"\nAssistant: {result['answer']}")
        print("\nSources:")
        for source in result["sources"]:
            print(f"  - {source['source']} (rerank score={source['score']:.4f})")
        print()


if __name__ == "__main__":
    main()
