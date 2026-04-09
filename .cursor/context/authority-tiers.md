# Documentation authority tiers

This file defines **which docs describe reality vs intent** for humans and agents. Use it when instructions, markdown, and code disagree.

---

## When documents conflict — resolution order

1. **User chat** in the active session (explicit overrides).
2. **Always-applied Cursor rules** (e.g. pipeline forbiddens in `.cursor/rules/`).
3. **[`AGENTS.md`](../../AGENTS.md)** — agent integration contracts (sockets, `data-testid`, commands as listed there).
4. **This page** — tier labels and canonical paths.
5. **[`README.md`](../../README.md)** — setup, branching, contributing (human-first; keep commands in sync with Tier A below).
6. **Tier B** — planning and acknowledged gaps; never overrides a failing test or a Tier A fact.
7. **Tier C** — mockups, design prose, and the **test coverage matrix** (audit checklist). These **do not override** runnable code, automated tests, or Tier A docs; refresh them when behavior changes.

If **`docs/requirements-done.json`** says a feature exists but **`docs/known-issues-to-do.json`** says it misbehaves in a specific case, treat the **known issue** as the accurate description of **current** behavior until fixed.

---

## Tier A — Actual state of the application (binding)

Use Tier A to answer: *What shipped? What was fixed? How do I run and test it?*

| Document / artifact | Role |
|:---|:---|
| [`docs/requirements-done.json`](../../docs/requirements-done.json) | **Shipped scope** (machine-readable checklist; no `docs/requirements/groups/` rows for done history). |
| [`docs/requirements-to-do.json`](../../docs/requirements-to-do.json) | **Open global checklist** (machine-readable); detailed stories in [`docs/requirements/groups/`](../../docs/requirements/groups/README.md) for **new** work only. |
| [`docs/known-issues-done.json`](../../docs/known-issues-done.json) | **Resolved defects** — historical record; avoid re-reporting fixed bugs. |

### Commands (Tier A — must stay aligned with README)

Do **not** duplicate long setup prose here. **Source of truth for clone / venv / `pip install`:** [`README.md`](../../README.md) § Setup (and [`AGENTS.md`](../../AGENTS.md) Setup for agents).

Minimal **repeatable** commands every change should respect:

```bash
# Database (fresh clone or after deleting instance/site.db)
python scripts/init_db.py

# Run app (debug)
flask --app app/app.py run --debug
```

Tests (from README § Tests):

```bash
pytest
pytest tests/verify_*.py      # backend-focused
pytest tests/e2e/             # E2E (if present)
```

**Also Tier A (operational, not narrative):** [`.env`](../../.env) / `SECRET_KEY` for non-debug deployments (see README).

---

## Tier B — Planning and acknowledged work

Use Tier B for *what we intend to do* or *what is wrong today and tracked*. It does **not** replace reading code or running tests.

| Document | Role |
|:---|:---|
| [`docs/backlog.md`](../../docs/backlog.md) | **Prioritized future work** (refactors, features, test strategy). |
| [`docs/known-issues-to-do.json`](../../docs/known-issues-to-do.json) | **Current defects** — broken or incomplete behavior *now*. Not backlog; factual until closed (then add to `known-issues-done.json`). |

**Canonical backlog path:** [`docs/backlog.md`](../../docs/backlog.md). This tier doc lives under **`.cursor/context/`** alongside [`harness-map.md`](harness-map.md).

---

## Tier C — Design reference and scenario matrix (non-binding vs code)

Use Tier C for **layout, tone, UX intent**, and **human-authored test scenarios**. Templates and runtime behavior in `app/` win if something disagrees. After behavior changes, update Tier C docs when you can.

| Location | Contents |
|:---|:---|
| [`docs/design/actual-design/`](../../docs/design/actual-design/) | Static HTML mockups (login, register, battle boards, GM dashboard, etc.). |
| [`docs/design/design-scheme.md`](../../docs/design/design-scheme.md) | Sulphur & Sinew visual identity (palette, type, UI patterns). |
| [`docs/testing/COVERAGE.md`](../../docs/testing/COVERAGE.md) | **Test coverage matrix** — scenario IDs and expected outcomes for audits; **subordinate to** `pytest` + implementation + [`docs/requirements-done.json`](../../docs/requirements-done.json). If the matrix drifts, trust code/tests first, then edit this file. |

---

## Optional additions (suggestions)

- **`app/events/`** and **Socket.IO** contracts are not a markdown tier but are **binding** for real-time behavior; see [`AGENTS.md`](../../AGENTS.md) integration table.
- **Git branch policy** (`develop` vs `STABLE-v1.0`) lives in README / AGENTS; keep it there to avoid three copies.
- After edits that change behavior, update **`requirements-done.json`**, **`known-issues-to-do.json`**, and (when useful) the **Tier C** matrix [`docs/testing/COVERAGE.md`](../../docs/testing/COVERAGE.md) so documentation stays usable.

---

## Related

- Agent operations: [`AGENTS.md`](../../AGENTS.md)
- Entry / orientation flow: [`harness-map.md`](harness-map.md)
