---
name: requirements-json-group-stories
description: >-
  Use when editing docs/requirements-to-do.json, requirements-done.json, or
  docs/requirements/groups/ story files. Covers schema alignment, detailPath,
  bidirectional links, and agent-digestible useCase/acceptance fields for SPEC
  and DEV (implementation) pipelines.
---

# Requirements JSON + group stories

## Before edits

1. Open **`docs/requirements/requirements.schema.json`** if present.
2. Read **`docs/requirements/groups/README.md`** or `_template` for folder conventions.

## Procedure

1. **Global row:** Each open item should have stable `id`, title, status, and **`detailPath`** when a group folder exists.
2. **Group folder:** `README.md` (or stories) must reference the global **`id`**; global row must point back via **`detailPath`**.
3. **Machine-readable stories:** Prefer **`useCase`** (G/W/T), **`acceptance`**, **`agent_context`**, **`links`** (routes, events, templates) so **`DEV:`** and **`SPEC:`** need less reinvention.
4. After edits, sanity-check JSON (commas, required fields) and that paths exist on disk.
5. Do not duplicate long narrative in global JSON — use group `README.md` / `stories.json` for detail; canonical shipped scope is `docs/requirements-done.json`.

## Done when

- Bidirectional link invariant holds: global JSON ↔ group detail.
- New work is implementable from **`agent_context` + useCase** without guessing file paths.

## Out of scope

- Changing Tier A/B/C policy (see **`.cursor/context/authority-tiers.md`**).
