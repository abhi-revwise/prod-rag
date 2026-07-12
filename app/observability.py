"""Central Logfire setup for end-to-end tracing.

Import `logfire` from this module so all instrumentation flows through one place.
"""

import logfire

from app.config import settings


def setup_observability() -> None:
    """Configure Logfire once, at process start. Safe to skip when disabled."""
    if not settings.observability_enabled:
        return

    # A token enables the Logfire cloud dashboard; without one, Logfire still runs
    # locally and prints traces to the console. `send_to_logfire="if-token-present"`
    # means: only ship to the cloud when a token exists — no interactive login, no
    # network calls, when the token is None.
    logfire.configure(
        token=settings.logfire_token,
        service_name=settings.service_name,
        send_to_logfire="if-token-present",
    )

    # Auto-instrument the Gemini SDK and httpx so LLM/HTTP calls appear as nested
    # spans. Skip gracefully if a helper is missing or its optional dependency
    # isn't installed (Logfire raises RuntimeError in that case).
    for name in ("instrument_google_genai", "instrument_httpx"):
        instrument = getattr(logfire, name, None)
        if instrument is None:
            print(f"[observability] {name} not available; skipping.")
            continue
        try:
            instrument()
        except (RuntimeError, ImportError) as exc:
            print(f"[observability] {name} unavailable ({exc.__class__.__name__}); skipping.")
