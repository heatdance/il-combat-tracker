# UI copy inventory (Mork Borg Combat Tracker)

Human-readable list of **meaningful text** shown in the app: titles, labels, buttons, banners, flashes, toasts, and system messages.  
**Conditions** are noted where the text is not always visible.

---

## How to use this doc

- **You (author / designer):** Read by **screen** below — each subsection is a page or flow. Use it for rewrites, localization, or consistency passes.
- **Maintainers:** See **Appendix A** for which files define strings (templates, routes, JS).

---

## Product & browser titles

| Text | Where / condition |
|------|-------------------|
| **Combat Tracker - …** | Every page’s `<title>` suffix: Login, Register, Awaiting Approval, Characters, Create Character, Edit Character, Lobby, GM Dashboard, Battle Board, Spectator View, Edit Creature Template, Error `{{ error_code }}`. |
| **MORK BORG** | Login hero; battle & spectator headers (brand). |
| **MORK BORG BATTLE BOARD** | Player battle header (split: “MORK BORG” + subtitle “BATTLE BOARD”). |
| **MORK BORG SPECTATOR** | Spectator header (“MORK BORG” + “SPECTATOR”). |

---

## Shared components (all pages that load `ui_utils.js`)

| Text | Where / condition |
|------|-------------------|
| **Cancel** / **Confirm** | `showConfirm()` modal — used for destructive or irreversible actions (e.g. delete character, exit battle, GM reset/finish). |
| **Server Stopped** | Full-screen disconnect overlay when socket drops (`transport close` / `ping timeout`). |
| **The connection to the server was lost.** | Same overlay body copy. |
| **Return to Login** | Button on disconnect overlay → `/login`. |

---

## Login (`/login`)

| Text | Where / condition |
|------|-------------------|
| **MORK BORG** | Main heading. |
| **Username** / **Password** | Field labels; placeholders e.g. `Player1`, `••••••••`. |
| **LOGIN** | Submit button. |
| **NO USER YET?** **REGISTER HERE** | Footer link to register. |
| Flash: see **Server — Authentication** below. |

---

## Register (`/register`)

| Text | Where / condition |
|------|-------------------|
| **Username** / **Password** | Labels; **MIN 4 CHARACTERS** hint under password. |
| **REGISTER** | Submit button. |
| **ALREADY REGISTERED?** **LOGIN HERE** | Footer link. |
| Toast (client): **Your account has been approved! Redirecting to login...** | Socket `player_approved` when username matches. |
| Flash: registration success/errors — **Server — Authentication**. |

---

## Awaiting approval (`/awaiting_approval`)

| Text | Where / condition |
|------|-------------------|
| **AWAITING APPROVAL** | Main heading. |
| **Your compact has been submitted.** / **You may not enter the void until the GM grants you access.** | Body copy (two lines). |
| **RETURN TO LOGIN** | Logout-style button back to login flow. |
| `hourglass_empty` icon | Decorative (Material Symbol). |

---

## Character select (`/characters`)

| Text | Where / condition |
|------|-------------------|
| **CHARACTERS** | Header. |
| **Logout** | Header link. |
| **HP** | Label above current/max display. |
| **`{current} / {max}`** | Dynamic HP numbers. |
| **SELECT** | Per-character primary action. |
| **EDIT** / **DELETE** | Secondary actions. |
| **NO IMAGE** | Placeholder if character has no portrait. |
| **DEAD** | Overlay on dead characters (`current_hp < 0`); skull icon label context. |
| **CREATE CHARACTER** | Empty slot CTA (dashed card). |
| **EMPTY** | Unused slot placeholder. |
| **SPECTATE BATTLE INSTEAD** | Footer link to spectator mode. |
| **CONNECTED** | Footer status. |
| **WAITING FOR GM...** | Footer flavor status. |
| Flash: character limits, battle full → spectator, etc. — **Server — Player**. |

---

## Create character (`/create_character`)

| Text | Where / condition |
|------|-------------------|
| **CREATE CHARACTER** | Header + submit. |
| **CHARACTER NAME**, **MAX HP**, **PORTRAIT**, **USE STYLIZED FRAME** | Form labels. |
| **[ UPLOAD IMAGE ]** | File picker affordance. |
| **PREVIEW** | Cropper preview label. |
| **BACK TO CHARACTERS** | Footer. |

---

## Edit character (`/edit_character`)

