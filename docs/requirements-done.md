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

---

## 6. UI Refactor: Story Groups 1–7 (Sulphur & Sinew Design System)

**Design Reference:** `docs/design/v1/*.html`, `docs/design/Sulphur_Sinew_Design.md`
**Pipeline Used:** `REFACTOR-DEV:` → `pipeline-refactor-dev.mdc`
**Constraint:** All `data-testid` attributes, WebSocket event names, and Flask routes preserved throughout.

---

### Story Group 1: Foundation — CSS & JS (SG-1) ✅

**Files Modified:** `app/static/css/ui.css`, `app/static/js/ui_utils.js`

#### SG-1.1 — Toast & Modal Design Tokens
- [x] Replaced generic toast background/colors with Sulphur & Sinew tokens (`#131313`, `#e5e2e1`, `#93000a`, `#f5d41e`)
- [x] Set `border-radius: 0px` on `.toast` and `.modal-content`
- [x] Applied `border-left: 5px solid` accent bars per toast severity (error = `#93000a`, success = `#f5d41e`)
- [x] Standardized `border: 2px solid #989178` on `.modal-content`

#### SG-1.2 — Shared Component Classes
- [x] Added `.framed-player-token` (yellow border, `box-shadow: 2px 2px 0px #000`, `border-radius: 0`, `padding: 2px`)
- [x] Added `.no-frame-player-token` (no border, transparent background)
- [x] Added `.status-overlay`, `.status-knocked`, `.status-dead` (KO/DEAD overlays)
- [x] Added `.grayscale` (HP < 0 visual)
- [x] Added `.board-token` base class
- [x] Added `.brutalist-shadow-yellow` and `.brutalist-shadow-black` utility classes
- [x] Centralized scrollbar styling (`subtle-scroll`)
- [x] Added `showDisconnectOverlay()` to `ui_utils.js` (replaces inline disconnect logic in all templates)

#### SG-1.3 — Remove Inline Duplicates
- [x] Removed duplicate `showToast()` and `showConfirm()` function definitions from `dashboard.html`
- [x] Added `<script src="{{ url_for('static', filename='js/ui_utils.js') }}">` to all affected templates

---

### Story Group 2: Login Page (SG-2) ✅

**File Modified:** `app/templates/login.html`

#### SG-2.1 — Login Page Tailwind Refactor
- [x] Applied Tailwind CDN + full color config (Sulphur & Sinew tokens), Google Fonts
- [x] Grain overlay, `data-session-state="{{ session_state }}"` on `<body>`
- [x] Preserved `data-testid="login-form"`, `method="POST" action="/login"`, input names (`username`, `password`)
- [x] Preserved Jinja2 flash message rendering and `socket.on('player_approved')` listener
- [x] Styled LOGIN button: `bg-primary-container text-on-primary font-headline text-2xl font-black uppercase py-4`

---

### Story Group 3: Register Page (SG-3) ✅

**File Modified:** `app/templates/register.html`

#### SG-3.1 — Register Page Tailwind Refactor
- [x] Same Tailwind shell as `login.html` (CDN, fonts, color config with `outline-variant: "#4c4732"`)
- [x] Added `<div id="toast-container">`, `ui.css` and `ui_utils.js` links
- [x] Preserved `data-session-state`, `data-testid="register-form"`, `method="POST" action="/register"`
- [x] Preserved `minlength` on password input and `socket.on('player_approved')` with `showToast()`
- [x] Styled REGISTER button: `bg-outline text-surface-container-lowest font-headline text-2xl font-black uppercase py-4`

---

### Story Group 4: Awaiting Approval Page (SG-4) ✅

**File Modified:** `app/templates/awaiting_approval.html`

#### SG-4.1 — Awaiting Approval Tailwind Refactor
- [x] Applied same Tailwind shell; centered layout in a styled card with `hourglass_empty` icon
- [x] Preserved `data-testid="awaiting-approval-page"`, `data-session-state`, logout form, Socket.IO listeners
- [x] Card styling: `bg-surface border-4 border-outline-variant p-12`
- [x] RETURN TO LOGIN button: `border-2 border-outline-variant text-outline font-label font-bold uppercase`

---

### Story Group 5: Character Select Page (SG-5) ✅

**File Modified:** `app/templates/characters.html`

