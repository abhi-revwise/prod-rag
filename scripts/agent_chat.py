"""Interactive REPL over the agentic LangGraph pipeline (Planner/Retriever/Responder)."""

import logging

# Quiet the SDK/HTTP INFO logs so they don't interleave with the REPL prompt.
for noisy in ("httpx", "google_genai", "flashrank"):
    logging.getLogger(noisy).setLevel(logging.WARNING)

from app.observability import setup_observability
from app.memory.conversation import ConversationMemory
from app.rag.pipeline import answer_agentic


def main() -> None:
    # Configure Logfire once, before the graph runs, so every turn is traced.
    setup_observability()

    memory = ConversationMemory()
    print("Agentic RAG chat — type 'exit' or 'quit' to stop.\n")

    while True:
        try:
            question = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            break

        if question.lower() in {"exit", "quit"}:
            break
        if not question:
            continue

        result = answer_agentic(question, memory)

        print(f"\n[route] {result['route']}")
        print(f"[standalone question] {result['standalone_question']}")
        print(f"\nAssistant: {result['answer']}")
        if result["sources"]:
            print("\nSources:")
            for source in result["sources"]:
                print(f"  - {source['source']} (rerank score={source['score']:.4f})")
        else:
            print("\n(no retrieval — direct response)")
        print()


if __name__ == "__main__":
    main()
