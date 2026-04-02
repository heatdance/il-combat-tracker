# Mork Borg Combat Tracker

A web-based combat tracker for the Mork Borg TTRPG, built with Flask, SQLAlchemy, and real-time WebSockets.

## Project Overview
This project provides a streamlined interface for Game Masters and Players to manage combat encounters in Mork Borg. It handles character/creature management, initiative tracking, real-time HP updates, and board geometry for tactical play.

## Current Status
The project is in an active refactoring and hardening phase. The core backend logic is stable, but the UI and E2E test suite are being prioritized for stability and UX improvements.

## Setup
```bash
# Clone the repository
git clone <repo-url>
cd cursor.client

# Setup virtual environment
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS/Linux

# Install dependencies
pip install -r requirements.txt

# Run the app
flask --app app/app.py run --debug
```
Open http://localhost:5000 in your browser.

## Running Tests
```bash
# Run all tests (Backend + E2E)
pytest

# Run only backend tests
pytest tests/verify_*.py

# Run only E2E tests
pytest tests/e2e/
```

## Contributing
- **Main Dev Priority**: UI Refactoring and UX improvements.
- **AI/Contributor Priority**: Stabilizing tests, backend QoL, and bugfixing existing code.
- **Note**: Avoid introducing new features that might conflict with the ongoing UI refactor.
