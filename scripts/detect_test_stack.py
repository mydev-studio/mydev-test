#!/usr/bin/env python3
"""Test stack & upstream build detector for MyDev Test (Stage 4).

Python 3.9+ stdlib only. Zero external dependencies.
Detects installed E2E/unit/integration runners (Playwright, Cypress, Vitest,
Jest, Pytest, Go, Cargo), accessibility tools (axe-core), UI vs Headless mode,
and upstream Stage 3 build handoffs (docs/03-build/*/HANDOFF.md).
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any


def _read_json_safe(path: Path) -> dict[str, Any]:
    if not path.is_file():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8", errors="replace"))
        return data if isinstance(data, dict) else {}
    except json.JSONDecodeError:
        return {}


def detect_test_stack(workspace: Path) -> dict[str, Any]:
    root = workspace.resolve()
    if not root.exists() or not root.is_dir():
        raise FileNotFoundError(f"Workspace path does not exist or is not a directory: {root}")

    e2e_runners: list[str] = []
    unit_runners: list[str] = []
    a11y_tools: list[str] = []
    security_cmds: list[str] = []

    pkg = _read_json_safe(root / "package.json")
    all_deps: dict[str, Any] = {}
    for key in ("dependencies", "devDependencies"):
        section = pkg.get(key)
        if isinstance(section, dict):
            all_deps.update(section)

    if pkg:
        security_cmds.append("npm audit --audit-level=high")
    if "@playwright/test" in all_deps or "playwright" in all_deps or any(
        (root / f).is_file() for f in ("playwright.config.ts", "playwright.config.js")
    ):
        e2e_runners.append("Playwright")
    if "cypress" in all_deps or (root / "cypress.config.ts").is_file() or (root / "cypress.config.js").is_file():
        e2e_runners.append("Cypress")
    if "vitest" in all_deps or (root / "vitest.config.ts").is_file():
        unit_runners.append("Vitest")
    if "jest" in all_deps or (root / "jest.config.js").is_file() or (root / "jest.config.ts").is_file():
        unit_runners.append("Jest")
    if "@axe-core/playwright" in all_deps or "axe-core" in all_deps or "jest-axe" in all_deps:
        a11y_tools.append("axe-core")

    pyproject_text = ""
    if (root / "pyproject.toml").is_file():
        pyproject_text = (root / "pyproject.toml").read_text(encoding="utf-8", errors="replace").lower()
    req_text = ""
    if (root / "requirements.txt").is_file():
        req_text = (root / "requirements.txt").read_text(encoding="utf-8", errors="replace").lower()
    py_combined = pyproject_text + "\n" + req_text

    if py_combined.strip():
        security_cmds.append("pip-audit")
        if "pytest" in py_combined:
            unit_runners.append("pytest")
        else:
            unit_runners.append("python -m unittest")
        if "playwright" in py_combined:
            e2e_runners.append("Playwright (Python)")

    if (root / "go.mod").is_file():
        unit_runners.append("go test ./...")
        security_cmds.append("govulncheck ./...")
    if (root / "Cargo.toml").is_file():
        unit_runners.append("cargo test")
        security_cmds.append("cargo audit")

    ui_markers = [
        "next.config.ts", "next.config.mjs", "next.config.js",
        "vite.config.ts", "vite.config.js", "tailwind.config.ts",
        "tailwind.config.js", "pubspec.yaml", "app.json",
    ]
    has_ui = any((root / m).is_file() for m in ui_markers) or any(
        k in all_deps for k in ("react", "vue", "svelte", "next", "nuxt", "@angular/core")
    )

    build_handoffs: list[str] = []
    build_root = root / "docs" / "03-build"
    if build_root.is_dir():
        for handoff in sorted(build_root.glob("*/HANDOFF.md")):
            build_handoffs.append(handoff.parent.relative_to(root).as_posix())

    plan_specs: list[str] = []
    plan_root = root / "docs" / "01-plan"
    if plan_root.is_dir():
        for spec in sorted(plan_root.glob("*/SPEC.md")):
            plan_specs.append(spec.parent.relative_to(root).as_posix())

    return {
        "workspace": str(root),
        "ui_surface": "ui" if has_ui else "headless",
        "e2e_runners": sorted(set(e2e_runners)),
        "unit_integration_runners": sorted(set(unit_runners)),
        "a11y_tools": sorted(set(a11y_tools)),
        "recommended_security_commands": security_cmds,
        "upstream_build_handoffs": build_handoffs,
        "upstream_plan_specs": plan_specs,
    }


def format_markdown(data: dict[str, Any]) -> str:
    lines = [
        "# Stage 4 Test Stack & Upstream Scan",
        f"- **Workspace:** `{data['workspace']}`",
        f"- **Detected Surface:** `{data['ui_surface']}`",
        f"- **E2E Runners:** {', '.join(data['e2e_runners']) or 'None detected'}",
        f"- **Unit / Integration Runners:** {', '.join(data['unit_integration_runners']) or 'None detected'}",
        f"- **Accessibility Tools:** {', '.join(data['a11y_tools']) or 'None detected'}",
        f"- **Security Audit Commands:** {', '.join(f'`{c}`' for c in data['recommended_security_commands']) or 'None detected'}",
        f"- **Upstream Build Handoffs (`docs/03-build/`):** {', '.join(f'`{b}`' for b in data['upstream_build_handoffs']) or 'None'}",
        f"- **Upstream Plan Specs (`docs/01-plan/`):** {', '.join(f'`{p}`' for p in data['upstream_plan_specs']) or 'None'}",
    ]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Detect test stack and upstream build handoffs for MyDev Test.")
    parser.add_argument("path", nargs="?", default=".", help="Workspace root directory (default: .)")
    parser.add_argument("--format", choices=("markdown", "json"), default="markdown", help="Output format")
    args = parser.parse_args(argv)

    try:
        result = detect_test_stack(Path(args.path))
    except FileNotFoundError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    if args.format == "json":
        print(json.dumps(result, indent=2))
    else:
        print(format_markdown(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
