# Mork Borg Combat Tracker

A web-based combat tracker for the **Mork Borg** TTRPG: Flask + SQLAlchemy + Socket.IO, with a **Sulphur & Sinew**–inspired UI (Tailwind, brutalist chrome, dark “grain” shell).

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
| `docs/UI-COPY-INVENTORY.md` | **All meaningful user-visible copy** grouped by screen (plus maintainer file index). |

## Tech stack

- Python 3, Flask, Flask-Login, Flask-SocketIO, SQLAlchemy, SQLite (`instance/site.db`)
- Tailwind (CDN) on HTML templates; shared styles in `app/static/css/ui.css`
- Client utilities: `app/static/js/ui_utils.js` (toasts, confirm modal, disconnect overlay)

## Setup

```bash
git clone <repo-url>
cd cursor.client

python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS/Linux

pip install -r requirements.txt

flask --app app/app.py run --debug
```

Open [http://localhost:5000](http://localhost:5000). Set `SECRET_KEY` in `.env` for production.

## Tests

```bash
pytest
pytest tests/verify_*.py      # backend-focused
pytest tests/e2e/             # E2E (if present)
```

## Contributing

- Prefer small, focused changes; preserve `data-testid`, route names, and Socket.IO event names unless you are intentionally versioning an API.
- For copy or tone changes, start from **`docs/UI-COPY-INVENTORY.md`** so server flashes and templates stay aligned.
- See `docs/context/BACKLOG.md` for larger initiatives (Playwright E2E, initiative-on-player-side, etc.).
