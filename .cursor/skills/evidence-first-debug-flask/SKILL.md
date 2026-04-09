---
name: evidence-first-debug-flask
description: >-
  Use when debugging unclear Flask + SQLite + Socket.IO issues. Forces
  hypotheses, log and repro evidence, and small experiments before large refactors.
  Does not replace reading AGENTS.md or running user-approved tests.
---

# Evidence-first debug (Flask / realtime)

## Procedure

1. **Restate** the symptom in one sentence (observed vs expected).
2. **List 3–5 hypotheses** ranked by likelihood; note what would **falsify** each.
3. **Gather evidence:** relevant log file (e.g. `instance/app.log` if repo uses it), traceback, network tab, server console — **minimal** reads first.
4. **Repro ladder:** smallest CLI or HTTP step → then browser → then multi-client if realtime.
5. **Change one variable at a time** (config, branch, DB file); avoid simultaneous edits across layers unless necessary.
6. **Stop condition:** If two fixes fail, write a short **KNOWN_ISSUES**-style summary (symptom, attempts, next experiment) instead of looping.

## Integration with repo harness

- Respect **`.cursor/context/authority-tiers.md`** — Tier C matrices do not override runnable code.
- If the user uses **`AUDIT:`** or **`DEV:`**, do not fight the pipeline’s validation gates; feed this skill’s output into those phases as structured notes.

## Out of scope

- Production deployment or secret handling (see **`README.md`** / **`AGENTS.md`**).
