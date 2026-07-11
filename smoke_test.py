from google import genai

from app.config import settings


def main() -> None:
    client = genai.Client(api_key=settings.gemini_api_key)
    result = client.models.embed_content(
        model="gemini-embedding-001",
        contents="Kubernetes is a container orchestration platform.",
    )
    values = result.embeddings[0].values
    print(f"Embedding length: {len(values)}")
    print(f"First 5 values: {values[:5]}")


if __name__ == "__main__":
    main()
