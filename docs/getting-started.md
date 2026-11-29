# Getting started

## 1. Install

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

Versions are pinned to the ones the course is taught with (DeepEval 4.3.6,
Python 3.14). DeepEval's API changes often, so upgrade deliberately.

## 2. Configure keys

Create `.env` in the repo root (it is gitignored):

```
ANTHROPIC_API_KEY=sk-ant-...        # agent LLM (claude-sonnet-4-6) in agent_*.py and rag_agent.py
OPENAI_API_KEY=sk-...               # judge LLM (GPT-4o), chatbot.py, and RAG embeddings
PHOENIX_TRACING=1                   # optional: send traces to a local Phoenix UI
```

For a trace UI, see [phoenix.md](phoenix.md): free, local, and no account.
(`CONFIDENT_API_KEY` also works if you have a Confident AI account, but it
requires a work email.)

## 3. Sanity-check the systems

Run from the repo root:

```bash
python agent_plain.py          # baseline agent
python agent_instrumented.py   # instrumented agent (spawns mcp_server.py over stdio)
python rag_agent.py            # RAG agent (embeds 9 docs at import time)
python chatbot.py              # interactive; type 'quit' to exit
python mcp_server.py           # MCP server alone (waits on stdio)
```

## 4. Run the evals

Each file in `evals/` is a plain script, not a pytest test. Run them from the
repo root:

```bash
python evals/test_TracingComponentsTest.py   # TaskCompletion + ToolCorrectness
python evals/test_multipleEvalsTest.py       # PromptAlignment + StepEfficiency + AnswerRelevancy
python evals/test_customMetricEvals.py       # GEval correctness vs expected_output
python evals/test_TaskCompletion.py          # single LLMTestCase, no tracing
python evals/test_agent_synthesized.py       # Synthesizer goldens from policies.txt → Bias/Toxicity/PII
python evals/test_rag_agent.py               # Precision + Recall + Relevancy + Faithfulness
python evals/test_chatbot.py                 # TurnRelevancy + KnowledgeRetention + Completeness
python evals/test_chatbot_customreqd.py      # ConversationalGEval correctness
```

Every run calls paid APIs (agent + judge). Scores print to the terminal.
DeepEval caches the last run in `.deepeval/` (gitignored), and
`deepeval inspect` opens it in a terminal viewer. With `PHOENIX_TRACING=1`,
traces appear in Phoenix at http://localhost:6006.

Don't use `pytest` for these. The files execute at import time, so
`evals/conftest.py` tells pytest to skip them (otherwise collection would fire
every eval at once).
