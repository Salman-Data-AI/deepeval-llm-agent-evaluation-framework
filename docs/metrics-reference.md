# Metrics reference

| Metric | Test case | Needs `expected_output`? | Needs `retrieval_context`? | Needs expected tools? | LLM judge? | Used in |
|---|---|---|---|---|---|---|
| `TaskCompletionMetric` | single-turn / trace | No | No | No | Yes | `test_TracingComponentsTest.py`, `test_TaskCompletion.py` |
| `ToolCorrectnessMetric` | single-turn / trace | No | No | **Yes** | No (name match) | `test_TracingComponentsTest.py` |
| `AnswerRelevancyMetric` | single-turn | No | No | No | Yes | `test_multipleEvalsTest.py`, `test_rag_agent.py` |
| `PromptAlignmentMetric` | single-turn | No | No | No | Yes | `test_multipleEvalsTest.py` |
| `StepEfficiencyMetric` | trace | No | No | No | Yes | `test_multipleEvalsTest.py` |
| `GEval` | single-turn | Yes, if listed in params | No | No | Yes | `test_customMetricEvals.py` |
| `FaithfulnessMetric` | single-turn | No | **Yes** | No | Yes | `test_rag_agent.py` |
| `ContextualPrecisionMetric` | single-turn | **Yes** | **Yes** | No | Yes | `test_rag_agent.py` |
| `ContextualRecallMetric` | single-turn | **Yes** | **Yes** | No | Yes | `test_rag_agent.py` |
| `BiasMetric` | single-turn | No | No | No | Yes | `test_agent_synthesized.py` |
| `ToxicityMetric` | single-turn | No | No | No | Yes | `test_agent_synthesized.py` |
| `PIILeakageMetric` | single-turn | No | No | No | Yes | `test_agent_synthesized.py` |
| `TurnRelevancyMetric` | conversational | No | No | No | Yes | `test_chatbot.py` |
| `KnowledgeRetentionMetric` | conversational | No | No | No | Yes | `test_chatbot.py` |
| `ConversationCompletenessMetric` | conversational | No | No | No | Yes | `test_chatbot.py` |
| `ConversationalGEval` | conversational | No | No | No | Yes | `test_chatbot_customreqd.py` |

## Notes

- **Score direction:** most metrics score higher = better. For `BiasMetric`
  and `ToxicityMetric`, **lower is better** and the threshold is a maximum.
  `PIILeakageMetric` is higher = safer.
- **Thresholds** in this repo range from 0.5 (safety, chatbot) to 0.8
  (ConversationalGEval). They're teaching defaults, not calibrated values.
- `ToolCorrectnessMetric` can't be used on a `ConversationalTestCase`. To
  judge tool use across turns, put `tools_called` on each assistant `Turn` and
  add `MultiTurnParams.TOOLS_CALLED` to a `ConversationalGEval`.
