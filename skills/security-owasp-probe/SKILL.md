---
name: security-owasp-probe
description: >-
  Shift-left solo security audit combining static scans (secret leak detection,
  dependency vulnerability audit) with dynamic runtime probing of ARCH.md's
  Threat Model Lite (TM-01..TM-04: auth bypass, IDOR cross-user access, input
  injection, and webhook signature rejection).
---

# Security & OWASP Shift-Left Probe (`security-owasp-probe`)

Automates the highest-ROI security checks a solo developer needs before going public. **Run strictly against localhost or isolated staging.**

## 1. Static Hygiene Scans
- **Secret Leak Scan:** Inspect tracked files and `git diff` (or run `trufflehog`/`gitleaks` if installed) to ensure **zero** API keys, DB connection strings, private tokens, or `.env` files are committed.
- **Dependency Vulnerability Audit:** Run the ecosystem's built-in audit (`npm audit --audit-level=high`, `pip-audit`, `govulncheck`, `cargo audit`, etc.) and report any `CRITICAL` / `HIGH` advisories.
- **Sensitive Log Check:** Verify error responses and logs do NOT dump stack traces, SQL queries, JWTs, or secret headers to end users.

## 2. Dynamic Runtime Threat Probes (`TM-01..TM-04`)
Write or execute targeted automated tests proving:
- **`SEC-01` (`TM-01` Auth Bypass):** Calling any private endpoint/action without a valid session/token returns `401 Unauthorized` (never `200` or silent fallback).
- **`SEC-02` (`TM-02` IDOR / Ownership Isolation):** Authenticating as **User A** and attempting to `GET`/`PATCH`/`DELETE` a resource ID belonging to **User B** returns `403 Forbidden` or `404 Not Found` with zero data leaked.
- **`SEC-03` (`TM-03` Injection & Malformed Input):** Submitting SQL-like payloads, oversized strings, wrong JSON types, or script tags (`<script>`) is cleanly rejected (`400`) or safely escaped.
- **`SEC-04` (`TM-04` Webhook & Rate/Abuse Baseline):** Sending a webhook request with a tampered/missing HMAC signature returns `400`/`401` and does NOT mutate database state.

## Blocking Policy
Any confirmed `SEC-01..SEC-04` failure or committed secret is an automatic **`P0 BLOCKER`** — fix immediately and add a permanent automated security test before issuing `GO_FOR_DEPLOY`.
