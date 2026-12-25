# FinGuard AI — QA Track Template

You inherit the ready-made FinGuard reference application in `app/main.py`. Build production-grade quality gates across:
- `tests/api/` — OpenAPI contract, filtering, error payloads, and latency regression suites (FR-08, NFR-01)
- `tests/e2e/` — Playwright E2E HITL approval flows (FR-07, FR-09)
- `tests/data_quality/` — Kafka schema-drift & DLQ quarantine checks (FR-01, FR-03, NFR-03)
- `tests/agent_evals/` — Hallucination, tool-call accuracy & prompt-injection evals (FR-05, FR-06, NFR-06)

## Task 1 — Onboarding
Add `students/<your-github-username>.md` and open a PR completing the checklist.
