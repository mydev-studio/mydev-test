---
name: a11y-wcag-audit
description: >-
  Automated WCAG 2.1/2.2 AA accessibility audit for UI applications using
  @axe-core/playwright (or live DOM/ARIA inspection), keyboard-only navigation,
  color contrast verification, and 375px mobile responsive checks. Skipped
  cleanly with N/A for headless/CLI projects.
---

# WCAG AA Accessibility Audit (`a11y-wcag-audit`)

Keeps accessibility on autopilot so solo web/mobile apps ship usable and compliant without manual audit drudgery.

## Headless Exemption
If the project has no UI (`CLI | API | Library`), mark Accessibility Audit as **`N/A (Headless/CLI)`** in `QA_REPORT.md` and skip.

## Automated & Interactive Checks (Golden Path Screens)
1. **Automated Scan (`@axe-core/playwright` / Lighthouse A11y):**
   - Run `axe-core` (or Chrome DevTools MCP Lighthouse accessibility audit) across every core screen in `TEST_PLAN.md`.
   - Target: **0 `critical` and 0 `serious`** WCAG 2.1/2.2 AA violations.
2. **Keyboard-Only Golden Path:**
   - Walk through the primary user flow using ONLY `Tab`, `Shift+Tab`, `Enter`, `Space`, and `Escape`.
   - Verify visible focus rings (`focus-visible`), logical tab order, no keyboard traps, and modals returning focus on close.
3. **Semantics & Contrast:**
   - Every input has an accessible `<label>` or `aria-label`; icon-only buttons have accessible names; images have meaningful `alt`.
   - Text contrast `>= 4.5:1` (normal) and `>= 3:1` (large/UI controls).
4. **Mobile Viewport (`375×812`):**
   - Verify zero horizontal overflow, readable text (`>= 14px` body), touch targets `>= 44px`, and no clipped sticky CTAs.
