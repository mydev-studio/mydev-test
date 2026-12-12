# QA REPORT: <Project / Feature Title>

- **Slug:** `<slug>`
- **Environment Tested:** `<localhost / isolated staging>`
- **Release Verdict:** `GO_FOR_DEPLOY | BLOCKED`
- **Open P0/P1 Blockers:** `0`

---

## 1. Fresh Automated Suite Evidence (Iron Law)

| Suite | Command Executed | Exit Code | Summary |
| :--- | :--- | :---: | :--- |
| Unit & Integration | `<exact command>` | `0` | `<e.g., 24/24 passed>` |
| Critical-Path E2E | `<exact command>` | `0` | `<e.g., 6/6 passed in 34s>` |
| Lint / Typecheck | `<exact command>` | `0` | `<0 errors>` |

## 2. Explore & Crystallize Summary
- **Live Browser / Runtime Diagnostics:** `<Console errors: 0 | Unexpected 4xx/5xx network responses: 0 | Silent failures checked>`
- **Crystallized Permanent Tests Added:** `<list permanent test file paths committed>`

## 3. Security & Dependency Audit Results
- **Secret Leak Scan:** `PASS (0 secrets detected)`
- **Dependency Audit:** `<e.g., PASS (0 critical/high advisories)>`
- **Runtime Threat Probes (`TM-01..`):** `<All SEC-01..SEC-04 verified PASS>`

## 4. Accessibility (WCAG AA) Audit Results
- **Status:** `<PASS (0 critical/serious axe-core violations, keyboard & 375px verified) | N/A (Headless/CLI)>`

## 5. Defects Found, Triaged & Resolved
- `<None, or list Defect ID, Type (App Bug / Locator Flake / Env), Root Cause, Fix Commit, and Regression Test>`

## 6. Definition of Done & Solo Dogfooding Checklist (5-Minute Manual Check)
- [ ] All `SPEC.md` Acceptance Criteria (`AC-01..`) and Edge Cases (`EC-01..`) verified.
- [ ] All `RISKS.md` Definition of Done criteria satisfied.
- [ ] Solo developer walked through the Golden Path end-to-end on local/staging without friction.
