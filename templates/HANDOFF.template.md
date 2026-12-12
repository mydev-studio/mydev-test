# HANDOFF: Stage 4 (`mydev-test`) → Stage 5 (`mydev-deploy`)

- **Slug:** `<slug>`
- **Release Verdict:** `GO_FOR_DEPLOY`
- **Quality Gate (`validate_test.py`):** `PASS`

---

## 1. Source-of-Truth QA Artifacts
Stage 5 (`mydev-deploy`) MUST wire these verified checks into CI/CD and production launch:
1. `docs/04-test/<slug>/TEST_PLAN.md` *(Tier-1 E2E, Contract, Security & A11y coverage)*
2. `docs/04-test/<slug>/QA_REPORT.md` *(Fresh `exit 0` verification proof & `GO_FOR_DEPLOY` verdict)*

## 2. CI/CD Gate Commands for Stage 5 (`mydev-deploy`)
- **Pre-Merge / PR Gate:** `<exact lint + typecheck + unit/integration command>`
- **Pre-Deploy / Staging E2E Gate:** `<exact Playwright/CLI E2E command>`
- **Security / Dependency Gate:** `<exact audit command>`

## 3. Post-Deploy Production Smoke Tests (Must Run Immediately After Launch)
1. **Health / Boot Check:** `<e.g., GET https://<prod-domain>/api/health -> 200 OK>`
2. **Core Read/Entry Check:** `<e.g., Landing/Login page renders with 0 console/5xx errors>`
3. **Critical Transaction Check:** `<e.g., Authenticated test account completes Golden Path smoke check>`

## 4. Environment & Release Prerequisites
- **Required Env Vars (Names Only — Never Values):** `<e.g., DATABASE_URL, AUTH_SECRET, STRIPE_WEBHOOK_SECRET>`
- **Database Migrations Ready:** `<Yes — versioned migrations verified up/down | N/A (Stateless)>`
- **Expected Next Stage Output (`docs/05-deploy/<slug>/`):** CI/CD pipeline config, production deployment runbook, verified post-deploy smoke test report, monitoring/alerting setup, & `HANDOFF.md` for Stage 6 (`mydev-ops`).
