---
name: flake-triage-and-fix
description: >-
  Diagnoses failing or intermittent E2E/integration tests by separating genuine
  Application Bugs from Locator Flakes and Environment Timeouts, replacing
  brittle selectors and static sleeps with deterministic web-first assertions.
---

# Flake Triage & Fix (`flake-triage-and-fix`)

A flaky test suite is worse than no test suite because solo developers stop trusting it and ignore real failures.

## 3-Bucket Root-Cause Triage
Whenever an automated test fails, inspect the trace, console log, and network log to classify it strictly into ONE bucket before editing:

1. **Application Bug *(Real Defect)*:**
   - Uncaught exception, wrong HTTP status, race condition in app code, or violated `AC-xx`.
   - **Action:** Fix the root cause in application code (surgical edit, zero hacks), keep the test as a permanent regression guard, and record the defect in `QA_REPORT.md`.
2. **Locator / Timing Flake *(Test Defect)*:**
   - Brittle CSS/XPath selector, shared mutable test data across parallel tests, or missing wait for network/DOM state.
   - **Action:** Replace brittle selectors with `getByRole`/`getByLabel`/`getByTestId`, isolate test fixtures/seed data, and replace ANY `sleep()`/`waitForTimeout()` with auto-waiting assertions (`toBeVisible`, `waitForResponse`).
3. **Environment / Setup Issue:**
   - Local server not ready, missing test env var, or unapplied test DB migration.
   - **Action:** Fix the test harness/setup script (e.g., Playwright `webServer` readiness URL or deterministic test DB reset) so tests pass cleanly on a fresh run.

## Determinism Proof
After fixing any flaky test, run the affected test **at least 2 consecutive times** (e.g., `--repeat-each=2` in Playwright) and verify `100%` pass rate (`exit code 0`).
