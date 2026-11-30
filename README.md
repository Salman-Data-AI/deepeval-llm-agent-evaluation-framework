# DeepEval LLM & Agent Evaluation Framework

![Cover](docs/diagrams/DeepEval%20Agent%20Evaluation%20Framework%20-%20Cover%20Diagram.png)

An evaluation harness for **tool-using agents, RAG pipelines and multi-turn
chatbots**, built with [DeepEval](https://github.com/confident-ai/deepeval),
LangChain, Claude, GPT-4o, MCP and (optionally) Arize Phoenix.

The systems under test are three small customer-support apps for a fictional
online store, **ShopEasy**. Each one is paired with eval scripts that score it
with LLM-as-a-judge metrics (GPT-4o) and rule-based checks, at both the
end-to-end and the component (trace/span) level.

> **Status:** a teaching/demo project, not a production system. See
> [Project status & limitations](#project-status--limitations).

---

## Why evaluate LLM systems?

LLM apps fail in ways that unit tests don't catch. The answer can sound
confident and still be wrong, the agent can call the wrong tool or take extra
steps, a RAG answer can ignore what it retrieved, or a chatbot can forget what
the user said two turns earlier. This repo shows how to measure those failures
in a repeatable way:

- **Goldens** (inputs plus optional expected outputs/tools) define what "good" looks like.
- **Tracing** records every LLM call, tool call and retrieval, so you can score individual steps as well as the final answer.
- **Metrics** turn each trace into a score from 0 to 1, a pass/fail result against a threshold, and a written reason.

New to evals? Start with [docs/why-ai-evals.md](docs/why-ai-evals.md).

---

## Systems under test

| # | System | File | LLM | What it does |
|---|---|---|---|---|
| 1a | **Baseline agent** | `agent_plain.py` | Claude Sonnet 4.6 | LangChain tool-calling agent (`get_order_status`, `get_refund_policy`), with **no eval code** (the "before") |
| 1b | **Instrumented agent** | `agent_instrumented.py` | Claude Sonnet 4.6 | Same agent with a DeepEval `CallbackHandler`, plus `get_shipping_options` loaded from an **MCP server** over stdio (the "after") |
| 2 | **RAG agent** | `rag_agent.py` | Claude Sonnet 4.6 | Retrieves the top 3 of 9 policy docs (OpenAI `text-embedding-3-small`, in-memory vector store) and passes them on as `retrieval_context` |
| 3 | **Multi-turn chatbot** | `chatbot.py` | GPT-4o | Raw OpenAI function calling with a hand-written tool loop and conversation history |

Comparing `agent_plain.py` with `agent_instrumented.py` shows how little code
it takes to make an agent evaluable.

---

## Architecture

![Architecture](docs/diagrams/DeepEval%20Agent%20Evaluation%20Framework%20-%20Architecture%20Diagram.png)

How one traced eval run flows:

```
evals/<script>.py
  dataset.evals_iterator(metrics=[...])      ← loops over goldens
    @observe(name="support_agent")           ← top-level trace
    def support_agent(input):
        golden = get_current_golden()
        update_current_trace(expected_tools=..., expected_output=...)
        return agent_instrumented.support_agent(input)
                   │
                   ▼
    agent.ainvoke(..., config={"callbacks": [CallbackHandler()]})
                   │   ← LLM + tool spans captured automatically
                   ▼
    update_current_trace(output=reply[, retrieval_context=chunks])
                   │
                   ▼
    Metrics score the trace → judge model (GPT-4o) → score + reason
```

Design choices:

- **Agents stay test-free.** The `@observe` wrapper and golden handling live in the eval scripts, so the agent modules only own their `CallbackHandler` and `update_current_trace(output=...)`.
- **Cross-vendor judging.** The agents run on Claude and the judge is GPT-4o, so a model isn't grading its own output. The chatbot is the exception: GPT-4o judges GPT-4o.
- **Offline business data.** Orders and policies are hard-coded in memory. The only network calls are to the LLM and embedding APIs.

More detail is in [docs/architecture.md](docs/architecture.md).

---

## Evaluation coverage

| Script | System | Metrics | Type |
|---|---|---|---|
| `test_TracingComponentsTest.py` | Instrumented agent | Task Completion, Tool Correctness | Component-level, traced |
| `test_multipleEvalsTest.py` | Instrumented agent | Prompt Alignment, Step Efficiency, Answer Relevancy | Reference-free |
| `test_customMetricEvals.py` | Instrumented agent | GEval "Correctness" vs `expected_output` | Custom criteria |
| `test_TaskCompletion.py` | Instrumented agent | Task Completion on a single `LLMTestCase` | Minimal end-to-end |
| `test_agent_synthesized.py` | Instrumented agent | Bias, Toxicity, PII Leakage | Safety, on Synthesizer-generated goldens |
| `test_rag_agent.py` | RAG agent | Contextual Precision, Contextual Recall, Answer Relevancy, Faithfulness | Retrieval and generation |
| `test_chatbot.py` | Chatbot | Turn Relevancy, Knowledge Retention, Conversation Completeness | Multi-turn |
| `test_chatbot_customreqd.py` | Chatbot | ConversationalGEval "Correctness" | Multi-turn, custom criteria |

Thresholds range from 0.5 to 0.8 depending on the metric. Tool Correctness is
rule-based (it matches tool names); the other metrics use an LLM judge. The
per-script goldens are listed in [docs/evals-catalog.md](docs/evals-catalog.md),
and what each metric requires is in
[docs/metrics-reference.md](docs/metrics-reference.md).

---

## Tech stack

| Layer | Tools |
|---|---|
| Evaluation | DeepEval 4.3.6 (metrics, tracing, `EvaluationDataset`, Synthesizer) |
| Agent LLM | Anthropic `claude-sonnet-4-6` via `langchain-anthropic` |
| Judge / chatbot / embeddings | OpenAI GPT-4o, `text-embedding-3-small` |
| Agent framework | LangChain 1.x `create_agent`, LangGraph |
| Tool protocol | MCP (`mcp` + `langchain-mcp-adapters`, stdio transport) |
| Observability (optional) | Arize Phoenix via OpenTelemetry / OpenInference |
| Runtime | Python 3.14, dependencies pinned in `requirements.txt` |

---

## Quick start

### 1. Install

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

The versions are pinned on purpose because DeepEval's API changes often.
Don't `pip install arize-phoenix` into this venv: it pulls in `mcp>=2` and
breaks `langchain-mcp-adapters`. See [Tracing with Phoenix](#optional-tracing-with-phoenix).

### 2. Configure API keys

Copy `.env.example` to `.env` (it's gitignored) and fill it in:

```
ANTHROPIC_API_KEY=sk-ant-...   # agent LLM (agent_*.py, rag_agent.py)
OPENAI_API_KEY=sk-...          # judge (GPT-4o), chatbot.py, RAG embeddings
PHOENIX_TRACING=1              # optional: local Phoenix trace UI
CONFIDENT_API_KEY=...          # optional: Confident AI dashboard
```

### 3. Sanity-check the systems

Always run from the repo root:

```bash
python agent_plain.py          # baseline agent
python agent_instrumented.py   # instrumented agent (spawns mcp_server.py over stdio)
python rag_agent.py            # RAG agent (embeds 9 docs at import time)
python chatbot.py              # interactive; type 'quit' to exit
```

### 4. Run the evals

The eval files are **plain scripts, not pytest tests**. They run at import
time, so `evals/conftest.py` stops pytest from collecting them.

```bash
python evals/test_TracingComponentsTest.py
python evals/test_multipleEvalsTest.py
python evals/test_customMetricEvals.py
python evals/test_TaskCompletion.py
python evals/test_agent_synthesized.py
python evals/test_rag_agent.py
python evals/test_chatbot.py
python evals/test_chatbot_customreqd.py
```

Scores and reasons print to the terminal. DeepEval caches the last run in
`.deepeval/`, and `deepeval inspect` opens it in a terminal viewer.

> 💸 Every eval run calls paid APIs: the agent LLM, the judge model and, for
> some scripts, embeddings or the Synthesizer. Run a single script first.

### Optional: tracing with Phoenix

Phoenix gives you a free, local trace UI with no account needed:

```bash
uvx --from arize-phoenix phoenix serve   # runs outside the project venv
# set PHOENIX_TRACING=1 in .env, then run any agent or eval
```

Then open http://localhost:6006. Setup details are in [docs/phoenix.md](docs/phoenix.md).

---

## Repository layout

```
agent_plain.py          # Phase 1 "before": LangChain + Claude agent, no eval code
agent_instrumented.py   # Phase 1 "after": same agent + DeepEval CallbackHandler + MCP tool
mcp_server.py           # MCP server (stdio) exposing get_shipping_options
rag_agent.py            # Phase 2: RAG agent over 9 in-memory policy docs
chatbot.py              # Phase 3: multi-turn GPT-4o chatbot, manual tool-call loop
tracing.py              # Opt-in Phoenix trace export (PHOENIX_TRACING=1)
policies.txt            # Source document for the synthetic-golden generator
evals/                  # Eval scripts, one runnable script per scenario
docs/                   # Documentation, diagrams and roadmap
```

## Documentation

| Doc | Read it when you want to… |
|---|---|
| [why-ai-evals.md](docs/why-ai-evals.md) | Understand *why* AI needs evals (concepts, judge LLMs, glossary). Start here if you're new. |
| [getting-started.md](docs/getting-started.md) | Install, configure API keys, and run the agents and evals. |
| [architecture.md](docs/architecture.md) | See how the agents are built and how DeepEval tracing is wired in. |
| [evals-catalog.md](docs/evals-catalog.md) | Find out what each file in `evals/` tests, with which metrics and goldens. |
| [metrics-reference.md](docs/metrics-reference.md) | Look up what a metric needs (`expected_output`, `retrieval_context`, …). |
| [phoenix.md](docs/phoenix.md) | View traces in a free local UI (Arize Phoenix, no account). |
| [known-issues.md](docs/known-issues.md) | See current bugs, inconsistencies, and suggested fixes. |
| [PROJECT_COMPLETION.md](docs/PROJECT_COMPLETION.md) | See the roadmap for taking this from demo to a finished framework. |

---

## Project status & limitations

This is honest about where things stand. The details are in
[docs/known-issues.md](docs/known-issues.md).

- **Not yet re-verified end-to-end.** The full suite hasn't been rerun since the latest fixes. Imports, MCP tool loading and the call path up to the first LLM request have been checked.
- **Policy data disagrees across sources.** `rag_agent.py`, `policies.txt`/`mcp_server.py` and the in-code dicts give different shipping prices and return windows, so goldens written against one source can be graded against an agent that reads another.
- **Judge variability.** LLM-judged scores can change between runs, and synthetic goldens are regenerated on every run, so their scores aren't comparable over time.
- **Coverage gaps.** No golden exercises the MCP tool yet, there are no negative cases (such as unknown orders), and the chatbot correctness judge can't see tool calls.
- **Small goldens.** Each script uses 1–3 hand-written cases. That's enough to demonstrate the patterns but not enough for statistical confidence.

The planned work (shared golden datasets, a unified runner, adversarial cases,
CI regression gates) is tracked in
[docs/PROJECT_COMPLETION.md](docs/PROJECT_COMPLETION.md).

---

## Acknowledgements

- [DeepEval](https://github.com/confident-ai/deepeval) by Confident AI for the evaluation framework.
- [LangChain](https://github.com/langchain-ai/langchain), [Model Context Protocol](https://modelcontextprotocol.io), and [Arize Phoenix](https://github.com/Arize-ai/phoenix).
- Anthropic Claude and OpenAI GPT-4o as the agent and judge models.
- The project is based on DeepEval course material and extended with MCP, Phoenix tracing and the extra documentation.
