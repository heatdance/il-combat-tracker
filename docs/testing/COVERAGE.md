# Test Coverage Matrix — Mork Borg Combat Tracker (RELEASE-v1.0)

> **Reference only (Tier C).** This matrix is an audit checklist. If it disagrees with **running code**, **`pytest`**, or **[`docs/requirements-done.json`](../requirements-done.json)**, treat those as authoritative and update this document afterward. See [`.cursor/context/authority-tiers.md`](../../.cursor/context/authority-tiers.md).

This document outlines the comprehensive testing matrix for the Mork Borg Combat Tracker. It covers CRUD operations, role-based behaviors, WebSocket synchronization, and infrastructure edge cases, including specific scenarios derived from user feedback and transcript-mined regressions.

## Document Control

- **Pipeline:** Tester Coverage Pipeline (Global Coverage Review — audit-agent)
- **Last Updated:** 2026-04-01
- **Status:** Finalized (Audited & Hardened)
- **Sources:** [`docs/requirements-done.json`](../requirements-done.json), [`docs/requirements-to-do.json`](../requirements-to-do.json), `app/` implementation scan, User Feedback (GM & Player Pre-battle, Basic Battle Workflow, Session Management). Design mockups live under [`docs/design/actual-design/`](../design/actual-design/) (reference only; not a spec).

## Scope Notes (Critical)

- **O1 / O7 (Restart Behavior):** Observability and log policy — **not** “Flask session survives process restart.” After a server restart, the browser HTTP session is destroyed; users **must log in again**.
- **Persistence:** Persistence assertions apply to **database-backed** state (e.g., character HP, templates, session row) **after** a new login, not to reuse of the same browser session.
- **Live Connection Lists:** In-memory lists (connected players/spectators) are reset on restart; they will be empty until clients reconnect.

## How to Read This Matrix

| Column | Description |
|:---|:---|
| **ID** | Unique test case identifier. Prefixes: `GM-PRE-*`, `PB-PRE-*`, `BW-*`, `SM-*`, `INJ-*` (infrastructure), `RDF-*` (core). |
| **Scenario** | Brief description of the test intent. **[CRITICAL]** denotes mandatory acceptance points. |
| **Given** | Preconditions for the test. |
| **When** | The action being performed. |
| **Then** | The **measurable** expected outcome (failure localizes route, socket, DOM, or DB). |

---

## 1. Authentication & Navigation

| ID | Feature | Scenario | Given | When | Then (failure indicators) |
|:---|:---|:---|:---|:---|:---|
| RDF-AUTH-P-01 | Auth nav | Positive: login↔register links | On `/login` (200; login form present) | Click link to Register | **302/200** to `/register`; register form visible; URL path is `/register` |
| INJ-AUTH-01 | Auth nav | Positive: return to login from register | On `/register` | Click Back to Login | **302/200** to `/login`; login form visible |
| INJ-AUTH-03 | Auth nav | Positive: disconnect → Return to Login (battle) | `battle.html`; disconnect overlay visible (`Server Stopped` / `Return to Login` button) | Click Return to Login | `window.location` or final URL **`/login`** (200); login page rendered |
| RDF-A4-P-01 | A4 | Positive: logout clears session | Logged-in user (GM or player per test plan) | POST/GET `/logout` per app | **302** to `url_for('auth.login')` → **`/login`**; after response, **`session` cookie** absent or empty; authenticated request to protected route **redirects to login** |
| PB-PRE-005 | Account | **[CRITICAL]** [PBF-03] Create account (canonical register) | Valid unique username/password on `/register` | Submit registration | **200** or redirect to login per app; DB: user **`approved=False`**; redirect chain ends at **`/login`** OR register success path documented; **`flash`** if present matches app (e.g. success message) |

*De-duplication: `RDF-A1-P-01` merged into `PB-PRE-005`.*

---

## 2. Restart & Persistence (MANUAL ONLY)

