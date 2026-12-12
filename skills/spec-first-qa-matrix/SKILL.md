---
name: spec-first-qa-matrix
description: >-
  Builds a risk-first, anti-developer-bias TEST_PLAN.md directly from SPEC.md
  (AC-xx, EC-xx), CONTRACTS.md (C-xx), ARCH.md (TM-xx), and RISKS.md BEFORE
  inspecting implementation code—capping E2E at 5-10 high-value Tier-1 flows.
---

# Spec-First QA Matrix (`TEST_PLAN.md`)

Solves solo developer happy-path blindness by designing tests strictly from **specifications and user risk**, never by reverse-engineering the already-written code.

## Required Inputs (Read ONLY Specs First)
- `docs/01-plan/<slug>/SPEC.md` (`AC-01..`, `EC-01..`)
- `docs/01-plan/<slug>/RISKS.md` (`Definition of Done`, `Blast Radius / Regression Watchlist`)
- `docs/02-design/<slug>/CONTRACTS.md` (`C-01..`) & `ARCH.md` (`TM-01..`)
- Template: `templates/TEST_PLAN.template.md`

## Solo Testing Pyramid Rules
1. **Tier-1 Critical-Path E2E Cap (`5–10` Flows Max, `< 2 min`):**
   - Only include do-or-die flows: **Auth/Entry**, **Money/Core Golden Path**, and **Persistence/Reload**.
   - Never waste E2E tests on static marketing copy, tooltips, or minor CSS tweaks.
2. **Contract & Integration Matrix (`INT-01..`):**
   - Cover every `C-xx` endpoint/CLI command: happy path, invalid input (`400`), unauthorized (`401`/`403`), idempotency, and brownfield regression targets.
3. **100% Edge Case & Threat Traceability:**
   - Every `EC-xx` in `SPEC.md` and `TM-xx` in `ARCH.md` MUST map to an explicit test or probe row (`EC-xx`, `SEC-xx`).
4. **UI vs Headless Scope:**
   - For UI apps, define WCAG AA scope on Golden Path screens.
   - For Headless/CLI/API projects, mark Accessibility Scope explicitly as `N/A (Headless/CLI)`.

## Output
Save to `<workspace-root>/docs/04-test/<slug>/TEST_PLAN.md`.
