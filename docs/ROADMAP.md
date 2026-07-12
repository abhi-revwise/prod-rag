# Roadmap

The project is built in phases, moving from a working prototype toward a
production-grade RAG system.

> **Status legend:** ✅ done · 🚧 in progress · 📋 proposed
>
> Phases marked **📋 proposed** are suggestions, not commitments — they capture a
> reasonable path to production and are expected to be reordered or rewritten as
> priorities become clear.

## ✅ Phase 0 — Project scaffold

Foundation and environment setup.

- `uv`-managed project on Python 3.12
- `google-genai` + `pydantic-settings` dependencies
- `Settings` config loading `gemini_api_key` from `.env`
- Smoke test verifying live Gemini embedding access
- Secrets hygiene: `.env` git-ignored, `.env.example` template committed

## ✅ Phase 1 — Basic RAG pipeline

An end-to-end retrieve-and-generate loop.

- Markdown loader over `data/raw/`
- Recursive character chunking with overlap
- Gemini embeddings (distinct document / query task types)
- Local on-disk Qdrant vector store (no Docker)
- Grounded generation with an "I don't know" refusal guardrail
- CLI entry points for ingest and query

## 📋 Phase 2 — Evaluation harness *(proposed)*

You can't improve what you can't measure.

- A labeled question/answer set over the knowledge base
- Retrieval metrics (hit rate, MRR / recall@k)
- Answer-quality checks (faithfulness/groundedness, relevance)
- A repeatable `uv run` eval script to catch regressions between changes

## 📋 Phase 3 — Retrieval quality *(proposed)*

Better recall and precision before generation.

- Richer chunk metadata (headings, section, position) in the payload
- Hybrid search (dense + keyword/BM25) and score fusion
- A reranking stage (cross-encoder or Gemini-based) over top candidates
- Chunking strategy tuning driven by the Phase 2 eval numbers

## 📋 Phase 4 — Serving layer *(proposed)*

Expose the pipeline beyond the CLI.

- HTTP API (e.g. FastAPI) with `/ingest` and `/query` endpoints
- Streaming responses and returned source citations
- Request validation and structured error handling

## 📋 Phase 5 — Production hardening *(proposed)*

Reliability, cost, and safety at scale.

- Observability: structured logging, tracing, token/cost accounting
- Caching for embeddings and repeated queries
- Rate limiting, retries, and graceful degradation
- Input/output guardrails (PII handling, prompt-injection defenses)

## 📋 Phase 6 — Deployment & operations *(proposed)*

- Migrate Qdrant from on-disk to a managed/server deployment
- Containerization and CI/CD
- Incremental / scheduled re-ingestion as source documents change
- Secrets management via the deployment platform (not `.env`)

---

Have a different plan in mind? Edit this file — the roadmap is meant to be
rewritten as the project's real priorities emerge.