| ID | Feature | Scenario | Given | When | Then (failure indicators) |
|:---|:---|:---|:---|:---|:---|
| INJ-RS-01 | Restart | **[MANUAL]** Positive: GM must re-auth after restart | Server process restarted; browser holds old session cookie | GET `/dashboard` (no valid session) | **302** to **`/login`**; response body is login template, **not** `dashboard.html` |
| INJ-RS-02 | Restart | **[MANUAL]** Positive: player re-auth after restart | Server restarted | GET `/battle` or `/lobby` without auth | **302** to **`/login`**; no battle/lobby content without login |
| INJ-RS-06 | Restart | **[MANUAL]** Positive: GM live connection UI post-restart | GM logged in after restart; clients reconnect | Open GM dashboard; observe `#connected-players-list` | Lists contain **only** currently connected SIDs; **no** stale entries from pre-restart |
| GM-PRE-008 | Persist | **[MANUAL]** Re-login — library | 1 BG + 1 template in DB | GM logout → login | After login, library lists show **one** BG and **one** template |
| GM-PRE-013 | Persist | **[MANUAL]** Full board persistence | Board configured | GM logout → login | After re-login: BG, tokens, positions, stats **reload from DB** |

---

## 3. Character, Creature Templates & Framing

| ID | Feature | Scenario | Given | When | Then (failure indicators) |
|:---|:---|:---|:---|:---|:---|
| RDF-B1-P-01 | B1 | Positive: create with frame toggle | GM or player per rules | Create character/template with `has_frame` on vs off | DB/API: **`has_frame`** matches choice; portrait pipeline unchanged |
| INJ-FR-01 | Framing | Positive: character framed vs no-frame (GM) | Two characters differing only by frame | View on board or character UI | DOM: framed token uses frame styling class; no-frame omits it (assert specific `class` on token wrapper) |
| INJ-FR-02 | Framing | Positive: creature framed vs no-frame | Two creature templates | Place tokens | **`framed-token`** vs plain classes per template (assert class on token element) |
| GM-PRE-002 | Library | **[CRITICAL]** Background CRUD — add 2, delete 1 | GM logged in; session **waiting** | Add 2 backgrounds, delete 1 | DB/UI: **exactly 1** background remains; list API or dashboard shows one row |
| GM-PRE-005 | Library | **[CRITICAL]** Creature CRUD — add 2, delete 1 | GM logged in; session **waiting** | Add 2 creature templates, delete 1 | DB/UI: **exactly 1** template remains |

*De-duplication: `RDF-D1-D5-P-01` merged into `GM-PRE-002` / `GM-PRE-005`.*

---

## 4. Board, Tokens, Geometry & Visibility

| ID | Feature | Scenario | Given | When | Then (failure indicators) |
|:---|:---|:---|:---|:---|:---|
| BW-E4-01 | E4 | **[CRITICAL]** Background geometry 16:9 | Board visible | GM sets background | Board container **aspect-ratio 16:9** (or computed width/height ratio); background layer **z-index** below token layer (inspect computed `z-index` / stacking context) |
| GM-PRE-009 | Board | **[CRITICAL]** Add assets | Background + creature template exist | Place BG + creature | Tokens/BG appear in DOM; **`token_added`** / **`background_updated`** (or initial load) reflects entities |
| GM-PRE-010 | Board | **[CRITICAL]** Transformations | Assets on board | Drag + resize token/BG | **`token_updated`** / POST success; UI position/size match persisted values after refresh |
| GM-PRE-012 | Sync | **[CRITICAL]** Template sync on-the-fly | Template on board | GM edits template; add new instance | New instance shows updated art/stats; **`template_updated`** received in `battle_room` |
| GM-PRE-013 | Persist | **[CRITICAL]** Full board persistence | Board configured | GM logout → login | After re-login: BG, tokens, positions, stats **reload from DB** (same IDs/positions within tolerance) |
| GM-PRE-014 | Board | **[CRITICAL]** Z-index — bring forward | Overlapping tokens | GM **Bring forward** | Stacking order changes; **`token_updated`** includes z-index; visual order matches |
| RDF-E2-P-01 | E2 | Positive: HP hidden / name hidden (?? / ???) | Token with `hp_visible=false`, `name_visible=false` | View as player or spectator | DOM: literal **`???`** for name; HP spans show **`??`** (see `battle.html` / `spectator.html` lines ~145–148) |
| INJ-TOK-02 | Token mgmt | Positive: HP + name hidden | `name_visible=false`; `hp_visible=false` | View label | Same as RDF-E2-P-01: **`???`**, **`??`** in `.creature-hp-current` / `.creature-hp-max` |
| INJ-CUR-02 | Curtain | Positive: Curtain Off disables overlay | GM; curtain was raised | Drop curtain **off** (GM control) | `curtain_dropped` false in game state; no curtain overlay blocking content; **`curtain_toggled`** emitted if applicable |

