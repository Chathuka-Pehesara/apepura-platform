# Agent Testing

- **Deterministic Graph Tests:** Mock LLM responses with `FakeListChatModel` to test LangGraph conditional edges, retries, timeouts, and `interrupt()` HITL checkpoints in < 5s in CI.
- **Golden Dataset Evaluation:** Curated, anonymized Sri Lankan dataset (Sinhala, Tamil, English text, audio, and road photos) evaluated via LangSmith on prompt/skill changes (`AGENT_EVALUATION.md`).
