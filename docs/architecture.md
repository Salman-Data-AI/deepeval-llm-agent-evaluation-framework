# Architecture

All three systems are a fictional **ShopEasy** support desk backed by hard-coded,
in-memory data, so runs are offline apart from the LLM calls.

## Systems under test

| System | File | LLM | Framework | Tools / knowledge |
|---|---|---|---|---|
| Baseline agent | `agent_plain.py` | `claude-sonnet-4-6` | LangChain `create_agent` | `get_order_status`, `get_refund_policy` |
| Instrumented agent | `agent_instrumented.py` | `claude-sonnet-4-6` | LangChain `create_agent` (async) | the two above + `get_shipping_options` from `mcp_server.py` via MCP |
| RAG agent | `rag_agent.py` | `claude-sonnet-4-6` | LangChain + `InMemoryVectorStore` | `search_policies` (top-3 over 9 docs, `text-embedding-3-small`) |
| Chatbot | `chatbot.py` | `gpt-4o` | raw OpenAI function calling | `get_order_status`, `get_refund_policy` |

The judge for LLM-based metrics is GPT-4o wherever `model="gpt-4o"` is passed;
metrics created without `model=` use DeepEval's default OpenAI model. Using
Claude for the agent and GPT-4o for the judge is the "cross-vendor" setup the
course teaches. The chatbot is the exception: it is GPT-4o judged by GPT-4o.

## How tracing is wired in

```
evals/<script>.py
  @observe(name="support_agent")             ← creates the top-level trace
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
```

1. **`CallbackHandler()`** (in the agent module) records every LangChain LLM
   call and tool call as a DeepEval span.
2. **`@observe`** lives in the *eval script*, not the agent. That keeps the
   agent file free of test logic, but it means `agent_instrumented.py` has
   only 3 of the "4 lines" its docstring describes.
3. **`update_current_trace`** copies `expected_tools` / `expected_output` from
   the golden onto the trace, because metrics read them from the trace rather
   than from the golden. The agent sets `output` (and the RAG agent sets
   `retrieval_context`) the same way.
4. **`dataset.evals_iterator(metrics=[...])`** loops over goldens, opens a
   golden context for each, and scores the resulting trace.

### RAG retrieval context

`search_policies` stores the retrieved chunks in a module-level
`_last_retrieved` list. `rag_support_agent` resets it, runs the agent, and
forwards the chunks as `retrieval_context`. That's what Faithfulness and
Contextual Precision/Recall score.

### MCP tool

At import time `agent_instrumented.py` calls
`asyncio.run(MultiServerMCPClient({...}).get_tools())`, which launches
`mcp_server.py` as a stdio subprocess using `sys.executable` (the same venv)
and adds its tool to the agent. MCP tools are async-only, so `support_agent`
also uses `asyncio.run(agent.ainvoke(...))`. That's safe inside
`evals_iterator`, which is a plain generator: the loop body runs while no event
loop is running. Don't reintroduce `nest_asyncio`. On Python 3.14 it breaks
anyio's subprocess startup, and the MCP client fails with `NoEventLoopError`.

### Multi-turn chatbot

`chat(user_message, history)` runs the OpenAI tool-call loop by hand and
returns `(reply, history, tools_called)`. The eval scripts drive a fixed
4-message script, build `Turn(role=..., content=...)` objects, and score a
single `ConversationalTestCase` with `evaluate()`. There's no golden
iteration here.

### Phoenix (optional)

`tracing.py` exports OpenTelemetry traces of LangChain and OpenAI SDK calls to
a local Phoenix UI when `PHOENIX_TRACING=1`. This is separate from DeepEval's
tracing. See [phoenix.md](phoenix.md).

## Data sources

The same business facts appear in four places, and they don't agree (see
[known-issues.md](known-issues.md#data-inconsistencies)):

- `ORDERS` / `REFUND_POLICIES` dicts in `agent_plain.py`, `agent_instrumented.py`, `chatbot.py`
- `POLICY_DOCS` in `rag_agent.py`
- `get_shipping_options` in `mcp_server.py`
- `policies.txt`, which the Synthesizer uses to generate goldens