*De-duplication: `RDF-E1-P-01` merged into board rows.*

---

## 5. Battle Lifecycle, Dice, HP & Advanced HP

### 5.1 Start / Finish & Token Cap

| ID | Feature | Scenario | Given | When | Then (failure indicators) |
|:---|:---|:---|:---|:---|:---|
| BW-05 | Start | **[CRITICAL]** GM starts battle | Setup complete (session **waiting**, board ready) | GM **Start Battle** | `GameSession.state == 'battle'`; **`battle_started`** emitted to `battle_room` |
| BW-27 | Finish | **[CRITICAL]** GM confirms finish | Battle active | GM **Finish Fight** | DB: session cleared/reset per app; **`session_reset`** with reason; **`session_destroyed`** to room; board empty server-side |
| BW-28 | Finish | **[CRITICAL]** Clients notified | Battle ending | Finish completes | Clients receive **`session_reset`** and **`session_destroyed`** (listener fired); optional **`clear_throw_tracker`** |
| BW-29 | Finish | **[CRITICAL]** Redirect to select | Post-finish | Client handles end | Browser ends on **`/characters`** or route defined in client handler for `session_destroyed` (assert final URL) |
| BW-30 | Finish | **[CRITICAL]** State cleared | Finish succeeded | Inspect session + UI | Round/side/board/lists cleared; new **waiting** session or empty board per spec |
| SM-RESET-01 | Session | **[CRITICAL]** Clean reset (trace) | Battle active; players connected | GM **Finish fight** | Same as BW-27–30: **`session_reset`** + **`session_destroyed`**; SM-ID kept for §8 traceability |

*De-duplication: `INJ-BL-01` → `BW-05`; `INJ-BL-02` → `BW-27` + `SM-RESET-01`.*

### 5.2 Real-time HP, Dice, Curtain

| ID | Feature | Scenario | Given | When | Then (failure indicators) |
|:---|:---|:---|:---|:---|:---|
| BW-16 | HP | **[CRITICAL]** Player edits own HP | Player connected as character | Change own HP | Server accepts; **`hp_updated`** broadcast with correct `entity_id` |
| BW-17 | HP | **[CRITICAL]** Player cannot edit others | Player A active | POST/emit change for B’s token | **`error`** emit or no `hp_updated` for unauthorized id; B’s HP unchanged |
| BW-18 | HP | **[CRITICAL]** GM edits all creatures | Curtain raised | GM adjusts creature HP | **`hp_updated`**; all clients see new HP |
| BW-19 | HP | **[CRITICAL]** Curtain dropped: GM edit | Curtain down | GM edits HP | GM **`hp_updated`**; non-GM see curtain overlay (UI), not full stats |
| BW-34 | HP | **[CRITICAL]** GM Reset HP | Battle active | GM **Reset HP** | All tokens to max HP; multiple **`hp_updated`** or batch behavior per implementation |
| BW-10 | Dice | **[CRITICAL]** Player: valid NdE | Player in battle | Submit `1d6`, `2d20` | **`dice_rolled`** to room; UI shows roll row |
| BW-11 | Dice | **[CRITICAL]** GM: NdE | GM in battle | Submit rolls | **`dice_rolled`** per privacy rules |
| BW-12 | Dice | **[CRITICAL]** `d6` shorthand | Client input `d6` | Submit | Either normalized server-side **or** client shows validation error; **peers must not** receive spurious `dice_rolled` if invalid |
| BW-13 | Dice | **[CRITICAL]** Invalid NdE rejected | User in roll UI | Invalid string | **`error`** event with message OR no `dice_rolled` to others; UI shows invalid state |
| BW-14 | Dice | **[CRITICAL]** Real-time sync | 2+ clients in `battle_room` | One rolls | Others receive **`dice_rolled`** with same roll id/timestamp |
| BW-15 | Dice | **[CRITICAL]** GM private rolls | GM enables private | GM rolls private | GM sees full **`dice_rolled`**; others see redacted (`???` in UI per template) |
| BW-24 | Curtain | **[CRITICAL]** Drop curtain | Battle running | GM drops curtain | **`curtain_toggled`** `curtain_dropped: true`; non-GM see overlay |
| BW-25 | Curtain | **[CRITICAL]** GM mid-battle controls | Curtain down | GM moves/resizes/adds/deletes | **`token_updated`** / **`token_added`** / **`token_removed`** as appropriate; 403 if non-GM |
| BW-26 | Curtain | **[CRITICAL]** Raise curtain | Curtain was down | GM raises | **`curtain_toggled`** `curtain_dropped: false`; overlay removed |

