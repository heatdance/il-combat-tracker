# Combat Tracker — Requirements (Done)

*All requirements complete as of April 6, 2026.*

---

## 1. Roles & Access

- [x] **GM**: Default (seed) account with full session and battle management.
- [x] **Player**: Registration and GM approval flow; 4-slot limit.
- [x] **Spectator**: Automatic fallback when all player slots are full.

---

## 2. User Stories

### A. Registration & Authentication

- [x] **A1 — Player registration**: Username/password validation, `approved=false` by default.
- [x] **A2 — GM approves player**: Dashboard list, WebSocket redirect on approval.
- [x] **A3 — Login**: Role-based redirection; GM activates session on login.
- [x] **A4 — Session lifecycle**: GM logout destroys session and resets board.

### B. Character Management

- [x] **B1 — Create character**: 3 slots, Cropper.js portrait upload, frame toggle.
- [x] **B2 — Select character**: Lobby entry; mid-battle join at base HP.
- [x] **B3 — Update character**: Edit name/HP/portrait (restricted during active battle).

### C. Session & Lobby

- [x] **C1 — GM session activation**: Session record created on GM login.
- [x] **C2 — Player lobby**: Flavor text, 1:1 portrait display, cancel/reselect button.

### D. Creature Management (GM)

- [x] **D1 — Create creature template**: Persistent storage, cropping, frame setting.
- [x] **D2 — Delete creature template**: Restricted before battle starts.
- [x] **D3 — Create background template**: Image upload with preview.
- [x] **D4 — Delete background template**: Removed from panel immediately.
- [x] **D5 — Update creature template**: `current_hp` propagated to new instances; fallback to `max_hp` if `None`.

### E. Battle Setup (GM)

- [x] **E1 — Place and arrange creatures**: Drag/drop, resize, z-index management; 13-creature limit enforced.
- [x] **E2 — Toggle enemy HP visibility**: Players see `??` when HP is hidden.
- [x] **E3 — Start battle**: State transition to `battle`, board locked.
- [x] **E4 — Set battle background**: 16:9 fill, z-index 0; disabled while curtain is raised.
- [x] **E5 — Drop/Raise Curtain**: Controls player view; mid-battle board edits gated behind curtain-drop state.

### F. Initiative

- [x] **F1 — GM-Led Initiative**: Server rolls 1d6 on "Start Battle" click (1–3 = Enemies, 4–6 = Party).
- [x] **F1.1 — Atomic transition**: Roll, side assignment, and state change in one DB transaction.
- [x] **F1.2 — Broadcast**: `battle_started` event redirects players to battle view.

### G. Combat Turns

- [x] **G1 — Party turn**: Roll dice, edit own/enemy HP, mark finished.
- [x] **G2 — Enemy turn**: GM controls; players may only edit own HP.
- [x] **G3 — Round counter**: Updated immediately in GM view via fetch response; broadcast via `turn_changed` to all clients.

### H. Dice Rolling

- [x] **H1 — Player dice roll**: NdE format; result shared in throw tracker. No private roll for players.
- [x] **H2 — GM dice roll (private)**: `is_private` flag; players see placeholder, GM sees full result.
- [x] **H3 — Throw tracker**: Scrolling log, newest entry at top.

### I. HP Tracking

- [x] **I1 — Edit HP**: Real-time broadcast. Per-instance HP on board (multiple instances of the same template).
- [x] **I2 — Undo HP change**: 1-level undo per entity.
- [x] **I3 — HP status overlays**: KO (0 HP) and DEAD (<0 HP) overlays with grayscale.
- [x] **I4 — Mid-battle join**: Character starts at base HP.
- [x] **I5 — Reconnect persistence**: Character HP persists across disconnections; verified via server logging.
- [x] **I6 — Dead character loop**: Choice to spectate or return to character select. Real-time KO/DEAD overlay sync.

### J. Battle End & Reset

- [x] **J1 — Finish fight**: Session reset, board cleared, all clients returned to lobby.
- [x] **J2 — Reset HP**: Restore all HP to starting values without clearing the board.
- [x] **J3 — Clear throw tracker**: Tracker cleared on Finish Fight or Reset HP.

