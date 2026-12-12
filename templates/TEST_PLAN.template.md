# TEST PLAN: <Project / Feature Title>

- **Slug:** `<slug>`
- **Upstream Build Handoff:** `docs/03-build/<slug>/HANDOFF.md`
- **Target Environment:** `<e.g., http://localhost:3000 (isolated local DB) | CLI local sandbox>`
- **UI Mode:** `<Web App | Mobile App | Headless/CLI>`

---

## 1. Tier-1 Critical-Path E2E Matrix (Cap: 5–10 Flows, Target < 2 min)
| Test ID | Critical User Journey | Traces To | Resilient Locator / Entry | Expected Observable Outcome |
| :--- | :--- | :--- | :--- | :--- |
| `E2E-01` | `<Auth / Entry flow>` | `AC-01` | `<e.g., getByRole('button', { name: ... })>` | `<User enters workspace cleanly, 0 console/5xx errors>` |
| `E2E-02` | `<Golden Path core value flow>` | `AC-02` | `<Entry point>` | `<Core entity created & persisted after reload>` |

## 2. API / CLI Contract & Integration Matrix
| Test ID | Contract / Flow | Traces To | Verification Focus |
| :--- | :--- | :--- | :--- |
| `INT-01` | `<C-01 happy & invalid input>` | `C-01`, `AC-01` | `<Status code, standard error envelope, DB state>` |
| `INT-02` | `<Brownfield non-regression or webhook idempotency>` | `EC-02` | `<Existing routes unaffected / duplicate event ignored>` |

## 3. Edge Cases Matrix (`SPEC.md` Coverage)
| Edge Case ID | Scenario | Automated or Exploratory Check | Expected Behavior |
| :--- | :--- | :--- | :--- |
| `EC-01` | `<Empty / zero-data state>` | `<E2E / Integration>` | `<Clear empty state + primary CTA>` |
| `EC-02` | `<External / network error>` | `<Mocked failure / Exploratory>` | `<Actionable error banner + retry, no data loss>` |

## 4. Security & Threat Model Probes (`ARCH.md` Coverage)
| Probe ID | Threat Ref | Test Attack / Check | Pass Criterion |
| :--- | :---: | :--- | :--- |
| `SEC-01` | `TM-01` | Unauthenticated access to private route/command | Rejected (`401` / explicit auth error) |
| `SEC-02` | `TM-02` | Cross-user IDOR attempt (User A -> User B resource) | Rejected (`403`/`404`, zero data leak) |
| `SEC-03` | `TM-03` | Malformed / injection payload | Rejected (`400 VALIDATION_ERROR`) |
| `SEC-04` | `TM-04` | Secret scan + dependency audit + invalid webhook signature | `0` leaked secrets, `0` critical vulns, invalid HMAC rejected |

## 5. Accessibility (WCAG 2.1/2.2 AA) Scope
- `<e.g., axe-core scan on core screens + keyboard-only Golden Path + 375px mobile viewport — or N/A (Headless/CLI)>`
