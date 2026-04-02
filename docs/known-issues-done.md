# Known Issues (Done)

## 1. Combat Loop & Resilience
- [x] **Finish Battle Redirection**: Fixed by explicit manual SocketIO event registration.
- [x] **Initiative Roller Deadlock**: Reassignment logic hardened (now obsolete via pivot).
- [x] **Round Progression**: Verified correct round increment logic with initiative winner.
- [x] **Turn Auto-Swap**: Verified turn swaps correctly on player disconnect.
- [x] **GM Logout TypeError**: Removed invalid `broadcast=True` argument.

## 2. UI & Quality of Life
- [x] **Show/Hide HP toggle**: Now broadcasts UI update to players in real-time.
- [x] **Background scaling**: Background now fills 16:9 area correctly.
- [x] **Character Frames**: Fixed regression where frames disappeared after sync.
- [x] **GM Roll Placeholders**: Restored "GM is rolling..." for players.
- [x] **Image Cleanup**: Implemented strict file deletion on portrait update.
- [x] **Input Validation**: Added server-side validation for non-integer HP.
- [x] **Character Deletion**: Players currently cannot delete their own characters. (Resolved: Feature implemented/verified).
- [x] **Creature Instance Deletion**: Fixed (GMs can now remove individual instances from the board using the "Remove" button on tokens).
- [x] **Placement/Removal Restrictions**: Fixed (Add/Remove creature actions are now only available when the curtain is dropped or outside of battle).
- [x] **Multiple Instance Rendering**: Fixed (Correctly display and update multiple instances of the same creature template using unique instance IDs and real-time placement events).
- [x] **Individual Instance HP**: Fixed (Each creature instance on the board now tracks its own HP, separate from the template class).
- [x] **Character Re-cropping**: Editing a character allows updating crop coordinates and re-processes the image. (Requirement B3).
- [x] **Spectator Curtain Sync**: Spectators now receive real-time updates when the curtain is toggled. (Requirement K1/E5).
- [x] **Dice Roll Validation**: Added robust server-side validation for NdE format and bounds. (Requirement H1/H2).
- [x] **Session Heartbeat**: Lifecycle task frequency increased to 30s to match GM heartbeat. (Requirement A4/O7).
- [x] **Direct Spectator Access**: Added "Join as Spectator" button to character select screen; joining as spectator now explicitly clears any previous character selection unless the user was forced to spectate. (Requirement K-R2).
- [x] **Server Shutdown Resilience**: Clients now detect server disconnection (e.g., server kill) and display a graceful "Server Stopped" overlay with a return-to-login option, preventing impossible redirects while the server is down.
- [x] **Connection List Integrity**: Fixed logic to ensure players are correctly removed from the active connection list when navigating back to the character selection screen, preventing "ghost" players in the GM dashboard. This also ensures a clean state on server restart by explicitly checking the user's current view before adding them to the active player list.

## 3. Session & Lobby
- [x] **4-player limit**: Enforced limit with redirection to spectator view (Testing limit: 2).
- [x] **Character limit**: Enforced 3-character limit per player.
- [x] **Logout Redirect**: Standardized Flask-Login behavior.
- [x] **Player Approval**: WebSocket events added for real-time dashboard updates.

## 4. Spectator System (Regressions)
- [x] **K-R1: Overflow Connection**: Fixed (Players above limit are correctly handled as spectators).
- [x] **K-R2: Promotion Logic**: Fixed (Promoted spectators now redirect directly to battle/lobby using their existing selection).
- [x] **K-R3: Viewport Clipping**: Fixed (Spectator battle view centered and bounds stabilized).
- [x] **K-R4: Character Selection Loop**: Fixed (Spectators joining via "Join" button use their existing character selection).
- [x] **K-R5: Spectator List Nulling**: Fixed (Ensured spectator list is included in all player update events).
- [x] **K-R6: Contradictory Flash Messages**: Fixed (Implemented session.pop('_flashes') before new redirects to ensure only the latest relevant message is shown).
- [x] **K-R7: Spectator Curtain**: Fixed (Curtain state now correctly synchronizes for spectators).

## 6. Access & UI (v1.0 Final)
- [x] **Character Creation Restriction**: `routes_player.py` now allows players to create up to 3 characters. GMs remain unrestricted. (Requirement: Player Self-Service)
- [x] **Character Card Framing**: `characters.html` now applies `framed-player-token` and `no-frame-player-token` classes based on the `has_frame` flag. Fixed path conflict by pointing `RELEASE-v1.0` to the root `app/static` folder. (Requirement: Asset Traceability)

## 7. Testability & UI Hardening (E2E Baseline)
- [x] **Duplicate Event Listeners**: Removed redundant listeners for battle transitions to ensure a single, predictable code path.
- [x] **Blocking UI Modals**: Replaced or handled `alert()` and `confirm()` to prevent automation blocking.
- [x] **Timing Fragility**: Transitioned from full-page reloads to targeted DOM updates or deterministic async flows.
- [x] **Stable Selectors**: Added `data-testid` to critical interactive elements (Finish Fight, Add Creature, HP displays) for robust E2E testing.
- [x] **Consolidate JS Logic**: Duplicate click handlers removed.
- [x] **Expose State in DOM**: Added `data-session-state` to `<body>` for deterministic phase verification.
- [x] **Implement Non-Blocking Feedback**: Toasts and custom modals implemented.
- [x] **Standardize `data-testid`**: Critical elements now have stable selectors.
- [x] **Deterministic Async Flow**: Socket.io and fetch responses used for state sync.
- [x] **E2E Hacks Removal**: Replaced manual DB/Socket bypasses with UI-driven flows in battle lifecycle and navigation tests.
- [x] **Visibility Sync**: Hardened WebSocket visibility updates to avoid race conditions without relying on page reloads.
- [x] **Z-Index Verification**: Enabled and verified stacking order assertions.
- [x] **Background CRUD Hardening**: Updated tests to use UI-driven background creation, catching pathing/form regressions.