#### SG-5.1 — Character Select Tailwind Refactor
- [x] Fixed yellow header + footer; 3-slot brutalist card grid (`grid grid-cols-3 gap-6`)
- [x] Flex-column body layout (`min-w-[1024px] h-screen flex flex-col overflow-hidden`) — no fixed positioning
- [x] Portrait container: `aspect-ratio: 1/1`, `overflow: hidden`, `object-fit: cover` (square 1:1 portraits)
- [x] HP displayed as `<current_hp> / <max_hp>` read-only span
- [x] "CREATE CHARACTER" card appears in the next available slot after existing characters
- [x] Dead characters shown grayscale with skull icon; DEAD text `bg-error/80 text-on-error text-4xl`
- [x] Dead characters show SELECT, EDIT, DELETE buttons with `opacity-60`
- [x] `socket.on('disconnect')` → `showDisconnectOverlay()`

**Bug Fixes Applied (post-SG-5.1):**
- [x] KI-01: Logout button low contrast → updated colors
- [x] KI-02: Portrait out-of-bounds → `portrait-container` CSS (1:1 aspect ratio)
- [x] KI-03: Adaptive layout on small viewports → flex-column layout with `min-w-[1024px]`
- [x] KI-04: HP editable → changed to read-only span
- [x] KI-05: HP display incomplete → `current_hp / max_hp` format
- [x] KI-06: CREATE CARD wrong position → conditional Jinja2 slot logic
- [x] KI-07: DEAD text low contrast → `bg-error/80 text-on-error text-4xl`
- [x] KI-08: Dead chars missing action buttons → SELECT/EDIT/DELETE added with `opacity-60`
- [x] KI-09: Portrait shifts on edit → **DEFERRED** (in `known-issues-to-do.md`)

---

### Story Group 6: Battle Lobby Page (SG-6) ✅

**File Modified:** `app/templates/lobby.html`

#### SG-6.1 — Lobby Page Tailwind Refactor
- [x] Flex-column body layout matching characters.html (`min-w-[1024px] h-screen flex flex-col overflow-hidden`)
- [x] Matching header/footer structure; centered character portrait and name display
- [x] `portrait-container` CSS for 1:1 square portrait with yellow border/shadow
- [x] RESELECT CHARACTER link: `border-2 border-secondary text-secondary` styling
- [x] Socket.IO: `join_user_room`, `battle_started`, `session_destroyed`, `kicked_from_battle`, `disconnect` → `showDisconnectOverlay()`

---

### Story Group 7: GM Dashboard (SG-7) ✅

**Files Modified:** `app/templates/dashboard.html`, `app/static/js/gm_board.js`

#### SG-7a — Tailwind Shell & Header
- [x] Tailwind CDN + full color config, Google Fonts, grain overlay
- [x] `<body>` classes: `font-body h-screen flex flex-col overflow-x-auto min-w-[1280px]`
- [x] Fixed dark header: `bg-surface-container-lowest border-b-4 border-primary-container h-16`

#### SG-7b — 3-Column Grid Layout (col-span-2 / col-span-7 / col-span-3)
- [x] `<main>` is `grid grid-cols-12 gap-0 overflow-hidden` filling remaining height
- [x] Left aside (`col-span-2`): tab structure (PENDING | PLAYERS | SPECS) with fixed-height 4-item container + transparent scroll; GM Dice Roller below with expanding throw tracker log
- [x] Center section (`col-span-7`): Battle Board filling remaining space (16:9 `aspect-ratio`, `max-w/h: 100%`) + action buttons; START BATTLE replaced by DROP/RAISE CURTAIN once battle starts
- [x] Right aside (`col-span-3`): Tabbed panel (CREATURES / BACKGROUNDS), tab state persisted via `sessionStorage`

#### SG-7c — Battle Board
- [x] `data-testid="gm-battle-board"`, `data-testid="board-background"` preserved
- [x] Board dimensions: `aspect-ratio: 16/9; width: 100%; height: 100%; max-width: 100%; max-height: 100%` (responsive, fills center column)
- [x] Fallback board shown when no background is set

