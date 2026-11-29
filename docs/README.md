# Documentation

Teaching repo for evaluating LLM systems with [DeepEval](https://github.com/confident-ai/deepeval).
It contains three small "ShopEasy" customer-support systems and a set of
eval scripts that grade them with LLM-judged and rule-based metrics.

| Doc | Read it when you want to… |
|---|---|
| [why-ai-evals.md](why-ai-evals.md) | Understand *why* AI needs evals (concepts, judge LLMs, glossary). Start here if you're new. |
| [getting-started.md](getting-started.md) | Install, configure API keys, and run the agents and evals. |
| [architecture.md](architecture.md) | See how the agents are built and how DeepEval tracing is wired in. |
| [evals-catalog.md](evals-catalog.md) | Find out what each file in `evals/` tests, with which metrics and goldens. |
| [metrics-reference.md](metrics-reference.md) | Look up what a metric needs (`expected_output`, `retrieval_context`, …). |
| [phoenix.md](phoenix.md) | View traces in a free local UI (Arize Phoenix, no account). |
| [known-issues.md](known-issues.md) | See current bugs, inconsistencies, and suggested fixes. |

## Repo map

```
agent_plain.py          # Phase 1 "before": LangChain + Claude agent, no eval code
agent_instrumented.py   # Phase 1 "after": same agent + DeepEval CallbackHandler + MCP tool
mcp_server.py           # MCP server (stdio) exposing get_shipping_options
rag_agent.py            # Phase 2: RAG agent over 9 in-memory policy docs
chatbot.py              # Phase 3: multi-turn GPT-4o chatbot, manual tool-call loop
tracing.py              # Opt-in Phoenix trace export (PHOENIX_TRACING=1)
policies.txt            # Source document for the synthetic-golden generator
evals/                  # Eval scripts (one runnable script per scenario)
docs/                   # You are here
```