*De-duplication: `INJ-RTS-01` → `BW-16`–`BW-18`.*

### 5.3 Advanced HP & Battle Edit

| ID | Feature | Scenario | Given | When | Then (failure indicators) |
|:---|:---|:---|:---|:---|:---|
| BW-HP-01 | I2 | **[CRITICAL]** HP undo | HP changed once | Undo once | Prior HP restored; **`hp_updated`** reflects rollback |
| BW-HP-02 | I3 | **[CRITICAL]** KO/DEAD overlays | Token at 0 or below | HP updated | DOM: grayscale/skull classes; **`hp_updated`** to room |
| BW-HP-03 | I6 | **[CRITICAL]** Dead character loop | Character **DEAD** | Player chooses path | Redirect to spectate or `/characters`; state sync via socket/page |
| BW-B3-01 | B3 | **[CRITICAL]** Edit character during battle | `GameSession.state == 'battle'` | GET `/character/<id>/edit` | **302** to **`/characters`**; **`flash("You cannot edit your character during a battle.", "error")`** |

---

## 6. GM Pre-battle (GM-PRE-*)

| ID | Feature | Scenario | Given | When | Then (failure indicators) |
|:---|:---|:---|:---|:---|:---|
| GM-PRE-001 | Auth | **[CRITICAL]** GM login | GM account exists | POST `/login` with valid creds | **302** to **`/dashboard`**; GET `/dashboard` **200**; `dashboard.html` contains `#connected-players-list` |
| GM-PRE-008 | Persist | **[CRITICAL]** Re-login — library | 1 BG + 1 template in DB | GM logout → login | After login, library lists show **one** BG and **one** template (query DB or UI count) |
| *(scope)* | *(RS)* | *DB-backed state after restart/re-login* | *After restart* | *Re-login* | Same counts as GM-PRE-008 / GM-PRE-013 after re-auth |

---

## 7. Player Pre-battle (PB-PRE-*)

