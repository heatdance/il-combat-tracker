---
name: flask-realtime-fullstack-contract
description: >-
  Use when changing Flask-SocketIO (or similar) realtime behavior together with
  routes, Jinja templates, and static JS. Enforces grep-based contract checks,
  copy sync across Python/templates/JS, and stable data-testid for E2E. Load
  repo AGENTS.md for actual event names and routes — this skill is procedure only.
---

# Flask realtime + full-stack contract

## Before edits

1. Read the repo root **`AGENTS.md`** — integration contracts table (Socket.IO, Flask, `data-testid`, copy).
2. Identify **every** layer touched: `app/events/` (or equivalent), `app/routes_*.py`, `app/templates/`, `app/static/js/`.
3. Grep for **existing** event strings and route names; do not invent parallel names.

## Procedure

1. **Socket contract:** For each `emit` / `on`, list server file + **all** client listeners (GM, player, battle, lobby, spectator as applicable). Same string literal on both sides unless a shared constant exists.
2. **HTTP layer:** New or changed routes → matching `url_for` / links in templates; no orphaned blueprints.
3. **Copy triplet:** User-visible strings often live in Python (`flash`, `jsonify`), templates, **and** JS — update **all** occurrences you find via search.
4. **data-testid:** If templates used by Playwright change, grep `tests/` for selectors; preserve or update tests in the **same** task when the user expects E2E to stay green.
5. **Blast radius:** Grep for duplicate event names, shared utilities, and template `extends`/`include` chains.

## Done when

- Grep shows no dangling old event/route strings for this change.
- `AGENTS.md` contracts are satisfied or explicitly called out as follow-ups.

## Out of scope

- Replacing **`AGENTS.md`** tables with skill-local event lists (forbidden — goes stale).
