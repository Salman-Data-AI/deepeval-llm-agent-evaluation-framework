# DeepEval LLM Agent Evaluation Framework

A teaching repo that shows how to evaluate LLM systems with DeepEval. It
covers a tool-calling LangChain agent (with an MCP tool), a RAG agent, and a
multi-turn chatbot, graded with task, tool, RAG, conversational, and safety
metrics. The agents run on Claude and GPT-4o is the judge.

```bash
pip install -r requirements.txt
cp .env.example .env    # add ANTHROPIC_API_KEY, OPENAI_API_KEY
python evals/test_TracingComponentsTest.py
```

## Documentation

All docs live in [`docs/`](docs/README.md):

- [Why AI evals?](docs/why-ai-evals.md): concepts, start here
- [Getting started](docs/getting-started.md): setup and every run command
- [Architecture](docs/architecture.md): the agents and how DeepEval tracing is wired in
- [Evals catalog](docs/evals-catalog.md): what each `evals/` script tests
- [Metrics reference](docs/metrics-reference.md)
- [Phoenix trace UI](docs/phoenix.md): free local trace viewer, no account
- [Known issues](docs/known-issues.md)

## The teaching point

`agent_plain.py` → `agent_instrumented.py` shows how little the developer has
to change: add a `CallbackHandler`, pass it in `config={"callbacks": [...]}`,
and wrap the entry point with `@observe` (done in the eval scripts here). After
that, QA can write evals without touching the agent again.
