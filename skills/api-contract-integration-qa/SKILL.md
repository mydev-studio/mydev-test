---
name: api-contract-integration-qa
description: >-
  Verifies real API, database, and CLI integration behavior against
  CONTRACTS.md (C-01..), standard error envelopes, schema validation, webhook
  idempotency, and brownfield non-regression without heavy enterprise contract
  brokers.
---

# API, CLI & DB Contract Integration QA (`api-contract-integration-qa`)

Catches 80% of backend bugs in milliseconds by exercising real route handlers, validation schemas, and test databases directly.

## Verification Checklist
1. **Contract Fidelity (`C-01..`):**
   - Exercise every endpoint/command with valid input → assert exact status code, response schema, and persisted DB state.
   - Exercise invalid/missing fields → assert exact `400 VALIDATION_ERROR` (or CLI non-zero exit + clear stderr) matching the standard error envelope in `CONTRACTS.md`.
2. **State & Persistence Integrity:**
   - Verify database constraints (`UNIQUE`, `NOT NULL`, foreign keys) fail cleanly with handled errors rather than raw unhandled `500` stack traces.
3. **Webhook & Retry Idempotency:**
   - If the app processes webhooks (Stripe, Midtrans, Lemon Squeezy, GitHub), replay the exact same `event_id` twice and assert the state mutates **only once**.
4. **Brownfield Non-Regression:**
   - Run all pre-existing integration tests AND explicitly verify every module listed in `RISKS.md`'s *Regression Watchlist* still behaves identically.
5. **Solo Type-Safety Leverage:** If using shared TypeScript/tRPC/OpenAPI clients, run the typecheck/schema-generation check fresh as part of contract verification.