### K. Spectator Mode

- [x] **K1 — Auto-spectate**: Read-only view for players when all slots are full.
- [x] **K2 — GM management**: GM can kick active players and promote spectators (promotion disabled if slots full).
- [x] **K3 — Player self-join**: "Join Battle" button shown when a slot opens; "battle is full" message hidden when button is visible. Server-side race condition guard.
- [x] **K4 — Promoted spectator notice**: Toast reads "The GM has added you to the battle! Please select a character."

### L. Combat Loop

- [x] **L1 — State-enforced transitions**: Button enabling/disabling driven by session state.
- [x] **L2 — True rounds**: Round increments on correct side based on initiative winner.
- [x] **L3 — Joiner grace**: Mid-turn joiners registered as unfinished before "All Finished" check.

### M. UI Quality of Life

- [x] **M1 — Creature instance deletion**: GMs remove individual board tokens with "Remove" button.
- [x] **M2 — Placement/removal restrictions**: Add/Remove actions available only when curtain is down or outside battle.
- [x] **M3 — Multiple instance rendering**: Unique instance IDs; real-time placement events.

---

## 3. Infrastructure & Observability

- [x] **O1 — Distributed logging**: Centralized logger in `app/app.py`.
- [x] **O2 — State snapshotter**: Debug API at `/gm/debug/snapshot`.
- [x] **O3 — Scenario simulation**: `scripts/simulate_churn.py`.
- [x] **O4 — Pool logging**: Deep trace of candidate lists.
- [x] **O5 — Client-side debugging**: Global `onAny` listener in templates.
- [x] **O6 — Project cleanup**: Redundant `app/instance/` removed.
- [x] **O7 — Logging audit**: Standardized `SECURITY:` prefix; full spectator/lifecycle tracing.

---

## 4. Code Quality & Test Hardening

- [x] Corrected startup reset, initiative round increment, and player limit comments.
- [x] Removed redundant structural headers and narration comments.
- [x] Refactored `pytest` files to remove implementation dependencies.
- [x] Injected `data-testid` attributes into all production templates for E2E stability.
- [x] Traceability IDs standardized; `SECURITY:` prefix applied across routes.

---

## 5. UI Refactor — Sulphur & Sinew Design System

**Design Reference:** `docs/design/v1/*.html`, `docs/design/Sulphur_Sinew_Design.md`
**Constraint:** All `data-testid` attributes, WebSocket event names, and Flask routes preserved.

### SG-1 — Foundation: CSS & JS ✅

**Files:** `app/static/css/ui.css`, `app/static/js/ui_utils.js`

- [x] Sulphur & Sinew color tokens applied to toast and modal components; `border-radius: 0px` throughout.
- [x] Shared CSS classes added: `.framed-player-token`, `.no-frame-player-token`, `.status-overlay`, `.status-knocked`, `.status-dead`, `.grayscale`, `.board-token`, `.brutalist-shadow-*`, `.subtle-scroll`.
- [x] `showDisconnectOverlay()` added to `ui_utils.js`; duplicate inline definitions removed from templates.
- [x] HP input in GM view: yellow text on dark background, spinner suppressed, fixed 48px width.

### SG-2 — Login Page ✅

**File:** `app/templates/login.html`

- [x] Tailwind CDN + full color config, Google Fonts, grain overlay.
- [x] `data-testid="login-form"`, method, and input names preserved.
- [x] Flash messages, `player_approved` socket listener preserved.

### SG-3 — Register Page ✅

**File:** `app/templates/register.html`

- [x] Same Tailwind shell as `login.html`; `ui.css` and `ui_utils.js` linked.
- [x] `data-testid="register-form"`, `minlength`, `player_approved` listener preserved.

### SG-4 — Awaiting Approval Page ✅

**File:** `app/templates/awaiting_approval.html`

- [x] Centered card layout with hourglass icon; `data-testid="awaiting-approval-page"` preserved.

### SG-5 — Character Select Page ✅

