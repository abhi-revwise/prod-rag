# Production RAG

A production-oriented Retrieval-Augmented Generation system built on the Google GenAI SDK and Gemini embeddings.

## Setup

This project uses [uv](https://docs.astral.sh/uv/) for dependency and environment management.

1. Install dependencies (creates a virtualenv and installs from the lockfile):

   ```bash
   uv sync
   ```

2. Configure your API key by copying the template and filling in your Gemini key:

   ```bash
   cp .env.example .env
   # then edit .env and set GEMINI_API_KEY=your_key_here
   ```

3. Run the smoke test to verify the environment and API access:

   ```bash
   uv run smoke_test.py
   ```

   A successful run prints an embedding vector of length **3072**.

## Documentation

- [Architecture](docs/ARCHITECTURE.md) — how the pipeline is built (components, data flow, config).
- [Roadmap](docs/ROADMAP.md) — what's done and what's planned.
