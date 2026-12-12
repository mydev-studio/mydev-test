---
name: release-readiness-gate
description: >-
  Final Stage 4 Go/No-Go gatekeeper skill. Re-runs all automated suites fresh
  (Iron Law exit 0), verifies RISKS.md Definition of Done, prepares a 5-minute
  solo dogfooding checklist, and publishes QA_REPORT.md (GO_FOR_DEPLOY) +
  HANDOFF.md with CI gate commands and post-deploy smoke tests for mydev-deploy.
---

# Release Readiness Gate (`QA_REPORT.md` + `HANDOFF.md`)

Prevents shipping on gut feeling by turning QA evidence into a clear **`GO_FOR_DEPLOY`** or **`BLOCKED`** decision and equipping **Stage 5 (`mydev-deploy`)** with exact CI and post-deploy smoke commands.

## Gate Criteria (ALL Must Hold for `GO_FOR_DEPLOY`)
1. **Fresh Iron Law Evidence:** Full unit, integration, lint/typecheck, and Tier-1 E2E suites executed fresh after final edits with **`exit code 0`**.
2. **Zero Open P0/P1 Blockers:** Every critical bug, security probe failure (`SEC-01..`), or `critical`/`serious` WCAG AA violation is fixed and verified.
3. **Spec & DoD Traceability:** Every `AC-xx` and `EC-xx` in `SPEC.md` and every check in `RISKS.md`'s Definition of Done is accounted for.
4. **5-Minute Solo Dogfooding Checklist:** Include a crisp, concrete 3–5 item manual sanity checklist so the solo developer experiences the Golden Path firsthand before production launch.

## Stage 5 Handoff Requirements (`HANDOFF.md`)
Always provide Stage 5 (`mydev-deploy`) with:
- Exact **Pre-Merge PR CI command** (lint + typecheck + unit/integration)
- Exact **Pre-Deploy E2E command** (Playwright / CLI Tier-1 smoke suite)
- Exact **Security/Dependency audit command**
- Concrete **Post-Deploy Production Smoke Tests** (health endpoint, core read/login render, Golden Path sanity check)
- List of **Required Environment Variable Names** (NAMES ONLY — NEVER secret values)

## Outputs
1. `<workspace-root>/docs/04-test/<slug>/QA_REPORT.md`
2. `<workspace-root>/docs/04-test/<slug>/HANDOFF.md`
