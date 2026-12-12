# MyDev Test (`mydev-test`)

> **Part of [MyDev Studio](https://github.com/mydev-studio)** — 6 Modular AI Agent Plugins for Solo Software Developers.

`mydev-test` adalah plugin **Tahap 4 (Spec-First Targeted QA, Explore & Crystallize E2E, API/Contract Integration QA, Shift-Left Security & WCAG AA Audit, Flake Triage, & Release Readiness Gate)** untuk **Antigravity** dan **Claude Code** (`plugin.json` + `.claude-plugin/plugin.json`).

Menguji hasil **`docs/03-build/<slug>/`** secara objektif terhadap `SPEC.md` (`AC-xx`, `EC-xx`), `CONTRACTS.md`, dan `ARCH.md` (`TM-xx`), lalu menerbitkan **`docs/04-test/<slug>/QA_REPORT.md`** (`GO_FOR_DEPLOY`) & **`HANDOFF.md`** berisi perintah CI dan *post-deploy smoke tests* untuk **Tahap 5 (`mydev-deploy`)**.

---

## Fitur Utama

- **Spec-First QA Matrix (`spec-first-qa-matrix`):** Menurunkan `TEST_PLAN.md` langsung dari `SPEC.md` & `CONTRACTS.md` *sebelum membaca kode implementasi* (anti developer bias), dibatasi **5–10 Tier-1 Critical-Path E2E** (`< 2 menit`).
- **Explore & Crystallize (`explore-and-crystallize`):** Menjelajahi aplikasi nyata di localhost/staging via **Playwright MCP + Chrome DevTools MCP** (atau built-in `browser` subagent) untuk menangkap silent console/network errors, lalu mengkristalkannya menjadi skrip E2E permanen dengan resilient locators (`getByRole`/`getByLabel`, zero static sleeps).
- **API/CLI Contract Integration QA (`api-contract-integration-qa`):** Verifikasi endpoint/CLI nyata, standard error envelope, webhook idempotency, & brownfield non-regression.
- **Shift-Left Security & A11y (`security-owasp-probe` + `a11y-wcag-audit`):** Scan secret leak, dependency audit, uji runtime **`TM-01..TM-04`** (auth bypass, IDOR, injection, invalid HMAC), dan audit **WCAG 2.1/2.2 AA** (`axe-core`, keyboard-only, `375px` mobile).
- **Flake Triage (`flake-triage-and-fix`):** Memisahkan *App Bug* vs *Locator Flake* vs *Env Timeout* dengan verifikasi deterministik berulang.
- **Release Readiness Gate (`release-readiness-gate`):** Iron Law (`exit 0` segar), 0 open P0/P1 blockers, checklist dogfooding 5 menit, vonis `GO_FOR_DEPLOY`, & `HANDOFF.md` untuk `mydev-deploy`.

---

## Struktur Komponen

### 1. 8 Skills Modular (`skills/`)
1. **`test-orchestrator`** *(Entry Point Utama)* — Menjalankan 6 fase penuh dari `docs/03-build/` hingga `validate_test.py PASS`.
2. **`spec-first-qa-matrix`** — Menyusun `TEST_PLAN.md` berbasis risiko & bebas bias implementasi.
3. **`explore-and-crystallize`** — Eksplorasi live app (Playwright/DevTools MCP/Browser) → E2E permanen.
4. **`api-contract-integration-qa`** — Pengujian kontrak API/CLI/DB, webhook idempotency & non-regresi.
5. **`security-owasp-probe`** — Secret scan, dependency audit, & uji runtime `TM-01..TM-04`.
6. **`a11y-wcag-audit`** — Audit WCAG AA (`axe-core`, keyboard nav, kontras, `375px`) — `N/A` jika Headless.
7. **`flake-triage-and-fix`** — Diagnosis & perbaikan tes flaky (ban `waitForTimeout`/`sleep`).
8. **`release-readiness-gate`** — Verifikasi DoD, dogfooding checklist, `QA_REPORT.md`, & `HANDOFF.md`.

### 2. 4 Subagents Spesialis (`agents/`)
- **`qa-matrix-architect`** — Planner spec-first anti-bias.
- **`e2e-explorer-automator`** — Explorer live app, E2E crystallizer, & flake fixer.
- **`security-a11y-prober`** — Auditor adversarial security (`TM-xx`) & WCAG AA.
- **`release-gatekeeper`** — Gatekeeper independen Go/No-Go (`GO_FOR_DEPLOY` / `BLOCKED`).

---

## Konvensi Output di Project (`docs/04-test/`)

```text
<project-root>/docs/04-test/<slug>/
├── notes/
│   ├── 00-test-stack.md
│   └── 01-exploratory-log.md
├── TEST_PLAN.md
├── QA_REPORT.md
└── HANDOFF.md
```

---

## Instalasi

### Windows (PowerShell)
```powershell
irm https://raw.githubusercontent.com/mydev-studio/mydev-test/main/install.ps1 | iex
```

### macOS / Linux / WSL / Git Bash
```bash
curl -fsSL https://raw.githubusercontent.com/mydev-studio/mydev-test/main/install.sh | bash
```

### Verifikasi Script Lokal
```bash
python -m unittest discover -s scripts -p "test_*.py" -v
```
