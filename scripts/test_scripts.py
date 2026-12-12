#!/usr/bin/env python3
"""Unit tests for MyDev Test scripts (detect_test_stack.py & validate_test.py)."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from detect_test_stack import detect_test_stack, format_markdown
from validate_test import validate_test_dir


def _write_valid_qa(test_dir: Path) -> None:
    (test_dir / "TEST_PLAN.md").write_text(
        """# TEST PLAN: Solo Invoice Tracker

- **Slug:** `invoice-tracker`
- **Target Environment:** `http://localhost:3000`

## 1. Tier-1 Critical-Path E2E Matrix
- `E2E-01`: Login & create invoice (`AC-01`)
- `E2E-02`: Webhook payment sync (`AC-02`)

## 2. API Integration Matrix
- `INT-01`: `C-01` invalid payload returns 400 (`EC-01`)

## 3. Edge Cases Matrix
- `EC-01`: Empty invoice list shows CTA
- `EC-02`: Network failure shows retry banner

## 4. Security Probes
- `SEC-01`: Unauthenticated request rejected (401)
- `SEC-02`: Cross-user IDOR rejected (403)
""",
        encoding="utf-8",
    )

    (test_dir / "QA_REPORT.md").write_text(
        """# QA REPORT: Solo Invoice Tracker

- **Release Verdict:** `GO_FOR_DEPLOY`
- **Open P0/P1 Blockers:** `0`

## 1. Fresh Automated Suite Evidence
| Suite | Command | Exit Code | Summary |
| :--- | :--- | :---: | :--- |
| Integration | `npm test` | `0` | 14/14 passed |
| E2E | `npx playwright test` | `0` | 2/2 passed in 18s |

## 3. Security & Dependency Audit Results
- Secret Leak Scan: PASS (0 secrets)
- Dependency Audit: PASS (0 high/critical)
- Runtime Probes: SEC-01, SEC-02 PASS

## 4. Accessibility (WCAG AA) Audit Results
- Status: PASS (0 critical/serious axe-core violations)
""",
        encoding="utf-8",
    )

    (test_dir / "HANDOFF.md").write_text(
        """# HANDOFF: Stage 4 -> Stage 5 (`mydev-deploy`)

Review `TEST_PLAN.md` and `QA_REPORT.md` before configuring CI/CD in `docs/05-deploy/invoice-tracker/`.

## Post-Deploy Production Smoke Tests
1. `GET /api/health -> 200 OK`
""",
        encoding="utf-8",
    )


class TestDetectTestStack(unittest.TestCase):
    def test_detects_playwright_vitest_axe_and_upstream_build(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            pkg = {
                "dependencies": {"react": "19.0.0", "next": "15.0.0"},
                "devDependencies": {
                    "@playwright/test": "1.50.0",
                    "@axe-core/playwright": "4.10.0",
                    "vitest": "3.0.0",
                },
            }
            (root / "package.json").write_text(json.dumps(pkg), encoding="utf-8")
            build_dir = root / "docs" / "03-build" / "invoice-tracker"
            build_dir.mkdir(parents=True)
            (build_dir / "HANDOFF.md").write_text("# Handoff\n", encoding="utf-8")

            res = detect_test_stack(root)
            self.assertEqual(res["ui_surface"], "ui")
            self.assertIn("Playwright", res["e2e_runners"])
            self.assertIn("Vitest", res["unit_integration_runners"])
            self.assertIn("axe-core", res["a11y_tools"])
            self.assertEqual(res["upstream_build_handoffs"], ["docs/03-build/invoice-tracker"])
            self.assertIn("Playwright", format_markdown(res))


class TestValidateTest(unittest.TestCase):
    def test_valid_qa_with_stage1_traceability_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_test, tempfile.TemporaryDirectory() as tmp_plan:
            test_dir = Path(tmp_test)
            plan_dir = Path(tmp_plan)
            _write_valid_qa(test_dir)
            (plan_dir / "SPEC.md").write_text("`AC-01` `AC-02` `EC-01` `EC-02`\n", encoding="utf-8")

            res = validate_test_dir(test_dir, plan_dir=plan_dir)
            self.assertEqual(res["status"], "PASS", res["errors"])
            self.assertEqual(res["metrics"]["release_verdict"], "GO_FOR_DEPLOY")

    def test_missing_spec_ac_or_ec_traceability_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_test, tempfile.TemporaryDirectory() as tmp_plan:
            test_dir = Path(tmp_test)
            plan_dir = Path(tmp_plan)
            _write_valid_qa(test_dir)
            (plan_dir / "SPEC.md").write_text("`AC-01` `AC-02` `AC-03` `EC-01` `EC-03`\n", encoding="utf-8")

            res = validate_test_dir(test_dir, plan_dir=plan_dir)
            self.assertEqual(res["status"], "FAIL")
            self.assertTrue(any("AC-03" in e for e in res["errors"]))
            self.assertTrue(any("EC-03" in e for e in res["errors"]))

    def test_blocked_verdict_and_open_blockers_fail(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_test:
            test_dir = Path(tmp_test)
            _write_valid_qa(test_dir)
            qa = (test_dir / "QA_REPORT.md").read_text(encoding="utf-8")
            qa = qa.replace("`GO_FOR_DEPLOY`", "`BLOCKED`").replace("`0`", "`2`", 1)
            (test_dir / "QA_REPORT.md").write_text(qa, encoding="utf-8")

            res = validate_test_dir(test_dir)
            self.assertEqual(res["status"], "FAIL")
            self.assertTrue(any("BLOCKED" in e for e in res["errors"]))
            self.assertTrue(any("2 open P0/P1" in e for e in res["errors"]))

    def test_missing_smoke_test_in_handoff_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_test:
            test_dir = Path(tmp_test)
            _write_valid_qa(test_dir)
            (test_dir / "HANDOFF.md").write_text(
                "# HANDOFF -> `mydev-deploy`\nSee `TEST_PLAN.md` and `QA_REPORT.md`.\n",
                encoding="utf-8",
            )
            res = validate_test_dir(test_dir)
            self.assertEqual(res["status"], "FAIL")
            self.assertTrue(any("Smoke Tests" in e for e in res["errors"]))

    def test_over_ten_e2e_tests_emits_warning_only(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_test:
            test_dir = Path(tmp_test)
            _write_valid_qa(test_dir)
            extra = "\n".join(f"- `E2E-{i:02d}`: Flow {i}" for i in range(3, 13))
            tp = (test_dir / "TEST_PLAN.md").read_text(encoding="utf-8")
            (test_dir / "TEST_PLAN.md").write_text(tp + "\n" + extra + "\n", encoding="utf-8")

            res = validate_test_dir(test_dir)
            self.assertEqual(res["status"], "PASS", res["errors"])
            self.assertTrue(any("cap is <= 10" in w for w in res["warnings"]))


if __name__ == "__main__":
    unittest.main()
