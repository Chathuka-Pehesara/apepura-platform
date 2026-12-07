# Agent Evaluation Framework

---

## 1. Evaluation Metrics & Targets

| Metric | Target | Measurement Method |
| :--- | :--- | :--- |
| **Classification Accuracy (`SK-001`)** | Macro-F1 ≥ 0.85 | Golden dataset of 500+ labeled `si`/`ta`/`en` road reports. |
| **Duplicate Detection (`SK-003`)** | Precision ≥ 0.90, Recall ≥ 0.82 | Paired duplicate/non-duplicate spatial + text benchmark. |
| **Image Understanding (`SK-002`)** | ≥ 85% accuracy, < 3% hallucination | Human-labeled Sri Lankan road damage image set (day/night/rain). |
| **Authority Identification (`SK-005`)** | Top-1 ≥ 88% | Stratified test set across RDA (E/A/B), PRDA (C/D), and Local Authorities. |
| **Tool Selection Accuracy** | ≥ 95% valid tool + schema calls | LangGraph trajectory evaluation in CI. |
| **Task Completion Rate** | ≥ 97% without unhandled exceptions | End-to-end replay suite. |
| **Repair Verification (`SK-010`)** | ≥ 85% human agreement | Before/after image pairs evaluated against Moderator decisions. |
| **Latency (`NFR-013`)** | p95 < 15s for intake triage | LangSmith + OTel production telemetry. |
| **Human Override Rate** | Tracked < 15% | Ratio of Moderator/Support overrides to total AI proposals. |

---

## 2. Repeatable Testing Workflow
1. **Offline CI Eval:** Run `pytest` + LangSmith dataset evaluation on every prompt, skill, or model version change before deployment.
2. **Shadow Mode:** Run new agent versions in parallel on anonymized traffic without writing to production incident fields before promotion.
