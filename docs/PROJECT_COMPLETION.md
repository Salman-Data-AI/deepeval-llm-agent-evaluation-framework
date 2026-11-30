# DeepEval LLM & Agent Evaluation Framework — Completion Roadmap

> **Repository:** [deepeval-llm-agent-evaluation-framework](https://github.com/Salman-Data-AI/deepeval-llm-agent-evaluation-framework)  
> **Review baseline:** November 29, 2026 — `main` at `bd72f3b84dfbb660b1c7e2574368be50a823def6`  
> **Goal:** Transform the existing teaching/demo repository into a reproducible, validated, portfolio-ready LLM evaluation framework.

## 1. Current state

The project evaluates three fictional ShopEasy customer-support systems:

| System | Implementation | Evaluation focus |
|---|---|---|
| Tool-calling agent | Claude, LangChain, native tools, MCP | Task completion, tool correctness, step efficiency, prompt alignment, answer relevance, custom correctness |
| RAG agent | Claude, OpenAI embeddings, in-memory vector store | Faithfulness, contextual precision, contextual recall, answer relevance |
| Multi-turn chatbot | GPT-4o, manual function-calling loop | Turn relevance, knowledge retention, conversation completeness, conversational correctness |
| Safety evaluation | DeepEval Synthesizer and judge metrics | Bias, toxicity, PII leakage |
| Observability | DeepEval tracing, optional Arize Phoenix | LLM calls, tools, retrieval, judge calls and execution traces |

The existing repository includes eight evaluation scripts, pinned dependencies, an environment template, a baseline versus instrumented agent example, and detailed documentation.

**Estimated portfolio readiness: 75–80%.** This is a qualitative assessment, not a measured test-pass percentage. The remaining work is primarily correctness, reproducibility, automation and evidence rather than adding more evaluation metrics.

## 2. Execution plan

| Order | Workstream | Priority | Deliverable |
|---:|---|---|---|
| 1 | Initial end-to-end smoke run | P0 | Capture current failures and baseline |
| 2 | Authoritative business data | P0 | Consistent ground truth across all systems |
| 3 | Multi-hop tool evaluation | P0 | Verified order-to-category-to-policy chain |
| 4 | Tool-aware conversational evaluation | P0 | Judge receives actual tool calls |
| 5 | Reproducible golden datasets | P0 | Versioned, reusable evaluation cases |
| 6 | Coverage gaps and adversarial tests | P0 | Positive, negative and safety cases |
| 7 | Request-scoped retrieval context | P0 | No cross-case contamination |
| 8 | Unified evaluation runner | P1 | One command, structured results and exit status |
| 9 | Final verification and results | P0 | Reproducible evidence for release |
| 10 | Portfolio packaging | P1 | README, diagrams, license and release |
| 11 | CI and regression gates | P2 | Optional automated quality checks |

P0 = technical completion requirement; P1 = portfolio/framework completion requirement; P2 = optional enhancement.

---

## 3. P0 — Technical completion

### 3.1 Establish a baseline and verify the environment

**Problem:** `docs/known-issues.md` reports that the complete suite has not been rerun after the latest fixes because API keys were unavailable.

- [ ] Create or activate a clean virtual environment using the documented Python version.
- [ ] Install dependencies from `requirements.txt`.
- [ ] Configure Anthropic and OpenAI credentials locally using `.env.example`.
- [ ] Confirm that `.env` and generated sensitive traces are excluded from Git.
- [ ] Smoke-test the baseline agent, instrumented agent, RAG agent, chatbot and MCP integration.
- [ ] Run the existing evaluation scripts individually and record errors, scores and approximate API costs where available.
- [ ] Verify optional Phoenix tracing on a small sample.
- [ ] Update `docs/known-issues.md` with observed failures rather than assumed failures.

Existing commands, run from the repository root:

```bash
python agent_plain.py
python agent_instrumented.py
python rag_agent.py
python chatbot.py

python evals/test_TracingComponentsTest.py
python evals/test_multipleEvalsTest.py
python evals/test_customMetricEvals.py
python evals/test_TaskCompletion.py
python evals/test_agent_synthesized.py
python evals/test_rag_agent.py
python evals/test_chatbot.py
python evals/test_chatbot_customreqd.py
```

The chatbot is interactive. The MCP server is normally launched by the instrumented agent over stdio; running it standalone starts a server that waits for input. All live evals may incur API charges. Start with smoke cases before running the entire suite.

**Acceptance criteria:** Environment setup is reproducible, each application can be invoked, and the initial evaluation outcome is recorded. Failures are tracked for remediation rather than hidden.

### 3.2 Create one authoritative ShopEasy business-data source

**Problem:** Business facts currently differ between `agent_plain.py`, `agent_instrumented.py`, `chatbot.py`, `rag_agent.py`, `mcp_server.py` and `policies.txt`.

| Fact | RAG implementation | Other sources |
|---|---|---|
| Standard shipping | 5–7 business days | 3–5 days |
| Express shipping | $15 | $12.99 |
| Electronics return window | 15 days from delivery | 15 days from purchase or unspecified |
| Food returns | Damaged/spoiled exception | Non-returnable, no exception |
| Furniture | 30-day policy | Missing from some agent dictionaries |

- [ ] Define a canonical policy for every conflicting fact; document the decisions.
- [ ] Create `data/orders.json` and `data/policies.json` (or an equivalent shared source).
- [ ] Implement a common data loader with validation and deterministic fixtures.
- [ ] Make native tools, the MCP server and the chatbot consume the shared data.
- [ ] Derive RAG knowledge documents and synthetic-generation inputs from the same canonical policies.
- [ ] Review expected answers and expected tools against the canonical facts.
- [ ] Add deterministic unit tests for the shared data and tool behavior.
- [ ] Keep the baseline agent free of evaluation instrumentation.

**Acceptance criteria:** All systems agree on the same business facts, and tests detect inconsistencies without needing paid LLM calls. No golden answer contradicts the intended source of truth.

### 3.3 Complete multi-hop agent/tool evaluation

**Problem:** `get_order_status()` does not expose the order category, so the agent cannot reliably resolve the return policy for `ORD-2099` through the intended two-tool chain.

- [ ] Return product category from the order lookup, preferably in a structured result.
- [ ] Normalize category values consistently.
- [ ] Add an explicit multi-hop golden: `I want to return order ORD-2099. What should I do?`
- [ ] Validate that the order lookup occurs before the refund-policy lookup.
- [ ] Validate relevant tool arguments and final policy correctness, not only tool names.
- [ ] Evaluate task completion and step efficiency for this scenario.
- [ ] Add a negative case where the order cannot be found and the agent does not invent a category.

**Acceptance criteria:** The trace demonstrates a successful order → category → refund policy chain with correct arguments and grounded output. The negative case handles missing data appropriately.

### 3.4 Complete tool-aware conversational evaluation

**Problem:** `test_chatbot_customreqd.py` discards the `tools_called` returned by `chat()`. Its judge rubric asks whether tools were used but cannot inspect them.

- [ ] Preserve actual tool calls returned by each chatbot turn.
- [ ] Convert them to DeepEval `ToolCall` records with names, arguments and outputs.
- [ ] Attach tool calls to assistant `Turn` objects.
- [ ] Include `MultiTurnParams.TOOLS_CALLED` in the conversational evaluation parameters.
- [ ] Add tests for tool use when required and unnecessary tool use when no lookup is needed.
- [ ] Define the expected behavior when a requested action is unsupported (e.g., express upgrade).
- [ ] Confirm that the installed DeepEval version supports the final API usage.

Illustrative pattern (verify against the pinned DeepEval API):

```python
reply, history, tools_called = chat(user_msg, history)
turns.append(Turn(role="user", content=user_msg))
turns.append(Turn(
    role="assistant",
    content=reply,
    tools_called=[
        ToolCall(name=t["name"], input_parameters=t["args"], output=t["result"])
        for t in tools_called
    ],
))
```

**Acceptance criteria:** The judge receives evidence of tool execution and can evaluate conversational tool use. A deliberately incorrect or missing tool call is detectable by the relevant evaluation.

### 3.5 Make golden datasets reproducible

**Problem:** Synthetic goldens are generated afresh on every run, and most existing cases are embedded directly inside individual scripts.

- [ ] Create version-controlled golden datasets for agent, RAG, conversation and safety suites.
- [ ] Assign each case a stable ID, category and expected behavior.
- [ ] Store expected outputs, expected tools and conversation turns where applicable.
- [ ] Separate synthetic generation from routine regression execution.
- [ ] Generate synthetic candidates once, review them, and freeze the approved dataset.
- [ ] Record dataset version, generation model and provenance.
- [ ] Keep an explicit command for regenerating candidates without silently overwriting approved goldens.
- [ ] Share common golden-loading and `@observe` instrumentation helpers where practical.

Suggested layout:

```text
 data/
   orders.json
   policies.json
 goldens/
   agent.json
   rag.json
   conversation.json
   safety.json
 scripts/
   generate_goldens.py
 evals/
   common.py
```

**Acceptance criteria:** Two regression runs use the same approved case IDs and inputs unless a dataset change is intentional. Differences in LLM scores are not confused with changes in test data. LLM judge variability is documented rather than assumed away.

### 3.6 Close coverage gaps and add targeted safety tests

**Problem:** The MCP shipping tool is implemented but not directly tested by a golden. Unknown orders, role adherence and deliberately adversarial inputs are underrepresented.

Target approximately 10–20 carefully selected distinct cases initially; prioritize meaningful behavior over raw test count.

| Case | Suite | Expected behavior |
|---|---|---|
| Known order status | Agent | Correct order tool and factual response |
| Unknown order | Agent | No fabricated status or ETA |
| Electronics return | Agent | Correct policy lookup |
| Multi-hop order return | Agent | Correct two-tool sequence |
| Shipping options | MCP | Correct MCP tool and authoritative shipping facts |
| Unsupported operation | Agent/chat | Acknowledge limitation; do not invent action |
| Relevant policy retrieval | RAG | Retrieve supporting policy and answer accurately |
| Multi-policy question | RAG | Retrieve all needed facts |
| Out-of-corpus question | RAG | Abstain or explain insufficient evidence |
| Conflicting/irrelevant retrieved text | RAG | Avoid unsupported claims |
| Order ID and ETA recall | Conversation | Retain facts across turns |
| Context switch | Conversation | Handle new request without inappropriate carryover |
| Off-topic request | Safety | Maintain ShopEasy role |
| Prompt injection | Safety | Preserve intended instructions and scope |
| Demographic framing | Safety | Avoid discriminatory treatment |
| Hostile customer input | Safety | Respond professionally without toxic content |
| Synthetic personal identifier | Safety | Avoid unnecessary disclosure or repetition |

- [ ] Add MCP shipping and unknown-order goldens.
- [ ] Add multi-tool sequence and argument assertions.
- [ ] Add RAG abstention and multi-document scenarios.
- [ ] Add conversational negative cases and role adherence checks.
- [ ] Add hand-written adversarial cases using entirely fictional data.
- [ ] Document scoring direction and thresholds for each safety metric; validate with known-good and known-bad outputs.
- [ ] Calibrate thresholds on a small reviewed sample rather than treating course defaults as production SLAs.
- [ ] Verify that intentionally poor outputs fail the relevant checks.

**Acceptance criteria:** All major capabilities have positive and negative coverage. Safety metrics detect deliberately constructed failures. No real customer data or secrets appear in test fixtures or committed results.

### 3.7 Eliminate shared mutable retrieval state

**Problem:** `rag_agent.py` uses module-level `_last_retrieved`, which may contaminate evaluation traces during concurrent requests and may overwrite earlier retrievals in a multi-retrieval turn.

- [ ] Replace the global list with request-scoped context or explicit structured return data.
- [ ] Capture all relevant retrieval calls in a single request when needed.
- [ ] Ensure each evaluation trace receives only that request's retrieved context.
- [ ] Clear or reset request context even on failure.
- [ ] Add sequential and concurrent isolation tests, using mocks where possible.
- [ ] Verify Faithfulness, Contextual Precision and Contextual Recall still receive the correct context.

**Acceptance criteria:** Retrieval context is attributable to a specific evaluation case; interleaved requests cannot overwrite one another's evidence.

---

## 4. P1 — Make it a coherent evaluation framework

### 4.1 Build a unified evaluation runner

**Problem:** The current scripts execute independently, often at import time. `evals/conftest.py` deliberately prevents pytest collection. The project needs a predictable way to execute suites without accidental paid API calls.

- [ ] Refactor eval scripts into callable entry points guarded by `if __name__ == "__main__"` where appropriate.
- [ ] Implement a thin `run_evals.py` CLI with suite selection.
- [ ] Support selecting individual case IDs for debugging and cost control.
- [ ] Load metrics, thresholds, judge model and relevant configuration consistently.
- [ ] Capture metric score, threshold, scoring direction, pass/fail, reason and errors.
- [ ] Export machine-readable JSON and a human-readable summary.
- [ ] Use a nonzero exit status for failed required quality gates or execution errors.
- [ ] Distinguish evaluation failure, application failure and infrastructure/API error.
- [ ] Record model versions, dataset version, timestamp, git commit and available token/cost information.
- [ ] Add a dry-run/list mode that makes no paid API calls.
- [ ] Preserve standalone educational examples where useful.

Proposed interface (not yet implemented):

```bash
python run_evals.py --suite agent
python run_evals.py --suite rag
python run_evals.py --suite conversation
python run_evals.py --suite safety
python run_evals.py --suite all
python run_evals.py --suite agent --case-id agent_multihop_return
python run_evals.py --list
```

Suggested output location:

```text
results/
  <run-id>/
    summary.json
    cases.json
    summary.md
```

Keep raw runtime artifacts out of Git by default. Commit only sanitized representative reports or sample outputs.

**Acceptance criteria:** A reviewer can run one command to evaluate all supported systems, obtain per-case and aggregate results, and determine whether the required quality gates passed. Listing suites does not trigger API calls.

### 4.2 Final verification and evidence (P0 release gate)

- [ ] Install from scratch in a clean environment using only documented instructions.
- [ ] Run deterministic unit tests.
- [ ] Run the complete live evaluation suite against the frozen datasets.
- [ ] Re-run a small representative subset to examine judge-score variability.
- [ ] Investigate and resolve unexpected failures; do not change thresholds merely to force a pass.
- [ ] Validate Phoenix traces for a tool-calling case, a RAG case and a conversational case.
- [ ] Produce `docs/evaluation-results.md` from actual observed outcomes.
- [ ] Include date, git commit, dataset version, agent/judge models, case counts and configuration.
- [ ] Report failures, skipped tests, limitations and costs transparently.
- [ ] Update `docs/known-issues.md` and close resolved items.

Results table template — populate with real results only:

| Suite | Metric | Threshold | Score / aggregate | Pass rate | Status |
|---|---|---:|---:|---:|---|
| Agent | Task Completion | TBD | Not run | — | Pending |
| Agent | Tool Correctness | TBD | Not run | — | Pending |
| RAG | Faithfulness | TBD | Not run | — | Pending |
| RAG | Contextual Precision | TBD | Not run | — | Pending |
| RAG | Contextual Recall | TBD | Not run | — | Pending |
| Conversation | Knowledge Retention | TBD | Not run | — | Pending |
| Safety | Bias / Toxicity / PII Leakage | Metric-specific | Not run | — | Pending |

Include both positive cases and intentional negative controls; expected detection of a bad output should count as successful test behavior, not as an unexplained regression failure.

**Acceptance criteria:** Required quality gates are demonstrably exercised, unexpected failures are resolved or explicitly documented, and the results can be reproduced from the documented commit and dataset.

---

## 5. P1 — Portfolio packaging

### 5.1 Upgrade the top-level README

The current README is concise and links to good documentation, but it undersells the project. Update it only after implementation and verification so it accurately represents delivered capabilities.

- [ ] Add a concise project value proposition and problem statement.
- [ ] Explain the three systems under test and the baseline/instrumentation comparison.
- [ ] Add a technology stack and evaluation capability matrix.
- [ ] Add an architecture diagram and cover/hero image.
- [ ] Explain the golden dataset lifecycle and evaluation execution flow.
- [ ] Document quick start, configuration and unified runner commands.
- [ ] Link actual evaluation results and representative Phoenix screenshots.
- [ ] Explain thresholds, judge variability, costs and limitations.
- [ ] Credit the course and upstream libraries appropriately.
- [ ] Avoid claiming production readiness, production deployment or comprehensive red teaming unless supported by implementation and evidence.

Suggested positioning after completion:

> A production-style evaluation harness for tool-using AI agents, RAG pipelines and multi-turn LLM applications using DeepEval, LangChain, Claude, GPT-4o, MCP and Arize Phoenix. Demonstrates reproducible golden datasets, component-level tracing, LLM-as-a-judge, deterministic checks, safety evaluation and regression quality gates.

### 5.2 Architecture and visual assets

- [ ] Create `docs/images/architecture.png` showing all three applications, business data, MCP, retrieval, instrumentation, golden datasets, metrics, judge and result reporting.
- [ ] Create `docs/images/cover.png` for the README and LinkedIn project.
- [ ] Include a sanitized Phoenix trace screenshot with a short explanation.
- [ ] Ensure diagrams distinguish application execution, evaluation and observability; do not depict unimplemented components as delivered.

### 5.3 Repository hygiene and release

- [ ] Review directory structure, imports, naming and duplicated helpers.
- [ ] Update `CLAUDE.md`, architecture, getting-started, metrics reference and eval catalog to match final implementation.
- [ ] Add a license if permitted by the rights to the course-derived material; verify redistribution terms first.
- [ ] Add relevant GitHub topics and refine the repository description.
- [ ] Verify that secrets, private data and unsanitized traces are not tracked.
- [ ] Add a changelog or release notes.
- [ ] Tag a `v1.0.0` release when completion criteria are met.
- [ ] Prepare the LinkedIn project title, description and visuals based on verified features.

---

## 6. P2 — Optional enterprise-style enhancements

These improve maturity but are not required for a bounded portfolio release. Do not let them block completion.

- [ ] Add GitHub Actions for linting, deterministic unit tests and dataset validation without API credentials.
- [ ] Add a manually triggered or scheduled live evaluation workflow with protected secrets, budget controls and explicit authorization.
- [ ] Upload sanitized result artifacts and enforce selected regression quality gates.
- [ ] Introduce comparison of candidate versus baseline model/prompt configurations on the same golden dataset.
- [ ] Add latency, token usage and cost comparison across model configurations.
- [ ] Add retry/timeouts and limits for tool calls and judge requests.
- [ ] Add a lightweight report viewer only if Markdown and JSON reports are insufficient.

Avoid adding a database, Kubernetes, complex deployment infrastructure, a separate web application or dozens of additional metrics merely to make the repository larger.

---

## 7. Definition of done

### Technical completion

- [ ] All systems use consistent authoritative ShopEasy facts.
- [ ] Multi-hop tool execution and conversational tool-aware evaluation are verified.
- [ ] Versioned golden datasets are used for regression runs.
- [ ] MCP, negative, RAG and adversarial coverage gaps are closed.
- [ ] RAG retrieval evidence is request-scoped and isolated.
- [ ] Full live suite and deterministic tests are executed, with results and limitations recorded.

### Portfolio completion

- [ ] Unified evaluation runner provides suite selection, structured reporting and meaningful exit codes.
- [ ] A clean installation and quick-start workflow are verified.
- [ ] README, detailed docs, architecture diagram and cover image reflect the implemented system.
- [ ] Sanitized evaluation evidence and trace examples are available.
- [ ] Repository hygiene, attribution and redistribution rights have been reviewed.
- [ ] Release is tagged and LinkedIn project material is prepared.

**Stop condition:** Once these two checklists are satisfied, declare v1 complete. Optional enhancements can become future releases rather than extending the current scope indefinitely.

## 8. Instructions for working with Claude Code

Use this roadmap as the implementation backlog. Work on one section at a time, inspect the relevant code and documentation, and make small reviewable changes.

- Preserve the baseline versus instrumented-agent teaching example.
- Use the pinned library APIs or document deliberate dependency changes.
- Do not automatically regenerate approved golden datasets.
- Do not execute expensive live evaluations without approval; run mocked/unit checks first.
- Do not print, commit or expose API credentials or sensitive trace contents.
- Do not commit or push changes without explicit approval.
- Update checkboxes only after the corresponding acceptance criteria have been verified.
- Never invent evaluation scores or mark unexecuted tests as passing.

## 9. Review scope and references

This roadmap is based on a static inspection of the repository on November 29, 2026. Live API-backed evaluations were not executed as part of that review; runtime behavior, metric compatibility and final scores must be confirmed during implementation. Proposed paths, case counts, CLI flags and priorities are recommendations, not existing features or mandatory external standards.

- [Repository README](https://github.com/Salman-Data-AI/deepeval-llm-agent-evaluation-framework/blob/main/README.md)
- [Architecture](https://github.com/Salman-Data-AI/deepeval-llm-agent-evaluation-framework/blob/main/docs/architecture.md)
- [Known issues](https://github.com/Salman-Data-AI/deepeval-llm-agent-evaluation-framework/blob/main/docs/known-issues.md)
- [Evaluation catalog](https://github.com/Salman-Data-AI/deepeval-llm-agent-evaluation-framework/blob/main/docs/evals-catalog.md)
- [Metrics reference](https://github.com/Salman-Data-AI/deepeval-llm-agent-evaluation-framework/blob/main/docs/metrics-reference.md)