**File:** `app/templates/characters.html`

- [x] `min-w-[1024px] h-screen flex flex-col overflow-hidden`; 3-slot brutalist card grid.
- [x] 1:1 portrait containers; HP as `current / max` read-only; CREATE card in correct slot.
- [x] Dead characters shown grayscale with DEAD overlay; SELECT/EDIT/DELETE buttons retained.
- [x] Flash messages capped to 1 (most recent only) to prevent scroll.
- [x] Bug fixes: logout contrast, portrait overflow, adaptive layout, HP editability, CREATE card position, DEAD text contrast.
- [x] **KI-09 resolved:** Portrait no longer shifts after character edit — portraits use absolute fill (`inset: 0`) with `object-position: center`; cards use `min-w-0`; `main` uses `scrollbar-gutter: stable` to avoid width jump when scrollbar appears. Same pattern applied to `lobby.html`.

### SG-6 — Battle Lobby Page ✅

**File:** `app/templates/lobby.html`

- [x] Matching header/footer; centered portrait and name; `portrait-container` square styling (same absolute-fill portrait rules as character select — KI-09).
- [x] Flash messages capped to 1 (most recent only) to prevent scroll.
- [x] RESELECT CHARACTER link styled; all socket listeners preserved.

### SG-7 — GM Dashboard ✅

**Files:** `app/templates/dashboard.html`, `app/static/js/gm_board.js`

- [x] Fixed header; 12-column grid (`col-span-2 / col-span-7 / col-span-3`).
- [x] Left panel: 3-tab structure (PENDING / PLAYERS / SPECS) with 4-item fixed-height scrollable area; GM Dice Roller + throw log below.
- [x] Center: battle board fills available space at 16:9; START BATTLE replaced by DROP/RAISE CURTAIN once active.
- [x] Right panel: CREATURES / BACKGROUNDS tabbed; tab state persisted via `sessionStorage`.
- [x] `isCurtainDropped()` case-insensitive; HP/Name token colors updated to design tokens.
- [x] `create_character.html` and `edit_character.html`: full Sulphur & Sinew shell applied.
- [x] `edit_creature.html`: full Sulphur & Sinew shell (header, grain, form card, portrait preview, cropper with free aspect for creatures); `data-testid="edit-creature-form"`; flash single-message; footer to dashboard.
- [x] Round counter updated immediately from `end_turn` fetch response; socket `turn_changed` confirms for all clients.

### SG-8 — Battle & Spectator View Restructure ✅

**Files:** `app/templates/battle.html`, `app/templates/spectator.html`, `app/routes_gm.py`

- [x] `h-screen flex flex-col` body; fixed header; `flex-1 flex-row` main split into left board zone + `w-96` right panel.
- [x] Battle board: `aspect-ratio: 16/9; width:100%; height:100%` — fills left column responsively.
- [x] All hardcoded colors replaced with Sulphur & Sinew tokens; `border-radius: 0px` throughout.
- [x] Player view: action bar with MARK TURN and JOIN SPECTATORS buttons; dice roller without PR toggle.
- [x] Spectator view: read-only throw tracker; single JOIN BATTLE button (active only when slot available); "battle is full" message cleared when button appears.
- [x] `promoted_to_player` toast: "The GM has added you to the battle! Please select a character."
- [x] `disconnect` handler uses `showDisconnectOverlay()`.
- [x] Creature instances now initialized with template `current_hp` (fallback to `max_hp` if `None`).

### SG-9 — Remaining Foundation Screens ✅

**Files:** `app/templates/error.html`, `app/templates/edit_creature.html`

- [x] Error page: Tailwind shell, grain overlay, error banner (`bg-error-container border-l-4 border-error`), countdown for 429, "Return to Safety" button. All Jinja2 variables preserved.
- [x] Edit creature template: same shell as edit character; `aspectRatio: NaN` cropper preserved for creature tokens.

---

## 6. Known issues

- None open. **KI-09** (portrait drift after edit) was fixed by stabilizing portrait layout and scroll gutter; see SG-5 / SG-6 bullets above.

---