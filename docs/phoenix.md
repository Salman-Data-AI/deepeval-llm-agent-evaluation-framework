# Local trace UI with Arize Phoenix

[Phoenix](https://github.com/Arize-ai/phoenix) is an open-source trace viewer
that runs on your machine and needs no account. In this repo it's the free
alternative to the Confident AI dashboard.

**Phoenix shows what happened** (every LLM call, tool call, retrieval, and
judge call). **DeepEval still produces the scores**, in the terminal and in its
local run files. Scores don't show up in Phoenix.

## 1. Start the server

```bash
uvx --from arize-phoenix phoenix serve
```

Then open http://localhost:6006. Traces are stored in `~/.phoenix/` and
survive restarts.

The server runs through `uvx` in its own isolated environment, not in this
project's `.venv`. Phoenix's server depends on `mcp>=2`, which breaks
`langchain-mcp-adapters` (needs `mcp<2`). Only the small client libraries
(`arize-phoenix-otel` and two OpenInference instrumentors) are in
`requirements.txt`. Don't `pip install arize-phoenix` into `.venv`.

No `uv`? Run `pip install uv`, or use Docker:
`docker run -p 6006:6006 -p 4317:4317 arizephoenix/phoenix`.

## 2. Turn tracing on

In `.env`:

```
PHOENIX_TRACING=1
```

Then run anything as usual:

```bash
python agent_instrumented.py
python evals/test_TracingComponentsTest.py
```

Leave it at `0` (or unset) and nothing is exported. Leave it on while the
server is stopped and you get harmless "failed to export traces" warnings.

## 3. What you'll see

| Phoenix project | Source | Contents |
|---|---|---|
| `shopease-agent` | `agent_instrumented.py` and the Phase 1/safety evals | agent graph steps, Claude calls, `get_order_status` / `get_refund_policy` / MCP `get_shipping_options` |
| `shopease-rag-agent` | `rag_agent.py`, `evals/test_rag_agent.py` | retriever spans with the retrieved chunks, embedding calls, Claude calls |
| `shopease-chatbot` | `chatbot.py` and the chatbot evals | one GPT-4o span per model call, with tool calls and the full message history |

DeepEval's GPT-4o **judge calls** are traced too, because they go through the
OpenAI SDK. They show up as separate traces in the same project, and they're
useful for reading why a metric gave the score it did.

## How it's wired

`tracing.py` holds a `setup_phoenix(project_name)` function. It's called right
after `load_dotenv()` in `agent_instrumented.py`, `rag_agent.py`, and
`chatbot.py`. When `PHOENIX_TRACING` is on, it registers a Phoenix
OpenTelemetry tracer provider and instruments LangChain and the OpenAI SDK.
`agent_plain.py` stays untouched.

This runs side by side with DeepEval's `CallbackHandler`, which keeps its own
private tracer provider, so the eval results are unaffected.

Settings:
- `PHOENIX_COLLECTOR_ENDPOINT`: send traces somewhere other than `localhost` (for example, a Phoenix on another machine).
- To see scores without Phoenix, use `deepeval inspect`, a terminal viewer for the last run in `.deepeval/`.
