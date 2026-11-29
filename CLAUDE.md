# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

Full documentation lives in `docs/` (start at `docs/README.md`). Current bugs and
inconsistencies are tracked in `docs/known-issues.md`; keep it updated when fixing them.

## Setup

```bash
pip install -r requirements.txt   # versions pinned; DeepEval API changes often
```

`.env` (gitignored):
```
ANTHROPIC_API_KEY=sk-ant-...        # agent LLM (claude-sonnet-4-6)
OPENAI_API_KEY=sk-...               # judge (GPT-4o), chatbot.py, RAG embeddings
PHOENIX_TRACING=1                   # optional: local Phoenix trace UI (docs/phoenix.md)
CONFIDENT_API_KEY=...               # optional; the user can't use Confident AI (work email required)
```

## Running

Always run from the repo root. Eval files are plain scripts, not pytest tests (`evals/conftest.py` stops pytest from collecting them).

```bash
python agent_instrumented.py                 # sanity-check Phase 1 agent (spawns mcp_server.py)
python rag_agent.py                          # sanity-check RAG agent
python chatbot.py                            # interactive chatbot

python evals/test_TracingComponentsTest.py   # TaskCompletion + ToolCorrectness
python evals/test_multipleEvalsTest.py       # PromptAlignment + StepEfficiency + AnswerRelevancy
python evals/test_customMetricEvals.py       # GEval correctness
python evals/test_TaskCompletion.py          # minimal LLMTestCase example
python evals/test_agent_synthesized.py       # Synthesizer goldens → Bias/Toxicity/PII
python evals/test_rag_agent.py               # Precision/Recall/Relevancy/Faithfulness
python evals/test_chatbot.py                 # TurnRelevancy/KnowledgeRetention/Completeness
python evals/test_chatbot_customreqd.py      # ConversationalGEval
```

## Architecture essentials

- Agents (`agent_plain.py`, `agent_instrumented.py`, `rag_agent.py`) use LangChain `create_agent` with `system_prompt=` on `claude-sonnet-4-6`. `chatbot.py` uses the OpenAI API directly with GPT-4o and a manual tool loop.
- `agent_plain.py` is the uninstrumented "before" file shown to students. Keep it free of eval code.
- Agent modules own `CallbackHandler()` + `config={"callbacks": [...]}` and call `update_current_trace(output=...)`. The `@observe` wrapper and copying golden fields onto the trace (`expected_tools`, `expected_output`) happen in the eval scripts, via `get_current_golden()`. Metrics read these from the trace, not the golden.
- `rag_agent.py` forwards retrieved chunks as `retrieval_context` through the module-global `_last_retrieved`.
- `agent_instrumented.py` loads `get_shipping_options` from `mcp_server.py` over stdio at import time (launched with `sys.executable`). MCP tools are async-only, so the agent runs via `asyncio.run(agent.ainvoke(...))`, which is safe because `evals_iterator` is a sync generator. Do not add `nest_asyncio`: on Python 3.14 it breaks the MCP stdio client (anyio `NoEventLoopError`).
- `tracing.py` → `setup_phoenix()` is called after `load_dotenv()` in agent_instrumented/rag_agent/chatbot. It's a no-op unless `PHOENIX_TRACING=1`. Run the Phoenix server with `uvx --from arize-phoenix phoenix serve`. Never `pip install arize-phoenix` into `.venv`: it pulls `mcp>=2` and breaks `langchain-mcp-adapters`.
- Conversational evals use `ConversationalTestCase` + `Turn` with `evaluate()`. `ToolCorrectnessMetric` doesn't work there; use `ConversationalGEval` with `MultiTurnParams.TOOLS_CALLED`.

## Known gotchas

- DeepEval version in `.venv` is 4.3.6 (Python 3.14). An old manual patch to `_make_hashable` for unhashable `ToolMessage`s was needed on 4.0.4. 4.3.6 handles it upstream.
- Policy facts differ between `rag_agent.py`, `policies.txt`/`mcp_server.py`, and the in-code dicts. Check `docs/known-issues.md` before writing goldens.