| Text | Where / condition |
|------|-------------------|
| **EDIT CHARACTER** | Header. |
| Character name + “Edit Character” subtitle | Card title area. |
| **CURRENT PORTRAIT** | If image exists. |
| **CHARACTER NAME**, **MAX HP**, **CURRENT HP** | Fields. |
| **USE STYLIZED FRAME** | Checkbox. |
| **UPDATE PORTRAIT** / **[ UPLOAD NEW IMAGE ]** | Portrait change. |
| **PREVIEW** | After new image chosen. |
| **SAVE CHANGES** | Submit. |
| **CANCEL** | Footer → character list. |
| Flash: battle lock, validation — **Server — Player**. |

---

## Battle lobby (`/lobby`)

| Text | Where / condition |
|------|-------------------|
| **BATTLE LOBBY** | Header. |
| **Something lingers...** | Flavor headline (`data-testid="lobby-status"`). |
| Character name | Under portrait. |
| **RESELECT CHARACTER** | Link back to character select. |
| **SPECTATE** | Footer link (if present). |
| **CONNECTED** / **WAITING FOR GM...** | Footer pattern (aligns with characters page). |
| Flash: see **Server — Player**. |

---

## Player battle (`/battle` or join route)

| Text | Where / condition |
|------|-------------------|
| **THE GM IS PREPARING** / **Wait in the darkness.** | Curtain overlay when GM has not dropped curtain (or waiting state — see template logic). |
| **MORK BORG** + **BATTLE BOARD** | Header. |
| `username — character name` | Header subtitle. |
| **EXIT BATTLE** | Opens confirm *“Exit the battle?”* then POST. |
| **LOGOUT** | Header. |
| **NO BACKGROUND SET** | Board placeholder when no background. |
| **ROUND** *n* **—** **PARTY TURN** / **ENEMY TURN** | Action bar when initiative exists. |
| **MARK TURN** | Shown on party turn when applicable; style changes when turn already marked. |
| **JOIN SPECTATORS** | Shown when character HP &lt; 0. |
| **WAITING FOR GM TO START THE BATTLE...** | Before initiative. |
| **INITIATIVE ROLLED** / **STAGING** | Right panel initiative header. |
| Result / winner / staging hints | Dynamic initiative copy. |
| **DICE ROLLER** / **ROLL** / placeholder **1d20** | Dice UI. |
| **HP:** … **KO** / **DEAD** | Token overlays and labels. |
| **???** | Hidden creature name when GM hides name. |
| **??** | Hidden HP when GM hides HP. |
| Toast: bad dice formula; session messages — inline JS. |

---

## Spectator (`/spectator`)

| Text | Where / condition |
|------|-------------------|
| Same curtain **THE GM IS PREPARING** when applicable | Overlay. |
| **MORK BORG** + **SPECTATOR** | Header. |
| **CHARACTER SELECT** / **LOGOUT** | Header actions. |
| **NO ACTIVE BATTLE** | Board empty state (no background / no session variant). |
| **ROUND** / **PARTY TURN** / **ENEMY TURN** / **SPECTATING** | Action bar. |
| **JOIN BATTLE** | When a player slot opens (`#join-container`). |
| Dynamic **spectator-msg** | Flash or server messages (e.g. battle full). |
| **Your character has fallen. You are spectating.** | `#dead-msg` (JS may show). |
| **INITIATIVE ROLLED** / roll log panel | Right column. |
| Toast: **The GM has added you to the battle! Please select a character.** | On `promoted_to_player`. |

---

## GM dashboard (`/gm/dashboard`)

| Text | Where / condition |
|------|-------------------|
| **GM DASHBOARD** | Header. |
| Left tabs: **PENDING**, **PLAYERS**, **SPECS** | Approval / lists / spectators. |
| **APPROVE** / **REJECT** | Pending player rows. |
| **GM DICE ROLLER** / formula default **1d20** / **PRIV** / **ROLL** | GM private dice. |
| **THE STAGING AREA** | Center title. |
| **NO BACKGROUND SET** | When no background image. |
| **ROUND** / turn **Party** / **Enemies** / **None** | Combat tracker strip. |
| **END TURN** / **RESET HP** / **FINISH FIGHT** | Combat actions (state-gated). |
| **START BATTLE** | Before battle. |
| **DROP CURTAIN** / **RAISE CURTAIN** | During battle (toggles). |
| **CREATURES** / **BACKGROUNDS** | Right panel tabs. |
| **NEW CREATURE** / **ADD BACKGROUND** | Forms. |
| **NO IMAGE** | Creature row without art. |
| **EDIT** / **DELETE** | Creature template rows. |
| Token chrome: creature name, **HP:** current/max, **Undo**, **HP** / **Name** toggles, **Remove** | On-board tokens (battle state + curtain rules hide some controls). |
| **Bring Forward** / **Remove Token** | `gm_board.js` token menu actions. |
| Toasts: turn ended, battle started/finished, dice format, template updated, etc. | Inline dashboard JS. |