| ID | Feature | Scenario | Given | When | Then (failure indicators) |
|:---|:---|:---|:---|:---|:---|
| PB-PRE-001 | Auth | **[CRITICAL]** [PBF-01] `/login` | Unauthenticated | GET `/login` | **200**; login form; `login.html` |
| PB-PRE-002 | Auth | **[CRITICAL]** [PBF-02] `/register` | Unauthenticated | GET `/register` | **200**; register form |
| PB-PRE-007 | Approval | **[CRITICAL]** [PBF-04] Unapproved login | Pending user | Login POST | **302** to **`/awaiting_approval`**; page title/content **"Awaiting Approval"**; `session['pending_user_id']` set |
| PB-PRE-009 | Approval | **[CRITICAL]** [PBF-05] Approved redirect | User on awaiting page; GM approves | GM approves | Target user receives **`account_approved`** OR redirect; player lands on **`/characters`** with success flash **"Your account has been approved!"** (`success`) |
| PB-PRE-010 | CRUD | **[CRITICAL]** [PBF-06] PNG + No Frame | Approved player | Create character PNG, no frame | DB **`has_frame=False`**; character appears on `/characters` |
| PB-PRE-011 | CRUD | **[CRITICAL]** [PBF-07] JPG + Frame | Approved player | Create with frame | **`has_frame=True`**; framed UI on character card |
| PB-PRE-013 | Lobby | **[CRITICAL]** [PBF-08] Select → Lobby | Session not in battle | Select character | **302** to **`/lobby`** (per `routes_player`) |
| PB-PRE-014 | Lobby | **[CRITICAL]** [PBF-09] Return to Select | In lobby | Reselect | **302** to **`/characters`** |
| PB-PRE-016 | Spectate | **[CRITICAL]** [PBF-10] Join Spectator | On select | Join as Spectator | Spectator view (`spectator.html`); **no** GM controls |
| PB-PRE-018 | Spectate | **[CRITICAL]** [PBF-11] Return to Select | On spectator | Return to Select | **`/characters`** **200** |
| PB-PRE-019 | Join | **[CRITICAL]** [PBF-12] Join Battle Slot | Free slot | Join battle | **302** to `/battle` or `/lobby` per state; optional **`flash`** |
| PB-PRE-021 | RDF | Create Character Gate | Player vs GM | GET `/create_character` | Player: **200** `create_character.html`; GM/other role: **403** or redirect per `routes_player` |

---

## 8. Basic Battle Workflow (BW-*)

| ID | Feature | Scenario | Given | When | Then (failure indicators) |
|:---|:---|:---|:---|:---|:---|
| BW-01 | Setup | **[CRITICAL]** GM session; tracker locked | GM logged in | Non-GM POST to GM route (e.g. place creature) | **403**; optional log line **`SECURITY:`** |
| BW-02 | Setup | **[CRITICAL]** Board: 2+ creatures + BG | GM on board | Place 2+ creatures + BG | DB **`PlacedCreature`** count ≥ 2; BG set |
| BW-03 | Setup | **[CRITICAL]** Players 1–4 join (workflow) | Four accounts | Join in order | Four player slots filled; 5th gets spectator path (**`flash`** battle full warning) — **see SM-INIT-02** |
| BW-04 | Setup | **[CRITICAL]** Spectators 1–2 | Two spectator accounts | Connect | Spectator UI; no player slot |
| BW-06 | Start | **[CRITICAL]** Players redirected | Battle started | — | Players **302** to **`/battle`** |
| BW-07 | Start | **[CRITICAL]** Spectators active view | Spectators connected | Battle starts | Spectator **`spectator.html`** active battle view |
| BW-08 | Init | **[CRITICAL]** Initiative | Battle started | Resolution runs | UI shows initiative result / winning side per template |
| BW-09 | Round | **[CRITICAL]** Round starts at 1 | Battle started | First paint | Round display **1** |
| BW-20 | Turn | **[CRITICAL]** GM End Turn | Battle active | GM End Turn | **`turn_changed`**; `current_side` updates |
| BW-21 | Turn | **[CRITICAL]** Round increments | Rule: end of round | Transition | `current_round` increments in **`turn_changed`** payload |
| BW-22 | Turn | **[CRITICAL]** Players mark finished | Party turn | Players mark done | **`character_finished`** / **`players_updated`** per `battle.py` |
| BW-23 | Turn | **[CRITICAL]** Auto switch to enemies | Last player marks | All finished | **`turn_changed`** to enemy side |
| BW-31 | Repeat | **[CRITICAL]** New session 1–6 | Previous battle ended | Setup again | No stale tokens/HP from prior session |
| BW-32 | Setup | **[CRITICAL]** GM connection panels | Clients connected | GM views dashboard | `#connected-players-list` / `#connected-spectators-list` list usernames |
| BW-33 | Turn | **[CRITICAL]** Enemy turn: no party skip | Enemy turn | Player **Mark Turn** | Control hidden or server no-op; no party **`character_finished`** |

---

## 9. Session Management (SM-*)

