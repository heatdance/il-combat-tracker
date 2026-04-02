# Combat Tracker -- Requirements (Done)

## 1. Documentation & Comment Refactoring (Sulphur & Sinew)
- [x] **Red Flags**: Corrected startup reset, initiative round increment, and player limit comments.
- [x] **Dribble Removal**: Removed redundant structural headers and narration comments.
- [x] **Traceability (O1/O7)**: Documented log rotation policy and `SECURITY:` prefix convention.
- [x] **Why Additions**: Explained race condition guards for disconnects and 16:9 board percentage coordinate system.

## 2. Roles & Access
- [x] **GM**: Default (seed) account.
- [x] **Player**: Registration and GM approval flow.
- [x] **Spectator**: Automatic fallback when slots are full.

## 2. User Stories

### A. Registration & Authentication
- [x] **A1 -- Player registration**: Username/password validation, approved=false.
- [x] **A2 -- GM approves player**: Dashboard list, WebSocket redirect on approval.
- [x] **A3 -- Login**: Role-based redirection, GM activates session.
- [x] **A4 -- Session lifecycle**: GM logout destroys session.

### B. Character Management
- [x] **B1 -- Create character**: 3 slots, Cropper.js integration, frame toggle.
- [x] **B2 -- Select character**: Lobby entry, mid-battle join at base HP.
- [x] **B3 -- Update character**: Edit name/HP/portrait (restricted during battle).

### C. Session & Lobby
- [x] **C1 -- GM session activation**: Session creates on GM login.
- [x] **C2 -- Player lobby**: Flavor text, portrait display, cancel button.

### D. Creature Management (GM)
- [x] **D1 -- Create creature template**: Persistent storage, cropping, frame setting.
- [x] **D2 -- Delete creature template**: Pre-battle restriction.
- [x] **D3 -- Create background template**: Image upload.
- [x] **D4 -- Delete background template**: Panel removal.
- [x] **D5 -- Update creature template**: Real-time sync to future instances.

### E. Battle Setup (GM)
- [x] **E1 -- Place and arrange creatures**: Drag/drop, resize, z-index management. Enforced 13-creature limit.
- [x] **E2 -- Toggle enemy HP visibility**: Players see "??" when hidden.
- [x] **E3 -- Start battle**: Transition flash, state change to 'battle'.
- [x] **E4 -- Set battle background**: 16:9 fill, z-index 0.
- [x] **E5 -- Drop/Raise Curtain**: Hidden mid-battle edits.

### F. Initiative (PIVOTED to GM-Led)
- [x] **F1 -- GM-Led Initiative**: When the GM clicks "Start Battle", the server immediately rolls 1d6. (Replaced player-led initiative for better flow).
- [x] **F1.1 -- Initiative Logic**: 1-3 Enemies, 4-6 Party.
- [x] **F1.2 -- Atomic Transition**: Roll, side, and state change in one transaction.
- [x] **F1.3 -- Broadcast**: `battle_started` event triggers player redirection.

### G. Combat Turns
- [x] **G1 -- Party turn**: Roll dice, edit own/enemy HP, mark finished.
- [x] **G2 -- Enemy turn**: GM controls, players edit own HP only.
- [x] **G3 -- Round counter**: Visible in header.

### H. Dice Rolling
- [x] **H1 -- Player dice roll**: NdE format, shared throw tracker.
- [x] **H2 -- GM dice roll (private)**: Placeholder for players, full data for GM.
- [x] **H3 -- Throw tracker**: Scrolling log, newest at top.

### I. HP Tracking
- [x] **I1 -- Edit HP**: Real-time broadcast. Creatures now track HP per instance on the board, allowing multiple instances of the same template with different HP values.
- [x] **I2 -- Undo HP change**: 1 level of undo per entity.
- [x] **I3 -- HP status overlays**: KO (0 HP) and DEAD (<0 HP) grayscale/skull overlays.
- [x] **I4 -- Mid-battle join**: Start at base HP.
- [x] **I5 -- Reconnect Persistence**: Verified that character HP persists correctly across disconnections and reconnections via server-side logging and database integrity.
- [x] **I6 -- Dead character loop**: Choice to spectate or return to character select when HP < 0. Includes real-time sync for KO/DEAD overlays and "Join Spectators" button.

### J. Battle End & Reset
- [x] **J1 -- Finish fight**: Session reset, board cleared, return to lobby.
- [x] **J2 -- Reset HP**: Restore all HP to starting values without clearing the board.
- [x] **Clear throw tracker**: Throw tracker cleared on Finish Fight or Reset HP.

### K. Spectator Mode
- [x] **K1 -- Auto-spectate**: Dedicated read-only view for players when slots are full. (Testing limit: 4 players).
- [x] **K2 -- GM Management**: GM can "Kick" active players and "Promote" spectators (Promotion disabled if slots full).
- [x] **K3 -- Player self-join**: Spectators see "Join" button when a slot opens; server-side race condition guard.

### L. The Combat Loop
- [x] **L1 -- Master Combat Loop**: State-enforced button enabling, atomic transitions.
- [x] **L8 -- TRUE ROUNDS**: Round increments correctly handled based on initiative winner during turn swaps.
- [x] **L9 -- JOINER GRACE**: Mid-turn joiners registered as unfinished before "All Finished" check.

### M. UI & Quality of Life (Refactor-3)
- [x] **M1 -- Creature Instance Deletion**: GMs can remove individual instances from the board using the "Remove" button on tokens.
- [x] **M2 -- Placement/Removal Restrictions**: Add/Remove creature actions are only available when the curtain is dropped or outside of battle.
- [x] **M3 -- Multiple Instance Rendering**: Correctly display and update multiple instances of the same creature template using unique instance IDs and real-time placement events.

## 3. Infrastructure & Debugging (Sprint: Observability)
- [x] **O1 -- Distributed Logging**: Centralized logger in `app/app.py`.
- [x] **O2 -- State Snapshotter**: Debug API at `/gm/debug/snapshot`.
- [x] **O3 -- Scenario Simulation**: Standalone script `scripts/simulate_churn.py`.
- [x] **O4 -- Pool Logging**: Deep trace of candidate lists.
- [x] **O5 -- Client-Side Debugging**: Global `onAny` listener in templates.
- [x] **O6 -- Project Cleanup**: Redundant `app/instance/` removed.
- [x] **O7 -- Comprehensive Logging Audit**: Standardized logging across all layers.
- [x] **O8 -- Logging Audit for Spectator & Management**: Verified all spectator transitions and character/creature lifecycle events are fully traced.

## 4. Maintenance & Consistency
- [x] **Traceability IDs**: Standardized informal comment IDs (e.g., `Story K-R11`, `Requirement 3.1`) with official requirement IDs (A-M, O).
- [x] **Stale References**: Updated `requirements-done.md` O1 path from `app/__init__.py` to `app/app.py`.
- [x] **SECURITY Prefix**: Applied the `SECURITY:` prefix to remaining unauthorized access warnings in `routes_player.py` and `events/battle.py`.

## 5. Test Hardening & UI Prep
- [x] **Test Suite Hardening**: Refactored `pytest` files (`verify_auth.py`, `verify_board_geometry.py`, `verify_persistence_assets.py`) to remove implementation dependencies and improve bug detection.
- [x] **Stable Selector Injection**: Injected `data-testid` attributes into production templates to ensure E2E tests survive UI refactoring.
