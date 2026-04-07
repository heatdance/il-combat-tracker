# IL Combat Tracker

A web-based combat tracker for the a custom TTRPG: Flask + SQLAlchemy + Socket.IO, with an AI-generated UI (Stitch by Google).

## Author

- **Telegram:** [@heatdance](https://t.me/heatdance) — questions about the project, coordination, or reviews.

## Authorship & codebase split

- **Backend (routes, models, game logic, WebSockets):** Written primarily **by the project author** (~80% human-authored). It is a learning codebase: patterns evolve as features land; see `docs/context/BACKLOG.md` for planned refactors (comments, logging depth, safeguards).
- **Frontend (templates, client JS, CSS):** Largely produced or heavily assisted by **AI agents** during the UI refactor; behavior is aligned to the same routes and events as the backend.
- **Tests:** Present under `tests/`; coverage and E2E strategy are called out in the backlog.

## Current state

- **Release candidate:** Branch **`STABLE-v1.0`** marks a stable snapshot; day-to-day work continues on **`develop`**.
- **UI:** Player, GM, spectator, auth, and error screens use the shared design system; GM dashboard includes staging board, creature/background management, dice roller, and combat tracker controls.
- **Docs:** `requirements-done.md` records completed scope; `requirements-to-do.md` is intentionally minimal (everything listed there is done). **Open bugs / follow-ups** live in `known-issues-to-do.md`.

## Documentation map

| File | Purpose |
|------|--------|
| `docs/requirements-done.md` | What was built (user stories, story groups, fixes). |
| `docs/requirements-to-do.md` | Placeholder pointer; backlog is empty for “must ship” items. |
| `docs/known-issues-to-do.md` | Active bugs / tech debt (e.g. GM reconnect, portrait drift KI-09). |
| `docs/context/BACKLOG.md` | Prioritized future work (FE/BE/test refactors, initiative redesign, etc.). |

## Tech stack

- **Python:** **3.11+** (local development is tested on **3.12**; use the same major.minor in your venv as in production when possible).
- Flask, Flask-Login, Flask-SocketIO, Flask-Limiter, SQLAlchemy, SQLite (`instance/site.db`); portrait uploads use **Pillow** (`PIL`).
- Tailwind (CDN) on HTML templates; shared styles in `app/static/css/ui.css`
- Client utilities: `app/static/js/ui_utils.js` (toasts, confirm modal, disconnect overlay)

## Setup

Use a **Python 3.11+** interpreter (`python --version`). Then:

```bash
git clone <repo-url>
cd cursor.client

python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS/Linux

pip install -r requirements.txt
```

### Database (required on first clone)

The app uses SQLite at **`instance/site.db`** (the `instance/` folder is **not** in git, so you start with no database). If you run the server before creating tables, you will see errors such as:

`(sqlite3.OperationalError) no such table: game_session`

From the **project root**, after installing dependencies, initialize the database once:

```bash
python scripts/init_db.py
```

This creates all tables and seeds default users (including a GM user **gm** and players **user1** through **user5**; passwords are set in the script — see `scripts/init_db.py`). Then start the app:

```bash
flask --app app/app.py run --debug
```

Open [http://localhost:5000](http://localhost:5000). Set `SECRET_KEY` in `.env` for production.

**Note:** Deleting `instance/site.db` means you must run `python scripts/init_db.py` again (or otherwise recreate tables).

## Tests

```bash
pytest
pytest tests/verify_*.py      # backend-focused
pytest tests/e2e/             # E2E (if present)
```

## Contributing — guide for friends & volunteers

### Before you code

1. Skim **`docs/requirements-done.md`** so you know what the app already promises.
2. Check **`docs/known-issues-to-do.md`** — don’t duplicate a known bug; consider fixing one if it matches your goal.
3. For **user-visible text** (buttons, errors, flashes), keep wording consistent with existing templates and with `flash()` / `jsonify()` messages in routes and events.
4. Larger direction items live in **`docs/context/BACKLOG.md`** (coordinate with the author if you pick something big).

### Branching (recommended)

| Step | What to do |
|------|------------|
| **Base branch** | Branch off **`develop`**, not `main` or `STABLE-v1.0`, unless the author asks otherwise. `STABLE-v1.0` is a release-candidate snapshot; treat it as read-only. |
| **Update first** | `git fetch origin` and `git checkout develop` → `git pull` (or merge `origin/develop`) so you start from current head. |
| **Name branches** | Use a short prefix + topic, e.g. `fix/lobby-flash`, `docs/readme-contributing`, `chore/gitignore-uploads`. Avoid vague names like `patch` or `work`. |
| **One concern per branch** | A branch should do one thing (one bugfix, one doc set, one small feature). Easier to review and to revert if needed. |
| **Merge target** | Open pull/merge requests **into `develop`** unless you’re doing a release process with the maintainer. |

### What to watch out for (don’t break these by accident)

- **`data-testid` attributes** in templates — tests and automation rely on them; rename or remove only with intent and test updates.
- **Flask URL names and blueprints** — changing `url_for(...)` targets or route paths breaks links and redirects across templates.
- **Socket.IO event names and payloads** — the GM dashboard, battle, and lobby JS must stay in sync with `app/events/`. If you rename an event, update every emitter and listener.
- **Database models** — migrations aren’t automated here; if you change `app/models.py`, discuss schema impact with the author before merging.
- **Copy in two places** — many messages come from Python `flash()` / `jsonify()` *and* from HTML/JS. Update both when changing wording (see UI copy inventory).

### Quality bar before you push

- Run **`pytest`** (or at least the tests closest to your change).
- Run the app locally, click the path you touched (player *and* GM if shared code).
- Keep diffs **readable**: match existing style in the file you edit; avoid drive-by reformatting of unrelated lines.

### Communication

- Ping **[@heatdance](https://t.me/heatdance)** on Telegram if you’re unsure about scope, want a quick review plan, or need **`develop`** updated after your merge.

### Short default rules

- Prefer **small, focused** changes; preserve `data-testid`, route names, and Socket.IO contracts unless you are intentionally versioning an API.
- For copy or tone, match existing screens and shared server messages (routes, `app/events/`).
- See **`docs/context/BACKLOG.md`** for larger initiatives (Playwright E2E, initiative-on-player-side, etc.).