#### SG-7d — Left Panel
- [x] 3-tab structure (PENDING | PLAYERS | SPECS) with `switchLeftTab()` JS
- [x] Fixed height tab content area (196px) with overflow scroll for 4+ items
- [x] `connected-players-list`, `connected-spectators-list` preserved
- [x] GM Dice Roller moved to left panel; throw tracker fills remaining height

#### SG-7e — Action Flow
- [x] START BATTLE: shown when waiting, hidden once battle starts
- [x] DROP/RAISE CURTAIN: shown when battle active (replaces START BATTLE)
- [x] `battle_started` socket handler swaps buttons; `session_reset` swaps back
- [x] SET background buttons (`set-background-btn`) disabled during battle when curtain is raised

#### SG-7f — Supporting Files
- [x] Create Character (`create_character.html`): full Sulphur & Sinew shell, `data-testid="create-character-form"`, flex-column layout
- [x] Edit Character (`edit_character.html`): full Sulphur & Sinew shell, `data-testid="edit-character-form"`, current portrait display, flex-column layout
- [x] `gm_board.js`: `isCurtainDropped()` case-insensitive; toggle HP/Name colors updated to design tokens

---

## Story Group 8: Pre-Implementation Investigation (SG-8-PRE) ✅

**Status:** All 5 investigation stories complete (SG-8-PRE-1 through SG-8-PRE-5)
**Date Completed:** April 6, 2026

### Overview
SG-8-PRE is a **parallel investigation phase** (no code implementation) that gathers baselines and clarifies ambiguities before implementation (SG-8a through SG-8f). All five stories have been audited and validated through a comprehensive 6-phase audit pipeline.

#### [SG-8-PRE-1] Measure and Document Current Board Dimensions ✅
- ✅ Baseline measurements for all three views (GM dashboard, player battle, spectator)
- ✅ Aspect ratio verified 16:9 across all views
- ✅ CSS measurement protocol documented: 1024px minimum viewport, DevTools Inspector, 100% zoom
- ⚠️ **Key Finding:** GM dashboard uses `aspect-ratio: 16/9; width/height: 100%; max-w/h: 100%` (responsive, fills center column); player/spectator use hardcoded 640×360 (fixed)

#### [SG-8-PRE-2] Audit JavaScript DOM Selectors and Dimension Calculations ✅
- ✅ Two `getBoundingClientRect()` sites identified in `gm_board.js` (background L66, token L267)
- 🔴 **Performance Risk (HIGH):** Token drag calls on every `mousemove` — potential jank on low-end devices
- ✅ DOM hierarchy assumptions documented (#gm-battle-board, .board-token, .bg-resize-handle, .resize-handle)
- ✅ Hardcoded minimums identified: background 10%, tokens 3%

#### [SG-8-PRE-3] Verify Token Position Storage Format ✅
- ✅ **Percentage-native design confirmed:** Database → Socket.IO → JavaScript → CSS `%` rendering
- ✅ Full lifecycle traceable: `PlacedCreature` model → `update_token` route → Socket.IO emit → template rendering
- ✅ No backend pixel-to-percentage conversion needed; scaling is linear per CSS semantics
- ⚠️ **Edge cases documented:** Aspect-ratio non-uniformity, float precision (< 0.01% drift), input validation gaps

#### [SG-8-PRE-4] Define Right Panel Content and Width for battle.html ✅
- ✅ User-specified 70/30 layout valid and well-documented
- 🔴 **CRITICAL CONFLICT resolved:** Width model is responsive 30% (not fixed `w-96`)
- ⚠️ **PR Toggle:** Confirmed in-scope for SG-8b
- ✅ Roll Panel and Roll Log components exist in code

#### [SG-8-PRE-5] Define Spectator View Layout Alignment ✅
- ✅ Layout geometry: Mirror player layout (70/30 split)
- ✅ **Spectators see Roll Panel:** Yes, identical to player view
- ✅ **Initiative/Round/Turn display:** Shared (spectators see same as players)
- ✅ Spectator action: single "Join Battle" button (active only when slot available)
- ✅ Board and token visibility confirmed (same as players, honors GM visibility flags)

### Critical Blockers for SG-8 Implementation (Resolved)
- **Width Model:** Responsive 30% confirmed ✅
- **PR Toggle Scope:** In-scope for SG-8b ✅
- **Right Panel Visibility:** Spectators see Roll Panel ✅
- **Initiative Visibility:** Shared with players ✅