| ID | Feature | Scenario | Given | When | Then (failure indicators) |
|:---|:---|:---|:---|:---|:---|
| SM-INIT-01 | Session | **[CRITICAL]** GM login | GM exists | GM logs in | `/dashboard` **200**; socket lists sync |
| SM-INIT-02 | Session | **[CRITICAL]** Players 1–4 join (roster) | Slots available | Four join | **`#connected-players-list` length 4**; **`players_updated`** fires |
| SM-INIT-03 | Session | **[CRITICAL]** Spectator 1 (free) | Slots full | Spec joins | Spectator role; no character slot |
| SM-INIT-04 | Session | **[CRITICAL]** Spectator 2 (forced) | Four players | Spec 2 picks character | **302** to spectator with character; warning flash if defined |
| SM-PRE-01 | GM | **[CRITICAL]** Pre-battle: Kick player | Players in lobby | GM kick | **`kicked_from_battle`** or redirect; player **`/characters`** |
| SM-PRE-02 | GM | **[CRITICAL]** Pre-battle: Kick spectator | Spectator | GM kick | **302** to **`/characters?kicked=true`** (see `spectator.html`) |
| SM-PRE-03 | GM | **[CRITICAL]** Pre-battle: Promote Spec 1 | Slot opens | Promote | Player **`/lobby`** or `/battle` per rules |
| SM-PRE-04 | GM | **[CRITICAL]** Pre-battle: Promote Spec 2 | Slot opens; spec has char | Promote | Battle with character |
| SM-SYNC-01 | GM | **[CRITICAL]** List sync: players | GM on `/dashboard` | Join/leave/kick | `#connected-players-list` DOM updates without full reload |
| SM-SYNC-02 | GM | **[CRITICAL]** List sync: spectators | GM on `/dashboard` | Join/leave/promote | `#connected-spectators-list` updates |
| SM-MID-01 | GM | **[CRITICAL]** Mid-battle: Kick | Battle active | GM kick | Same kick signals as SM-PRE-01; battle room leave |
| SM-MID-02 | GM | **[CRITICAL]** Mid-battle: Promote | Battle; slot opens | Promote | **`promoted_to_player`** to target sid |
| SM-MID-03 | GM | **[CRITICAL]** Mid-battle: Sync | Battle | Connection change | GM lists reflect **`players_updated`** |
| SM-DISC-01 | Session | **[CRITICAL]** Disconnect: two players | Four players; two specs | Two disconnect | Slots open; **`players_updated`** |
| SM-DISC-02 | Session | **[CRITICAL]** Join Battle: Spec 1 | Two slots; free spec | Join Battle | Route per **SM-PRE-03** |
| SM-DISC-03 | Session | **[CRITICAL]** Join Battle: Spec 2 | Two slots; spec has char | Join Battle | Battle with character |
| SM-RECON-01 | Session | **[CRITICAL]** Reconnect: forced spec | Battle full | Reopen battle URL | User in `connected_spectators`; correct role |
| SM-TURN-01 | Turn | **[CRITICAL]** Auto-turn on disconnect | Party turn; 3/4 done | 4th disconnects | **`turn_changed`** to enemies via **`check_all_finished`** path |
| SM-TURN-02 | Turn | Auto-turn: spectator leave | Party turn | Spectator disconnects | **`check_all_finished`** **not** triggered for spectator-only disconnect (per `connection.py` logic) |

---

## 10. Infrastructure & Error Handling

| ID | Feature | Scenario | Given | When | Then (failure indicators) |
|:---|:---|:---|:---|:---|:---|
| INJ-ERR-UP-01 | Upload | Invalid/oversized image | Register or create character | Non-image or **>** size limit | **`flash`** `error` OR field error; DB has **no** partial portrait path |
| INJ-ERR-DB-01 | DB | Database unavailable | SQLite file locked/removed per test harness | GET/POST DB route | **503** or **500** with error page; log line (document expected) |
| INJ-ERR-SESS-01 | Session | Expired/invalid session cookie | Protected route | Request with bad cookie | **302** to **`/login`**; `flash` category **`error`** if login_manager sends message |
| INJ-ERR-GM-01 | GM | GM session lost mid-battle | Battle active | Clear GM cookie / restart | GM GET `/dashboard` → **`/login`**; players: **`session_reset`** / documented behavior |

