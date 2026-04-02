# Backlog

Items to revisit after MVP is complete. Not prioritized - just in order added.

---

## Polish & Improvements

1. **Registration validation order** - When both username exists AND password is too short, show the "username exists" error first (more helpful to user). Consider refactoring validation into a separate function to keep routes clean.
2. **Input Validation** - Add backend and frontend validation to ensure HP fields only accept positive integers.
3. **General UX (Tooltips)** - Add helpful tooltips across the app explaining the purpose of specific fields, buttons, and actions.
4. **General UX (Navigation)** - Ensure all pages have clear redirect links (e.g., "Back to Dashboard", "Cancel") so users never get stuck on a page.
5. **Flash Messages** - Add Flask `flash()` messages for errors (like "You must be a GM to do this" or "Cannot spawn right now") instead of returning raw text strings or aborting with 403 pages.

## Future Features (Post-MVP)

1. **Player Settings** - Allow users to change their email, change their password, or delete their account.
2. **Password Recovery** - Add a "Forgot Password" flow with email reset links.
3. **Session History/Logs** - Allow players and GMs to view past combat logs or previous sessions.
4. **Dark Mode Toggle** - Even though Mork Borg is naturally dark, a high-contrast accessibility toggle might be useful.

## Technical Debt & Refactoring

1. **Model Separation** - Move all SQLAlchemy models out of `app.py` into a dedicated `models.py` file.
2. **Project Structure** - Refactor `app.py` into Blueprints (e.g., auth, game, gm_tools) to make the codebase more maintainable.
3. **Upload Organization** - Separate saved images into distinct folders (e.g., `uploads/characters/`, `uploads/creatures/`, `uploads/backgrounds/`) instead of dumping them all in one place.

