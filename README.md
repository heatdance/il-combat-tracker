# IL Combat Tracker

Web-based combat tracker for a custom TTRPG: **Flask**, **SQLAlchemy**, **Flask-SocketIO**, SQLite, and a Sulphur & Sinew–styled UI (Tailwind + shared CSS/JS).

---

## Contents

- [Overview](#overview)
- [Quick start](#quick-start)
- [Tests](#tests)
- [Documentation](#documentation)
- [Tech stack](#tech-stack)
- [Contributing](#contributing)
- [Author](#author)

---

## Overview

The app supports **GM**, **player**, and **spectator** flows: auth and approval, character and creature management, a staging board, live battle with HP/dice/curtain, and real-time sync over Socket.IO.

| Branch | Role |
|--------|------|
| **`develop`** | Day-to-day work |
| **`STABLE-v1.0`** | Release snapshot (treat as read-only unless releasing) |

**Authorship:** Backend and game logic are mostly human-written; templates and client JS were heavily AI-assisted during the UI refactor. See [`docs/backlog.md`](docs/backlog.md) for larger follow-ups.

---

## Quick start

**Python 3.11+** (`python --version`).

```bash
git clone <repo-url>
cd cursor.client

python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # macOS / Linux

pip install -r requirements.txt
python scripts/init_db.py      # creates SQLite DB + seed users (see script for passwords)
flask --app app/app.py run --debug
```

Open [http://localhost:5000](http://localhost:5000).

- **Database path:** `instance/site.db` (folder is not in git). If you delete it, run `python scripts/init_db.py` again.
- **Production:** set `SECRET_KEY` in `.env` (and harden per your host).

---

## Tests

[`pytest.ini`](pytest.ini) registers both `test_*.py` and `verify_*.py`, so Flask integration tests under `tests/` are collected with the usual `pytest` invocation.

```bash
# Default: all tests under tests/ (includes verify_*.py; also discovers Playwright tests under tests/e2e/)
pytest

# Backend / integration only (skip browser E2E)
pytest tests --ignore=tests/e2e

# E2E only — requires app running and Playwright browsers installed
# set PLAYWRIGHT_TEST_BASE_URL=http://localhost:5000   # if not default
pytest tests/e2e
```

Preserve stable **`data-testid`** attributes unless you update tests in the same change.

---

## Documentation

**Machine-readable sources (Tier A — prefer these over stale prose):**

| File | What it is |
|------|------------|
| [`docs/requirements-done.json`](docs/requirements-done.json) | Shipped scope (stories, infrastructure, UI refactor checkpoints). |
| [`docs/requirements-to-do.json`](docs/requirements-to-do.json) | Open *requirement* rows (empty if nothing queued). |
| [`docs/known-issues-to-do.json`](docs/known-issues-to-do.json) | Active bugs / defects. |
| [`docs/known-issues-done.json`](docs/known-issues-done.json) | Resolved defects (history). |

**Groups folder:** [`docs/requirements/groups/`](docs/requirements/groups/) is for **new** initiatives linked from `requirements-to-do.json` — not for re-hashing completed releases (done history stays in `requirements-done.json`).

**Schema:** [`docs/requirements/requirements.schema.json`](docs/requirements/requirements.schema.json)

**When docs disagree:** see [`.cursor/context/authority-tiers.md`](.cursor/context/authority-tiers.md) (tiers A/B/C).

**AI / automation:** [`AGENTS.md`](AGENTS.md) — setup, tests, Socket.IO and `data-testid` contracts. Optional Cursor orientation: [`.cursor/context/harness-map.md`](.cursor/context/harness-map.md).

**Other reference:** [`docs/backlog.md`](docs/backlog.md) (future work), [`docs/testing/COVERAGE.md`](docs/testing/COVERAGE.md) (scenario matrix — Tier C, subordinate to code/tests).

---

## Tech stack

- **Python 3.11+** (often 3.12 locally)
- Flask, Flask-Login, Flask-SocketIO, Flask-Limiter, SQLAlchemy, SQLite
- Pillow for portraits
- Tailwind (CDN), [`app/static/css/ui.css`](app/static/css/ui.css), [`app/static/js/ui_utils.js`](app/static/js/ui_utils.js)

---

## Contributing

Work from **`develop`**; small, focused PRs; run **`pytest`** (or tests near your change) before merge.

**Before you change behavior**

1. Skim [`docs/requirements-done.json`](docs/requirements-done.json) for what already shipped.
2. Check [`docs/known-issues-to-do.json`](docs/known-issues-to-do.json) so you don’t duplicate a known bug.

**Integration contracts (do not break casually)**

- **`data-testid`** in templates — E2E and tooling depend on them.
- **`url_for` / blueprint names** — must stay consistent across templates and Python.
- **Socket.IO** — event names and payloads must match [`app/events/`](app/events/) and all listeners (GM, battle, lobby, spectator).
- **`app/models.py`** — no automated migrations; coordinate schema changes.
- **User-visible copy** — often duplicated in `flash()` / `jsonify()` and templates/JS; update together.

**Branches:** branch off `develop`, merge back via PR to `develop`. Name branches with a short prefix, e.g. `fix/lobby-flash`, `docs/readme`.

Questions or scope check: **[@heatdance](https://t.me/heatdance)** on Telegram.

---

## Author

- **Telegram:** [@heatdance](https://t.me/heatdance)
