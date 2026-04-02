# Mork Borg Combat Tracker

A web-based combat tracker for the Mork Borg TTRPG, built with Flask + HTMX + WebSockets.

## Setup

```bash
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS/Linux

pip install -r requirements.txt
python run.py
```

Open http://localhost:5000 in your browser.

## Running Tests

```bash
pytest
pytest --cov=app
```

## Tech Stack

- **Backend**: Flask, Flask-SocketIO, SQLAlchemy, SQLite
- **Frontend**: Jinja2 + HTMX + WebSockets
- **Testing**: pytest, Playwright

## Working with AI in Cursor

Default for this repo: **you write the application code**; the assistant **teaches and reviews** (small standalone examples only).

**Opt-in to implementation:** say explicitly e.g. *“write code for me”* or *“implement this in the repo”* if you want the assistant to edit `app.py`, templates, or static app files.

Workspace rule: `.cursor/rules/project-default.mdc` (`alwaysApply: true`).
