#!/usr/bin/env python3
"""Automated Quality Gate validator for MyDev Test (Stage 4).

Python 3.9+ stdlib only. Zero external dependencies.
Validates Stage 4 QA deliverables (TEST_PLAN.md, QA_REPORT.md, HANDOFF.md),
checks AC-xx & EC-xx traceability against Stage 1 SPEC.md, enforces fresh
exit code 0 evidence, zero open P0/P1 blockers, GO_FOR_DEPLOY verdict, and
post-deploy smoke test handoff for Stage 5 (mydev-deploy).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

REQUIRED_FILES = ("TEST_PLAN.md", "QA_REPORT.md", "HANDOFF.md")

PLACEHOLDER_PATTERNS = [
    (re.compile(r"\bTBD\b"), "TBD placeholder"),
    (re.compile(r"\bTODO\b"), "TODO placeholder"),
    (re.compile(r"\bFIXME\b"), "FIXME placeholder"),
    (re.compile(r"lorem\s+ipsum", re.IGNORECASE), "Lorem ipsum placeholder"),
    (
        re.compile(r"<\s*(?:slug|Project / Feature Title|exact command[^>]*|prod-domain)>"),
        "Unfilled template angle-bracket placeholder",
    ),
    (re.compile(r"\[\s*(?:insert|isi di sini|placeholder)[^\]]*\]", re.IGNORECASE), "Unfilled bracket placeholder"),
]

FENCED_CODE_RE = re.compile(r"```.*?```", re.DOTALL)
E2E_ID_RE = re.compile(r"\bE2E-\d{2,}\b")
INT_ID_RE = re.compile(r"\bINT-\d{2,}\b")
SEC_ID_RE = re.compile(r"\bSEC-\d{2,}\b")
AC_ID_RE = re.compile(r"\bAC-\d{2,}\b")
EC_ID_RE = re.compile(r"\bEC-\d{2,}\b")
EXIT_ZERO_RE = re.compile(
    r"exit\s*(?:code)?\s*[:=]?\s*`?0`?|pass\s*\(\s*exit\s*0\s*\)|\|\s*`?0`?\s*\|",
    re.IGNORECASE,
)


def strip_code_blocks(text: str) -> str:
    return FENCED_CODE_RE.sub("", text)


def validate_test_dir(test_dir: Path, plan_dir: Path | None = None) -> dict[str, Any]:
    test_dir = test_dir.resolve()
    errors: list[str] = []
    warnings: list[str] = []

    if not test_dir.exists() or not test_dir.is_dir():
        return {
            "status": "FAIL",
            "test_dir": str(test_dir),
            "errors": [f"Test directory does not exist: {test_dir}"],
            "warnings": [],
            "metrics": {},
        }

    # 1. Required files check
    contents: dict[str, str] = {}
    for filename in REQUIRED_FILES:
        fpath = test_dir / filename
        if not fpath.is_file():
            errors.append(f"Missing required artifact: {filename}")
        else:
            text = fpath.read_text(encoding="utf-8", errors="replace")
            if not text.strip():
                errors.append(f"Artifact is empty: {filename}")
            contents[filename] = text

    # 2. Placeholder check
    for filename, text in contents.items():
        clean = strip_code_blocks(text)
        for pattern, label in PLACEHOLDER_PATTERNS:
            if pattern.search(clean):
                errors.append(f"{filename}: contains unresolved {label}")

    # 3. TEST_PLAN.md checks
    e2e_ids: set[str] = set()
    int_ids: set[str] = set()
    sec_ids: set[str] = set()
    if "TEST_PLAN.md" in contents:
        tp = contents["TEST_PLAN.md"]
        e2e_ids = set(E2E_ID_RE.findall(tp))
        int_ids = set(INT_ID_RE.findall(tp))
        sec_ids = set(SEC_ID_RE.findall(tp))

        if not e2e_ids and not int_ids:
            errors.append("TEST_PLAN.md: must define at least one E2E-xx or INT-xx test scenario")
        if len(e2e_ids) > 10:
            warnings.append(
                f"TEST_PLAN.md: defines {len(e2e_ids)} E2E tests (solo recommended Tier-1 cap is <= 10 flows to avoid flake bloat)"
            )
        if not sec_ids:
            errors.append("TEST_PLAN.md: missing security probes (expected SEC-01, ...)")

    # 4. Cross-stage traceability against Stage 1 SPEC.md
    if plan_dir is not None and ("TEST_PLAN.md" in contents or "QA_REPORT.md" in contents):
        spec_file = plan_dir.resolve() / "SPEC.md"
        if not spec_file.is_file():
            warnings.append(f"Stage 1 SPEC.md not found at {spec_file}; skipped AC/EC traceability check")
        else:
            spec_text = spec_file.read_text(encoding="utf-8", errors="replace")
            combined_qa = contents.get("TEST_PLAN.md", "") + "\n" + contents.get("QA_REPORT.md", "")

            expected_acs = set(AC_ID_RE.findall(spec_text))
            covered_acs = set(AC_ID_RE.findall(combined_qa))
            missing_acs = sorted(expected_acs - covered_acs)
            if missing_acs:
                errors.append(f"Stage 4 QA missing SPEC.md Acceptance Criteria coverage: {', '.join(missing_acs)}")

            expected_ecs = set(EC_ID_RE.findall(spec_text))
            covered_ecs = set(EC_ID_RE.findall(combined_qa))
            missing_ecs = sorted(expected_ecs - covered_ecs)
            if missing_ecs:
                errors.append(f"Stage 4 QA missing SPEC.md Edge Case coverage: {', '.join(missing_ecs)}")

    # 5. QA_REPORT.md checks (Iron Law, Zero P0/P1, GO_FOR_DEPLOY)
    release_verdict = "UNKNOWN"
    if "QA_REPORT.md" in contents:
        qa = contents["QA_REPORT.md"]
        qa_lower = qa.lower()

        if not EXIT_ZERO_RE.search(qa):
            errors.append("QA_REPORT.md: missing fresh execution evidence with exit code 0")

        verdict_match = re.search(
            r"release\s+verdict\*?\*?\s*:\*?\*?\s*`?(GO_FOR_DEPLOY|BLOCKED)`?",
            qa,
            re.IGNORECASE,
        )
        if not verdict_match:
            errors.append("QA_REPORT.md: missing explicit 'Release Verdict: GO_FOR_DEPLOY' line")
        else:
            release_verdict = verdict_match.group(1).upper()
            if release_verdict != "GO_FOR_DEPLOY":
                errors.append(f"QA_REPORT.md: Release Verdict is '{release_verdict}' (must be GO_FOR_DEPLOY before Stage 5)")

        blocker_match = re.search(
            r"open\s+p0/p1\s+blockers\*?\*?\s*:\*?\*?\s*`?(\d+)`?",
            qa,
            re.IGNORECASE,
        )
        if not blocker_match:
            errors.append("QA_REPORT.md: missing explicit 'Open P0/P1 Blockers: 0' count")
        elif int(blocker_match.group(1)) > 0:
            errors.append(f"QA_REPORT.md: {blocker_match.group(1)} open P0/P1 blocker(s) must be resolved before deploy")

        if "security" not in qa_lower or "secret" not in qa_lower:
            errors.append("QA_REPORT.md: missing Security & Secret Leak audit results")

        if "accessibility" not in qa_lower and "wcag" not in qa_lower:
            errors.append("QA_REPORT.md: missing Accessibility (WCAG AA) audit section (or N/A Headless)")

    # 6. HANDOFF.md checks
    if "HANDOFF.md" in contents:
        handoff = contents["HANDOFF.md"]
        handoff_lower = handoff.lower()
        for ref in ("TEST_PLAN.md", "QA_REPORT.md"):
            if ref not in handoff:
                errors.append(f"HANDOFF.md: missing reference to {ref}")
        if "smoke test" not in handoff_lower:
            errors.append("HANDOFF.md: missing Post-Deploy Production Smoke Tests section for Stage 5")
        if "mydev-deploy" not in handoff_lower and "05-deploy" not in handoff_lower:
            errors.append("HANDOFF.md: missing target handoff reference to Stage 5 (mydev-deploy / 05-deploy)")

    metrics = {
        "e2e_count": len(e2e_ids),
        "integration_count": len(int_ids),
        "security_probes_count": len(sec_ids),
        "release_verdict": release_verdict,
    }

    return {
        "status": "PASS" if not errors else "FAIL",
        "test_dir": str(test_dir),
        "errors": errors,
        "warnings": warnings,
        "metrics": metrics,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate Stage 4 QA artifacts for MyDev Test.")
    parser.add_argument("test_dir", help="Path to docs/04-test/<slug> directory")
    parser.add_argument("--plan-dir", default=None, help="Optional path to Stage 1 docs/01-plan/<slug> for AC/EC traceability")
    parser.add_argument("--json", action="store_true", help="Output result as JSON")
    args = parser.parse_args(argv)

    result = validate_test_dir(
        Path(args.test_dir),
        plan_dir=Path(args.plan_dir) if args.plan_dir else None,
    )

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"STATUS: {result['status']} ({result['test_dir']})")
        if result["metrics"]:
            m = result["metrics"]
            print(
                f"METRICS: E2E={m['e2e_count']} | INT={m['integration_count']} | "
                f"SEC={m['security_probes_count']} | verdict={m['release_verdict']}"
            )
        if result["errors"]:
            print("\nERRORS:")
            for err in result["errors"]:
                print(f"  - {err}")
        if result["warnings"]:
            print("\nWARNINGS:")
            for warn in result["warnings"]:
                print(f"  - {warn}")

    return 0 if result["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