---

## Edit creature template (GM)

| Text | Where / condition |
|------|-------------------|
| **EDIT CREATURE** | Header. |
| **Creature template** | Subtitle. |
| **Current portrait** | If image exists. |
| **Name**, **Max HP**, **Current HP**, **Use stylized frame**, **Update portrait**, **Save changes** | Form. |
| **Back to dashboard** | Footer. |

---

## Error page (404 / 429 / 500, etc.)

| Text | Where / condition |
|------|-------------------|
| **ERROR** `{{ error_code }}` | Heading. |
| `{{ error_message }}` | Banner body — from handler (e.g. *Page not found.*, *Too many requests…*, generic 500). |
| **Please wait … seconds** (429) | Countdown copy. |
| **Return to Safety** | Link home `/`. |

### Global HTTP handlers (`app.py`)

| Text | When |
|------|------|
| *Page not found.* | 404 |
| Flash: **You don't have permission to access this resource.** | 403 → redirect by role |
| *Too many requests. Please slow down and try again in a minute.* | 429 |
| *A database error occurred. Please try again.* | 500 (DB) |
| *An unexpected internal server error occurred.* | 500 (generic) |

---

## Server — Authentication (`routes_auth.py` + flashes)

| Message | Typical condition |
|---------|-------------------|
| All fields are required | Empty register. |
| Password must be at least 4 characters long | Short password. |
| User {name} has been created! Please wait for approval. | Success register. |
| Username already exists | Duplicate. |
| Invalid username or password | Failed login. |
| Your account has been approved! | Shown around approval flow. |

---

## Server — Player (`routes_player.py` flashes)

| Message | Typical condition |
|---------|-------------------|
| Maximum number of characters (3) | Create when full. |
| Name and Max HP are required. | Validation. |
| A character named '…' already exists… | Duplicate name. |
| Max HP must be a number. | Bad input. |
| You cannot edit your character during a battle. | Edit while battle. |
| Name, Max HP, and Current HP are required. | Edit validation. |
| HP values must be numbers. | Edit validation. |
| Character '…' updated successfully. | Edit success. |
| The battle is full (maximum 4 players). You have joined as a spectator. | Lobby/spectator routing. |
| Character not found or access denied. | Bad id / permission. |
| You cannot delete your character during a battle. | Delete in battle. |
| You cannot delete a character that is currently in a battle. | Delete while active in fight. |
| Character '…' deleted. | Delete success. |
| You have been removed from the battle by the GM. | Kick. |
| Please select a character to join the battle. | Join without selection. |
| The battle is full. You cannot join yet. | Join when full. |
| You need to create a character first. | Join with no chars. |
| Re-joining battle with your selected character. | Rejoin success. |
| Slot available! Please select a character to join. | Slot opened. |

---

## Server — GM (`routes_gm.py` flashes & JSON)

| Message | Typical condition |
|---------|-------------------|
| Name and Max HP are required. | Create creature. |
| Max HP must be a number. | Create creature. |
| Name, Max HP, and Current HP are required. | Edit creature. |
| Background name is required. | Add background. |
| Maximum creature limit (13)… | JSON error placing creature. |
| Creature template not found | JSON 404. |
| Battle is already active / No active session / No active battle / Initiative has not been rolled yet. | GM API errors. |
| Battle is full. Kick someone first. | Promote when full. |

---

## WebSocket — dice / permissions (`events/battle.py`)

| Message | When |
|---------|------|
| Invalid dice formula: … | Bad roll parsing. |
| You do not have permission to update this. | HP update denied. |
| You do not have permission to undo this. | Undo denied. |

---

## Appendix A — Source files (maintainer index)

Use these when updating copy in code:

| Area | Files |
|------|--------|
| HTML templates | `app/templates/*.html` |
| Shared CSS copy (classes) | `app/static/css/ui.css` |
| Toasts, confirm, disconnect | `app/static/js/ui_utils.js` |
| GM board token UI | `app/static/js/gm_board.js` |
| GM dashboard inline UI | `app/templates/dashboard.html` (large inline JS) |
| Player battle inline UI | `app/templates/battle.html` |
| Spectator inline UI | `app/templates/spectator.html` |
| Auth flashes | `app/routes_auth.py` |
| Player flashes | `app/routes_player.py` |
| GM flashes & JSON messages | `app/routes_gm.py` |
| Global errors & flashes | `app/app.py` |
| Socket errors | `app/events/battle.py` (and related event modules) |

---

*Generated for consistency and localization prep; adjust this file when you change user-visible strings.*
