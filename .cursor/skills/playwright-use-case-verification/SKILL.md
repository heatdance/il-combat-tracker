---
name: playwright-use-case-verification
description: >-
  Use when validating a feature with Playwright (or browser MCP) from a single
  Given/When/Then or acceptance story. Covers one-scenario focus, env base URL,
  stable selectors, and flakiness avoidance. Complements in-repo pipeline-dev
  use-case validation — does not replace AGENTS.md contracts.
---

# Playwright use-case verification

## When to apply

- User or story provides **Given / When / Then** (or equivalent).
- You run **one** focused flow, not the entire suite, unless asked.

## Procedure

1. Read **`AGENTS.md`** for `data-testid` and app URL patterns.
2. Set base URL from env when present (e.g. `PLAYWRIGHT_TEST_BASE_URL`); default only if repo docs allow.
3. Map **each Then** to an observable check (locator, URL, network, or console — pick the **minimal** reliable signal).
4. Prefer **role** / **testid** over CSS chains; avoid arbitrary `waitForTimeout` — use expect retries / events.
5. If the check fails, classify: **product bug** vs **brittle test** vs **wrong spec** before “fixing forward.”
6. Record outcome in the user’s preferred place (session handoff, PR comment, or temp notes).

## Anti-patterns

- Rewriting assertions to pass without behavior proof.
- Coupling one scenario to unrelated global test state without documenting setup.

## Out of scope

- Defining project-specific pytest policies (see repo docs and pipelines).
