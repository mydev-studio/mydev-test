# Scoped Rules: `mydev-test` (MyDev Studio — Stage 4: Targeted QA, E2E, Security, A11y & Release Gate)

> **Scope Boundary:** These rules apply **only** when running Stage 4 QA planning, exploratory browser testing, E2E automation, contract/integration testing, security/accessibility audits, flake triage, or release readiness sign-off from `mydev-test`. Do **not** let these rules interfere with unrelated Stage 1–3 or deployment sessions.

---

## 1. Deterministic Output Contract (`docs/04-test/`)

All Stage 4 QA deliverables MUST be written to the active project root under:

```text
<workspace-root>/docs/04-test/<slug>/
├── notes/
│   ├── 00-test-stack.md       # Detected test runners, security scanners & upstream build
│   └── 01-exploratory-log.md  # Optional: console/network findings from live exploration
├── TEST_PLAN.md               # Spec-first risk matrix: Tier-1 E2E (<=10), Contract, EC-xx, TM-xx, A11y
├── QA_REPORT.md               # Fresh execution evidence, defects/fixes, Security/A11y, GO_FOR_DEPLOY verdict
└── HANDOFF.md                 # Structured contract for Stage 5 (mydev-deploy: CI test cmd & smoke tests)
```

Fallback order:
1. Active project/workspace root: `<workspace-root>/docs/04-test/<slug>/`
2. Explicit user path override if specified in the prompt
3. No active workspace fallback: `~/.gemini/antigravity/scratch/docs/04-test/<slug>/`

---

## 2. Hard QA Guardrails

1. **Staging / Local-Only Safety Guard:** NEVER run exploratory, destructive, or security probes against a live production database or real customer accounts. Always target `localhost` or an isolated staging environment with dummy test data.
2. **Spec-First Anti-Bias Rule:** Derive `TEST_PLAN.md` directly from `docs/01-plan/<slug>/SPEC.md` (`AC-xx`, `EC-xx`), `RISKS.md` (`DoD`), and `docs/02-design/<slug>/CONTRACTS.md` (`C-xx`) BEFORE inspecting implementation details, eliminating developer happy-path bias.
3. **Solo Tier-1 E2E Cap (`<= 10` Flows, `< 2 min`):** Never build a bloated 80-test flaky UI suite. Protect the top 5–10 Tier-1 flows (Auth, Money/Core Loop, Persistence) using resilient locators (`getByRole`, `getByLabel`, `getByTestId`) and API/`storageState` auth injection.
4. **Zero Static Sleeps:** Strictly ban arbitrary `sleep(3000)` / `waitForTimeout` in E2E tests. Use auto-waiting web-first assertions (`toBeVisible`, `toHaveText`) or deterministic readiness checks.
5. **The Iron Law (`GO_FOR_DEPLOY` Evidence):** Never issue `Release Verdict: GO_FOR_DEPLOY` without fresh observed `exit code 0` across all automated suites, verified security/secret checks, and `0` unfixed P0/P1 defects.
6. **Zero Placeholders:** Never leave `TBD`, `TODO`, `FIXME`, or template angle brackets in final Stage 4 artifacts.
7. **Bilingual Adaptive:** Match the user's prompt language (Indonesian or English) in conversations and QA reports.