| 11 | **Filesystem & Permissions** | `INJ-FS-*` | **High** | Verify static/instance folder accessibility and write permissions. |

---

## 11. Filesystem & Permissions (INJ-FS-*)

| ID | Feature | Scenario | Given | When | Then (failure indicators) |
|:---|:---|:---|:---|:---|:---|
| INJ-FS-01 | Static | Positive: `static/uploads` exists | Server start | Check directory | Directory exists; write permission granted |
| INJ-FS-02 | Instance | Positive: `instance/` exists | Server start | Check directory | Directory exists; `site.db` is writable |
| INJ-FS-03 | Uploads | Positive: Portrait write | Valid image upload | Save to disk | File exists in `static/uploads/`; readable by web server |
| INJ-FS-04 | Cleanup | Positive: Portrait delete | Character deleted | Remove from disk | File unlinked from `static/uploads/`; no orphaned assets |

---

## 12. Assertion Catalog (By Signal Type)

| Signal Type | Examples |
|:------------|:---------|
| HTTP | 200/302/403; paths `/login`, `/register`, `/dashboard`, `/characters`, `/awaiting_approval`, `/battle`, `/lobby` |
| Cookies | `session` empty/absent after logout |
| Flash | `flash` tuple `(message, "error"|"success"|"warning")` — match strings where specified |
| Socket.IO | `hp_updated`, `dice_rolled`, `turn_changed`, `players_updated`, `session_reset`, `session_destroyed`, `curtain_toggled`, `template_updated`, `battle_started`, `account_approved`, `kicked_from_battle`, `promoted_to_player`, `error` |
| DOM | `#connected-players-list`, `#connected-spectators-list`, `???`, `??`, curtain overlay nodes |

---

## Traceability Matrix (User Feedback)

| Feedback Theme | Covered By |
|:---|:---|
| **[CRITICAL]** GM Basic Flow Pre-battle (11 points) | **GM-PRE-001** through **GM-PRE-014** |
| **[CRITICAL]** Player Basic Flow Pre-battle (12 points) | **PB-PRE-001** through **PB-PRE-021** |
| **[CRITICAL]** Basic Battle Workflow (17 points) | **BW-01** through **BW-34**, **BW-B3-01**, **BW-E4-01**, **BW-HP-01** through **BW-HP-03** |
| **[CRITICAL]** Session Management (8 points) | **SM-INIT-01** through **SM-TURN-02** |
| Return to login / register links | **RDF-AUTH-P-01**, **INJ-AUTH-01**, **INJ-AUTH-03** |
| Logout | **RDF-A4-P-01** |
| Restart / re-auth / DB after re-login | **INJ-RS-01**, **INJ-RS-02**, **INJ-RS-06**; persistence via **GM-PRE-008**, **GM-PRE-013** |
| Frame / no frame (characters + creatures) | **INJ-FR-01**, **INJ-FR-02**, **RDF-B1-P-01**, **PB-PRE-010**, **PB-PRE-011** |
| HP + visibility + RTS + advanced HP | **RDF-E2-P-01**, **INJ-TOK-02**, **BW-16**–**BW-19**, **BW-34**, **BW-HP-01**–**BW-HP-03** |
| Board geometry (E4) | **BW-E4-01**, **GM-PRE-009**–**GM-PRE-014** |
| Curtain off (not only on) | **INJ-CUR-02**, **BW-24**–**BW-26** |
| Start battle / Finish fight | **BW-05**, **BW-27**–**BW-30**, **SM-RESET-01** |
| Kick / promote / forced spectator | **SM-PRE-01**–**SM-PRE-04**, **SM-MID-01**–**SM-MID-03**, **SM-INIT-03**, **SM-INIT-04**, **PB-PRE-016** |
| Infrastructure / failure modes | **INJ-ERR-UP-01**, **INJ-ERR-DB-01**, **INJ-ERR-SESS-01**, **INJ-ERR-GM-01** |

---

*Note: This matrix represents the audited state of RELEASE-v1.0. For the full list of 150+ scenarios, refer to the internal pipeline artifacts (archived).*
