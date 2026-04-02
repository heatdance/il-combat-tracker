# Design Overview (v2 Final)

This folder contains the finalized frontend designs for the TTRPG Combat Tracker. The designs strictly adhere to the MVP scope outlined in `docs/requirements.md`.

## Final Designs (`v2/`)
The `v2/` directory contains the clean, production-ready HTML files. All AI hallucinations, fake navigation, and out-of-scope RPG stats have been removed.

* **`v2/login.html`**: The user login screen.
* **`v2/register.html`**: The user registration screen (creates a new compact).
* **`v2/pending_approval.html`**: The waiting screen shown to players after registration before the GM approves them.
* **`v2/character_select.html`**: The player lobby and character selection screen. Features 3 slots (Active, Dead, Empty), Spectate fallback, Cancel button, and waits for GM deployment.
* **`v2/gm_dashboard.html`**: The pre-battle setup screen for the GM. Features player approvals, spectator list, a 16:9 staging area, and a template library with create/delete functionality.
* **`v2/battle_board_gm.html`**: The GM's view of the active battle. Includes GM-specific controls (Drop Curtain, Reset HP, hidden HP toggles, private dice rolls with targeting).
* **`v2/battle_board_player.html`**: The Player's view of the active battle. Includes player-specific controls (public dice rolls with custom inputs, mark turn finished).
* **`v2/component_context_menu.html`**: A standalone design for the GM's right-click context menu (Z-Index and Remove).
* **`v2/state_initiative_roll.html`**: A standalone design for the blurred modal state when a player is selected to roll initiative.

---

## For the Analyst Agent (@agent-analyst)
When updating the development plan and user stories based on these designs:
1. Cross-reference the UI elements in these `v2/` files with the User Stories in `docs/requirements.md`.
2. Note that the Battle Board is split into two distinct views (GM vs. Player) to handle role-based permissions and controls securely.
3. Ensure the development plan accounts for the new standalone components (Context Menu, Initiative Roll Modal).
4. Note that the designs rely heavily on absolute positioning within a strict 16:9 container for the battle board, which will impact how the frontend coordinates are saved to the backend.