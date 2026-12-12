---
name: explore-and-crystallize
description: >-
  Two-step live QA workflow for web/UI and CLI apps: (1) Explore the running
  local/staging app via Playwright MCP + Chrome DevTools MCP (or built-in
  browser subagent) to surface uncaught console errors, silent 4xx/5xx network
  failures, and broken UX flows; (2) Crystallize validated Tier-1 flows into
  permanent, deterministic E2E test scripts for CI.
---

# Explore & Crystallize (`explore-and-crystallize`)

Exploratory browser testing finds real-world surprises that unit tests miss; crystallizing those flows into deterministic code ensures they stay protected forever in CI.

## Step 1: Live Exploration (Localhost / Isolated Staging Only)
- **Preferred Web Stack:**
  - **Playwright MCP (`@playwright/mcp`):** Drive clicks, form inputs, and navigation via structured **Accessibility Tree** snapshots (`ref=...`) — fast, low-token, and locator-aware.
  - **Chrome DevTools MCP (`chrome-devtools-mcp`):** Simultaneously inspect `list_console_messages` and `list_network_requests` to catch uncaught JS exceptions, failed assets, or silent `500` errors masked inside `200 OK` responses.
  - **Fallback (Zero-MCP):** Use Antigravity's built-in `browser` subagent (for visual/interactive web apps) or direct local CLI execution (for headless/CLI tools).
- **What to Probe:**
  - Complete the Golden Path end-to-end and reload the page (verify real DB persistence).
  - Test empty state, invalid form inputs, double-clicking submit buttons, and browser Back/Refresh mid-flow.
  - Log all findings in `docs/04-test/<slug>/notes/01-exploratory-log.md`.

## Step 2: Crystallize Into Permanent CI Tests
- Convert every validated Tier-1 flow (`E2E-01..`, max 10 tests) into committed automated test files (e.g., `tests/e2e/*.spec.ts` for Playwright or `tests/e2e/test_*.py` for CLI/API).
- **Resilient Locator Rules (Playwright):**
  - Use `getByRole`, `getByLabel`, `getByPlaceholder`, or `getByTestId`. Ban brittle XPath or deeply nested CSS class chains.
  - Inject auth state via API fixture / `storageState` instead of repeating UI login in every test.
  - Strictly ban static sleeps (`waitForTimeout`) — use web-first auto-waiting assertions (`await expect(locator).toBeVisible()`).
- Run the crystallized suite fresh and confirm exit code `0` in `< 2 minutes`.
