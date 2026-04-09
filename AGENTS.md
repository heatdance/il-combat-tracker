# AGENTS.md

Operational guide for AI coding agents on this repository. Human narrative: [README.md](README.md). Follows the open [AGENTS.md](https://agents.md/) convention.

---

## Project overview

**IL Combat Tracker** — Flask + SQLAlchemy + Flask-SocketIO, SQLite (`instance/site.db`). Tailwind (CDN) + `app/static/css/ui.css`; templates under `app/templates/`, client JS under `app/static/js/`. Mixed human/agent authorship; expect uneven maturity.

- Branches: work from **`develop`**; **`STABLE-v1.0`** is a release snapshot (read-only unless releasing).

**Tiers / what to trust:** [`.cursor/context/authority-tiers.md`](.cursor/context/authority-tiers.md). Backlog, design mockups, and `docs/testing/COVERAGE.md` are not standalone specs—cross-check Tier A and code/tests.

| Kind of work | Where to look |
|--------------|----------------|
| HTTP routes, auth | `app/routes_*.py`, templates, wired JS |
| WebSockets / battle / lobby / GM | `app/events/`, `app/static/js/`, matching templates |
| Persistence | `app/models.py` (schema changes: coordinate with maintainer) |
| Shared UI | `app/static/js/ui_utils.js`, `app/static/css/ui.css` |

**Entry:** `flask --app app/app.py` → app loads from **`app/app.py`**.

---

## Setup commands

Python **3.11+** (often **3.12** locally). From repo root:

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python scripts/init_db.py
flask --app app/app.py run --debug
```

Without `instance/site.db`, run `scripts/init_db.py` first. Production: `SECRET_KEY` via `.env` (see README).

---

## Testing

```bash
pytest
pytest tests/verify_*.py      # backend-focused
pytest tests/e2e/             # if present
```

Preserve `data-testid` unless you migrate tests. Prefer running tests before pushing.

---

## Integration contracts

Match local file style; no drive-by reformat of unrelated lines.

| Area | Rule |
|------|------|
| Templates / E2E | Keep `data-testid` stable unless tests change. |
| Flask | Keep blueprints, routes, and `url_for(...)` consistent. |
| Socket.IO | Same event names/payloads in `app/events/` and all listeners (GM, battle, lobby, spectator). |
| Copy | Flash/jsonify and templates/JS often duplicate strings—update together. |
| DB | No automated migrations; coordinate model changes. |

UI: Sulphur & Sinew tokens in templates; avoid hardcoded colors.

---

## Cursor harness (`.cursor/`)

**Orientation map:** [`.cursor/context/harness-map.md`](.cursor/context/harness-map.md) — read first for “what to open next” (pipelines → `AGENTS` → `authority-tiers`).

Always-applied globals: **`global-harness-expectations.mdc`**, **`global-session-handoff.mdc`** (`.cursor/temp/session_handoff.md` + `.cursor/temp/session_handoff.template.md`), **`global-agents-bootstrap.mdc`**, **`global-router.mdc`**.

**Keywords + execution:** [`.cursor/rules/global/global-router.mdc`](.cursor/rules/global/global-router.mdc) — map, **`Read`** the playbook, run from its first phase. **`.cursor/`** layout: [`.cursor/HOW-TO.md`](.cursor/HOW-TO.md). Start with one keyword + colon (e.g. `DEV:`). If ignored, paste the keyword and `@.cursor/rules/pipelines/<file>.mdc`.

**Doc list for pipelines / tiers:** [`.cursor/context/authority-tiers.md`](.cursor/context/authority-tiers.md).

**Optional user Skills (no `@` required):** If the task matches realtime full-stack work, Playwright/use-case checks, requirements JSON, or evidence-first debugging, agents may read **[`.cursor/context/agent-skills-map.md`](.cursor/context/agent-skills-map.md)** and the matching **`SKILL.md`** under **`.cursor/skills/<name>/`** (or `~/.cursor/skills/` for personal overrides). Skipping is fine.

---

## Documentation map

| Path | Purpose |
|------|---------|
| [`.cursor/context/harness-map.md`](.cursor/context/harness-map.md) | Entry flow → **`global-router`**, AGENTS, authority-tiers |
| [`.cursor/rules/global/global-router.mdc`](.cursor/rules/global/global-router.mdc) | Keyword → playbook + execution |
| [`.cursor/context/authority-tiers.md`](.cursor/context/authority-tiers.md) | Binding vs reference docs, conflict order |
| [`.cursor/context/agent-skills-map.md`](.cursor/context/agent-skills-map.md) | Optional user Skills — trigger map + draft `SKILL.md` appendices |
| [`docs/requirements-done.json`](docs/requirements-done.json) | Shipped scope (machine-readable); `docs/requirements/groups/` is for **new** work only, not done history |
| [`docs/requirements-to-do.json`](docs/requirements-to-do.json) | Open global checklist (machine-readable); detail: [`docs/requirements/groups/`](docs/requirements/groups/README.md) |
| [`.cursor/rules/pipelines/pipeline-intel.mdc`](.cursor/rules/pipelines/pipeline-intel.mdc) | Intel pipeline (**`SPEC:`** / **`THINK:`** / **`AUDIT:`**); requirements folder strategy in SPEC fork |
| [`docs/known-issues-to-do.json`](docs/known-issues-to-do.json) | Current defects |
| [`docs/known-issues-done.json`](docs/known-issues-done.json) | Resolved issues |
| [`docs/backlog.md`](docs/backlog.md) | Future work |
| [`docs/testing/COVERAGE.md`](docs/testing/COVERAGE.md) | Scenario matrix (Tier C) |
| [`.cursor/HOW-TO.md`](.cursor/HOW-TO.md) | `.cursor/` folder layout (human) |

Cross-project **Skills** are optional; repo facts live here and in `authority-tiers`. If instructions conflict, see **§ When documents conflict** in [`.cursor/context/authority-tiers.md`](.cursor/context/authority-tiers.md).

---

## PR and security

- Branch from **`develop`**; small, focused PRs; run **`pytest`** (or targeted tests) before merge.
- No secrets in repo; `instance/` is local; uploads under `app/static/uploads/` are environment-specific.
