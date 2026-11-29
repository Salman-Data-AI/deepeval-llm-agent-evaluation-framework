"""
tracing.py
==========
Opt-in trace export to a local Arize Phoenix UI. No account needed.

Set PHOENIX_TRACING=1 in .env (or your shell) and start the server:

    uvx --from arize-phoenix phoenix serve      # UI at http://localhost:6006

The Phoenix *server* runs in its own uvx environment on purpose: its
dependencies need mcp>=2, which conflicts with langchain-mcp-adapters in this
project. Only the small client libraries live in requirements.txt.

What gets traced:
  - every LangChain run (agent steps, LLM calls, tool calls incl. MCP, retrieval)
  - every OpenAI SDK call: chatbot.py, RAG embeddings, and DeepEval's GPT-4o
    judge calls (handy for reading the judge's reasoning)

This runs alongside DeepEval's own CallbackHandler, which uses a separate
tracer provider, so the eval scores are unaffected.
"""

import os

_configured = False


def setup_phoenix(project_name: str) -> None:
    """Send traces to Phoenix if PHOENIX_TRACING is set. Safe to call twice."""
    global _configured
    if _configured or os.getenv("PHOENIX_TRACING", "").lower() not in ("1", "true", "yes"):
        return

    from phoenix.otel import register
    from openinference.instrumentation.langchain import LangChainInstrumentor
    from openinference.instrumentation.openai import OpenAIInstrumentor

    # Endpoint defaults to http://localhost:6006; override with PHOENIX_COLLECTOR_ENDPOINT.
    tracer_provider = register(project_name=project_name, batch=True, verbose=False)
    LangChainInstrumentor().instrument(tracer_provider=tracer_provider)
    OpenAIInstrumentor().instrument(tracer_provider=tracer_provider)
    _configured = True
