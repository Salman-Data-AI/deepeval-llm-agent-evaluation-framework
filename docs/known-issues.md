# Known issues

Review on 2026-11-29 (DeepEval 4.3.6, Python 3.14 venv). Open items first,
then a log of what has been fixed.

## Open

### Correctness of the evals

1. **Chatbot correctness can't see tools.** `test_chatbot_customreqd.py`'s
   criteria say the bot "should use tools when needed", but the scripts throw
   away `tools_called` (`reply, history, _ = chat(...)`) and evaluate only
   ROLE and CONTENT. **Fix:** pass `tools_called=[ToolCall(name=t["name"], input_parameters=t["args"], output=t["result"]) ...]`
   to the assistant `Turn` and add `MultiTurnParams.TOOLS_CALLED`.

2. **Synthetic goldens are non-reproducible.** `test_agent_synthesized.py`
   regenerates goldens on every run. Save them once
   (`dataset.save_as(...)`) and load them on later runs if you want to compare
   scores over time.

3. **RAG context is global state.** `rag_agent._last_retrieved` is a
   module-level list. That's fine for sequential runs, but if DeepEval runs
   goldens concurrently, traces can pick up another golden's chunks. A
   `contextvars.ContextVar` would be safer.

4. **The `@observe` wrapper is copy-pasted** across 4 eval scripts with small
   differences. One shared helper would stop them drifting apart.

5. **Order `category` is invisible to the agent.** `agent_instrumented.py`
   adds a `category` to each order, but `get_order_status` doesn't return it.
   So "I want to return ORD-2099" (in `test_multipleEvalsTest.py`) can't chain
   order → category → refund policy.

### Data inconsistencies

The same policies disagree across sources. This matters because goldens
written against one source get graded against an agent that reads another:

| Fact | `rag_agent.py` | `policies.txt` / `mcp_server.py` | dicts in agents/chatbot |
|---|---|---|---|
| Standard shipping | 5–7 days | 3–5 days | — |
| Express shipping | $15 | $12.99 | — |
| Electronics window | 15 days *of delivery* | 15 days *of purchase* | 15 days, unopened |
| Food | refund if damaged within 24h | no exceptions | non-returnable |
| Furniture | 30 days | 30 days | chatbot only (agents return "no policy") |

`test_agent_synthesized.py` builds goldens from `policies.txt` and then runs
them against `agent_instrumented.py`, whose dicts have no furniture policy and
no refund-timing details.

### Not yet verified

- The evals haven't been run end-to-end since the fixes below, because `.env`
  had empty API keys. Imports, MCP tool loading, and the call path up to the
  first LLM request were verified.

## Fixed (2026-11-29)

- **Missing dependencies:** added `langchain-mcp-adapters` and `mcp` to
  `requirements.txt` and pinned every package to the installed versions.
- **`nest_asyncio` broke MCP on Python 3.14:** its patched `asyncio.run`
  caused anyio `NoEventLoopError` when the stdio client spawned
  `mcp_server.py`. It was unnecessary (`evals_iterator` is a sync generator),
  so it's been removed.
- **MCP server launched with bare `python`:** this failed where only
  `python3` exists and could pick an interpreter outside the venv. It now uses
  `sys.executable`.
- **`evals/test_TaskCompletion.py` import order:** `sys.path.insert` now runs
  before the agent import.
- **Stale docs and comments:** `rag_agent.py` and `agent_instrumented.py`
  docstrings now match the code. `.env.example` includes `CONFIDENT_API_KEY`.
  README and CLAUDE.md were rewritten, and the concept doc moved to `docs/`.
- **Free trace UI:** added opt-in Arize Phoenix tracing (`tracing.py`,
  [phoenix.md](phoenix.md)), because Confident AI requires a work email.
  The server runs via `uvx` to avoid an `mcp` version conflict.
- **Hygiene:** `.DS_Store` untracked and gitignored. Unused imports, stray
  comments, and trailing blank lines removed from the eval scripts. Added
  `evals/conftest.py` so `pytest` doesn't collect (and run) the eval scripts.
