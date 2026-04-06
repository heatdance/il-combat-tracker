# Combat Tracker -- UI Refactor Plan (To-Do)

*UI Refactor Plan — April 2, 2026*

**Design System:** Sulphur & Sinew (`docs/design/v1/*.html`, `docs/design/Sulphur_Sinew_Design.md`)
**Pipeline:** `REFACTOR-DEV:` keyword → `.cursor/rules/pipelines/pipeline-refactor-dev.mdc`

**Key Constraint:** Follow the new design and adapt code to it. Keep code stable to avoid new bugs. All `data-testid` attributes, WebSocket event names, and Flask routes are preserved.

## Dependency Order

```
SG-1 ✅ (foundation, must be first — DONE)
    ↓
SG-2 ✅  SG-3 ✅  SG-4 ✅     (auth screens — DONE)
SG-5 ✅ → SG-6 ✅              (character/lobby — DONE)
SG-7 ✅ (13 stories)           (dashboard — ALL DONE, moved to requirements-done.md)
SG-8-PRE [ ] (5 parallel investigations)    (battle prep)
SG-8a [ ] → SG-8b [ ] → SG-8c [ ] → SG-8d [ ] → SG-8e [ ] → SG-8f [ ]  (battle restructure — BLOCKED until SG-8-PRE)
SG-9.1 [ ]  SG-9.2 [ ]  SG-9.3 [ ]  (foundation-only, parallel)
```

*(SG-7 is complete; see **Section 7** in `requirements-done.md`.)*

---

## Story Group 7: GM Dashboard — All Complete

**Status:** ✅ SG-7a through SG-7o (13 stories) ALL COMPLETE + Ad-hoc Refinements
**Moved to:** `requirements-done.md` Section 7

**Rationale:** SG-7 consists of:
- SG-7a through SG-7e (initial 5 passes for shell, panels, board, layout, UX)
- SG-7f through SG-7o (10 extended stories for refinements, bugfixes, image loading)
- Multiple ad-hoc fixes based on user feedback (HP system, Combat Tracker, Dice Roller, Pending Approvals, Battle Board sizing, etc.)

All stories have been implemented, tested, and documented. See `requirements-done.md` for full completion details and lessons learned.

---

## Story Group 8: Battle View Restructure — Parallel Investigation + Sequential Implementation

**Status:** Investigation phase (SG-8-PRE) ready for execution
**Dependency:** SG-1 ✅, SG-7 ✅ (all complete, documented in requirements-done.md)
**Critical Requirements:**
- **Critical 1:** Battle board dimensions MUST be identical in GM dashboard and player view for consistency
- **Critical 3 (Player View Layout):** battle.html layout is 70/30 horizontal split:
  - Left 70% (board zone): 80% board / 20% buttons (Mark Finished, Join Spectators, Exit Fight)
  - Right 30%: Roll Panel + Roll Log
- **High 6 (Fixed-Width):** Both GM dashboard and player battle view are **fixed-width**. Minimum width must be such that layout does NOT break. **E2E testing script REQUIRED** to verify both views maintain layout integrity at minimum width.

### Investigation Phase: SG-8-PRE Stories

**Status:** ✅ All 5 investigation stories complete (SG-8-PRE-1 through SG-8-PRE-5)
**Moved to:** `requirements-done.md` Section 8
**Date Completed:** April 6, 2026

All investigation stories have been audited and validated. See `requirements-done.md` for full investigation details, critical blockers, and decisions required for implementation.

---

### Implementation Phase: SG-8a through SG-8f (Sequential)

**BLOCKED until:** SG-8-PRE-1 and SG-8-PRE-3 complete (now ✅ done). (SG-8-PRE-2, SG-8-PRE-4, SG-8-PRE-5 inform later stories; SG-8a may begin once core blockers are ready.)

**Planning Note (Audit Finding):** SG-8-PRE-1 and SG-8-PRE-3 are **core blockers** for SG-8a. PRE-2, PRE-4, PRE-5 inform SG-8b/SG-8c but do not block SG-8a start.

**Critical Decisions from SG-8-PRE (Resolved by User - April 6, 2026):**
1. ✅ **Width Model (SG-8b):** Fixed width `w-96` (~384px) APPROVED — design prioritizes consistency over responsiveness
2. ✅ **Right Panel Visibility (SG-8c):** Spectators **DO see** the Roll Panel (identical to player view)
3. ✅ **Initiative Visibility (SG-8c):** Spectators **DO see** initiative result, current round, current turn (shared in chrome)
4. ✅ **Spectator Actions (SG-8c):** Single "Join Battle" button (active when slot available) replaces all player action buttons

---

#### [SG-8a] Audit and Synchronize Board Sizes — [✅]

**Objective:** Verify that all three battle views have identical board dimensions and document the current state.

**Dependency:** SG-8-PRE-1, SG-8-PRE-3 complete.

**Scope:**
- Verify current board dimensions in all three views (GM dashboard, player battle, spectator)
- Measure exact pixel dimensions at 1024px viewport, 100% zoom
- Document the current sizing approach (all use 640×360 inline styles)
- Verify the 16:9 aspect ratio is maintained
- Confirm no CSS changes are needed (verification-only task)

**Key findings (from audit):**
- ✅ GM dashboard: `width: 640px; height: 360px;` (inline styles, lines ~180-181)
- ✅ Player battle: `width: 640px; height: 360px;` (inline styles, lines ~73-75)
- ✅ Spectator view: `width: 640px; height: 360px;` (inline styles, lines ~78-80)
- **Result:** All three boards are ALREADY SYNCHRONIZED at 640×360 ±0px (within ±5px tolerance)
- No CSS changes needed; existing design is correct

**Constraints:**
- Do NOT change JavaScript handlers or Socket.IO logic
- Preserve all `data-testid` attributes
- No layout restructuring (SG-8b covers that)
- Verification-only task; no template modifications

**Acceptance Criteria:**
- ✅ All three battle boards verified at identical pixel dimensions (640×360, ±0px = within ±5px tolerance)
- ✅ Aspect ratio confirmed (16:9 for all)
- ✅ No regressions in token positioning or drag behavior (token positions use percentages, unaffected by fixed board size)
- ✅ Measurement methodology documented: 1024px viewport, 100% zoom, DevTools Inspector

**Deliverable:** Verification document confirming board size synchronization is complete

---

#### [SG-8b] Restructure battle.html Layout (Flex-Row) — [ ]

**Objective:** Replace centered/stacked layout with full-height flex-row layout.

**Dependency:** SG-8a complete (boards synchronized), SG-8-PRE-4 complete (right panel defined).

**Scope:**
- Apply `flex flex-row h-screen` to main container
- Left area: `flex-1` for board (maintains aspect-video ratio)
- Right area: **Fixed width `w-96`** (consistent 384px, not adaptive/responsive) — design prioritizes stability over responsiveness
- Add fixed yellow header with round/turn info at top
- Structure right panel with dice roller, HP tracker, turn log
- **Add PR (Private Roll) toggle to dice roller** (specified in PRE-4 scope; currently missing UI)

**Key changes:**
- Restructure only; no style token changes yet
- Add right panel content (move/adapt from dashboard or create new)
- Ensure PR toggle for private rolls is functional and visible in right panel
- Set right panel to fixed width: `w-96` (not `flex: 0 0 30%`)

**Constraints:**
- Do NOT modify WebSocket handlers, event names, or Jinja2 conditionals
- Preserve all `data-testid` attributes
- No color token changes (SG-8d covers that)
- Right panel width is FIXED at w-96; no responsive scaling (approved design decision)

**Acceptance Criteria:**
- battle.html renders in flex-row layout without document scroll
- Board on left, right panel on right (fixed width w-96)
- All playable elements visible and accessible
- All Socket.IO handlers still function
- Right panel width is w-96 (confirmed decision; not responsive 30%)
- PR toggle present and functional in dice roller for private roll marking

---

#### [SG-8c] Restructure spectator.html Layout (Mirror Player View) — [ ]

**Objective:** Apply identical layout to spectator view with player-specific action buttons replaced by "Join Battle" button.

**Dependency:** SG-8b complete (player layout restructured), SG-8-PRE-5 complete (decision made).

**Decision (from user):**
- Spectators see the **same view as players** with identical layout (70/30 horizontal split, flex-row, aspect-video board)
- Spectators **DO see** the Roll Panel (same content as players see)
- Spectators **DO see** initiative result, current round, and current turn
- Spectators see **one action button: "Join Battle"** (active only when slot available), replacing Mark Turn, Roll, etc.

**Scope:**
- Apply identical structure from SG-8b to spectator.html: 70/30 horizontal split, flex-row, aspect-video board on left, fixed-width right panel (w-96)
- Right panel displays Roll Panel (dice roller, roll log) — visible to spectators as read-only
- Header displays initiative result, current round, current turn (shared visibility)
- Replace all action buttons (Mark Turn, Roll, Mark Finished, etc.) with single "Join Battle" button
- Button state: active (clickable) when a player slot is available; disabled when battle is full (4 players max)
- Preserve spectator-specific messaging: "Battle is full", "You are spectating", join confirmation
- Preserve Mark Turn button hidden (player-only restriction maintained via button display logic)

**Key changes:**
- Apply flex-row layout to spectator container (identical structure to player)
- Keep Roll Panel visible but read-only (spectators see rolls but don't roll themselves)
- Replace action button section with single "Join Battle" button
- Confirm initiative/round/turn are in shared chrome (visible to both players and spectators)
- Hide player-only buttons (Mark Turn) and show Join Battle instead

**Constraints:**
- Preserve all `data-testid` attributes
- Preserve disconnect overlay and related UX
- No style token changes yet (SG-8d covers that)
- Spectator view must have identical layout to player view (same w-96 right panel, 70/30 split)
- "Join Battle" button is the ONLY action button visible to spectators

**Acceptance Criteria:**
- Spectator view renders with identical layout to player view (70/30 split, flex-row, w-96 right panel)
- Roll Panel visible to spectators (read-only, no roll interaction)
- Initiative result, current round, current turn visible to spectators (in shared chrome)
- Only "Join Battle" button shown to spectators (all other action buttons hidden)
- "Join Battle" button is active when slot available, disabled when 4 players in battle
- No regressions in spectator-only features (join, messages, disconnect overlay)
- Layout and content visibility fully align with player view design

---

#### [SG-8d] Replace Hardcoded Colors with Design Tokens — [ ]

**Objective:** Replace `#4caf50`, `#f44336`, `#333` with Sulphur & Sinew tokens.

**Dependency:** SG-8b complete (layout stable), SG-8c complete (spectator layout stable).

**Scope:**
- Search `battle.html` and `spectator.html` for hardcoded colors
- Replace with design tokens (green → `#4caf50`, error → `#93000a`, surface → `#131313`, etc.)

**Key changes:**
- Update inline styles in HTML
- Update Tailwind color classes
- Update JavaScript-generated HTML color values (if any)

**Constraints:**
- Do NOT modify handler logic or element IDs
- Preserve all `data-testid` attributes

**Acceptance Criteria:**
- No hardcoded colors remain in HTML or inline styles
- All colors replaced with design token equivalents
- Visual appearance consistent with Sulphur & Sinew design

---

#### [SG-8e] Replace Border-Radius with 0px — [ ]

**Objective:** Remove all rounded corners; enforce RULE-04 (border-radius: 0px) everywhere.

**Dependency:** SG-8d complete (colors updated).

**Scope:**
- Replace all `border-radius: 50%`, `border-radius: 8px`, `rounded-lg`, etc. with `border-radius: 0px` or `rounded-none`
- **CRITICAL:** Update JS-generated HTML strings in `players_updated` and `token_added` handlers that inject inline `border-radius: 50%`
- Verify cropper widget `.token-preview` retains `border-radius: 50%` (acceptable exception for editor UX)

**Key changes:**
- Update CSS and Tailwind classes
- Update JavaScript template literals and string concatenation

**Constraints:**
- Exception: `.token-preview` and `.framed` inside cropper widget MAY retain `border-radius: 50%`
- Exception: Cropper UI library elements may retain original styling

**Acceptance Criteria:**
- No `border-radius: 50%` remains in battle/spectator token HTML (except cropper editor)
- No rounded corners visible on any battle board tokens or UI elements
- Cropper preview widget styling unaffected (acceptable exception)

---

#### [SG-8f] Battle View Integration & Regression Testing — [ ]

**Objective:** Comprehensive testing and final QA before marking SG-8 complete.

**Dependency:** SG-8e complete (all styling done).

**Scope:**
- Verify token drag/drop works with new layout
- Test token positioning persistence across drag operations
- Test WebSocket event propagation for token updates
- Verify player/spectator view alignment with GM dashboard
- Regression testing: ensure no features broken
- **Performance testing:** Verify token drag operations on GM board do not cause jank or frame drops
  - Test with multiple tokens (10+, 20+) to stress-test drag performance
  - Monitor `getBoundingClientRect()` calls; verify no excessive reflow
- **E2E testing per High 6 requirement:**
  1. GM dashboard layout integrity at minimum width (1024px)
  2. Player battle view layout integrity at minimum width (70/30 split maintained)
  3. Spectator view layout integrity at minimum width (identical to player)
  4. No horizontal scrolling at any supported viewport width
- **Edge case testing:**
  - Verify 16:9 aspect ratio maintained at minimum viewport height
  - Test float precision: token positions persist correctly after multiple drag operations (no drift)
  - Verify hardcoded minimums: background 10%, tokens 3% (don't squeeze below these)

**Acceptance Criteria:**
- All token drag/drop operations work correctly
- Token positions persist correctly after save/reload
- WebSocket event handlers all functional
- Player and spectator views render identically (per SG-8c decision)
- No regressions introduced vs. SG-7 final state
- Board sizes identical between all three views (±5px)
- Performance: no noticeable jank on drag operations with 10+ tokens
- E2E tests pass for all three views at minimum width (1024px) with 70/30 split maintained
- Aspect ratio and float precision edge cases handled correctly

---

## Summary: SG-8 Implementation Strategy

**Phase 1: Investigation (SG-8-PRE-1 through SG-8-PRE-5)**
- Parallel execution
- No code changes
- Produces decision documents to guide implementation
- **CRITICAL:** Answers the 5 key ambiguities identified in audit

**Phase 2: Implementation (SG-8a through SG-8f)**
- Sequential execution (each depends on previous)
- Clear scope boundaries
- **CRITICAL SYNC POINT:** SG-8a ensures board sizes match before layout changes
- Explicit acceptance criteria for each story

**Key Differences from Original SG-8 Plan:**
1. ✅ Separated investigation from implementation
2. ✅ Added explicit "board size sync" story (SG-8a)
3. ✅ Split large SG-8a and SG-8b into smaller, focused stories
4. ✅ Added spectator view as separate story (SG-8c)
5. ✅ Added integration/regression testing story (SG-8f)


## Story Group 9: Foundation-Only Screens — Parallel

**Status:** Not Started
**Dependency:** SG-1 ✅. SG-9.1, SG-9.2, SG-9.3 can be executed in parallel.

### [SG-9.1] Spectator Screen — [ ]

Apply Sulphur & Sinew shell to spectator.html. Duplicate socket.io already removed by SG-1.3.

**REFACTOR-DEV Prompt:**
```
REFACTOR-DEV: Implement story SG-9.1 — Spectator Screen Foundation.
Scope: Apply the Sulphur & Sinew design system shell to spectator.html.
Files: app/templates/spectator.html
Design rules: RULE-01..05, RULE-08..14, RULE-17..20.
Key changes: add Tailwind CDN + config, Google Fonts, grain overlay, dark mode shell; add fixed yellow player header; apply color tokens to existing content; add data-testid="curtain-overlay" to the curtain/blackout element for test parity.
Dependency: SG-1 complete (duplicate socket.io removed by SG-1.3, shared classes in ui.css).
Approach: RESTRUCTURE (shell only — inner logic untouched)
Constraint: Do NOT modify any data-testid attributes. Do NOT alter WebSocket event names or handlers. Preserve showDisconnectOverlay() call (added by SG-1.2).
When done, confirm spectator.html renders with Tailwind shell and curtain overlay has data-testid attribute.
```

### [SG-9.2] Character & Creature Form Screens — [ ]

Apply foundation to all 3 form templates. Cropper preview widget exception: may keep `border-radius: 50%` for editor UX.

**REFACTOR-DEV Prompt:**
```
REFACTOR-DEV: Implement story SG-9.2 — Character & Creature Form Screens Foundation.
Scope: Apply the Sulphur & Sinew design system shell to create_character.html, edit_character.html, and edit_creature.html.
Files: app/templates/create_character.html, app/templates/edit_character.html, app/templates/edit_creature.html
Design rules: RULE-01..05, RULE-08..14, RULE-17..20, RULE-21 (form inputs), RULE-22 (submit button), RULE-04 (0px border-radius).
Key changes: add Tailwind CDN + config, Google Fonts, grain overlay, dark mode shell to all 3 files; apply color tokens and 0px border-radius to form elements.
EXCEPTION: The Cropper.js preview widget (.token-preview and .framed inside the cropper container) MAY retain border-radius: 50% as an editor-only UX decision. Battle tokens must be 0px, but the in-editor circular preview is acceptable.
Dependency: SG-1 complete.
Approach: RESTRUCTURE (shell) + RESTYLE (tokens)
Constraint: Do NOT modify any Cropper.js initialization logic. Do NOT alter form field names or Flask action targets. Do NOT modify any data-testid attributes.
When done, confirm all 3 form templates render with Tailwind shell and form inputs are styled with design tokens.
```

### [SG-9.3] Error Screen — [ ]

Apply Sulphur & Sinew shell and error banner styling to error.html.

**REFACTOR-DEV Prompt:**
```
REFACTOR-DEV: Implement story SG-9.3 — Error Screen Foundation.
Scope: Apply the Sulphur & Sinew design system shell and error banner pattern to error.html.
Files: app/templates/error.html
Design rules: RULE-01..05, RULE-08..14, RULE-17..20, RULE-23 (error banner pattern).
Key changes: add Tailwind CDN + config, Google Fonts, grain overlay, dark mode shell; apply error banner pattern (bg-error-container, border-l-4 border-error) to the error message display; apply dark surface and color tokens.
Dependency: SG-1 complete.
Approach: RESTRUCTURE (shell) + RESTYLE (tokens)
Constraint: Do NOT modify any Jinja2 error variables. Do NOT alter any data-testid attributes.
When done, confirm error.html renders with Tailwind shell and error message is displayed with the correct error-container styling.
```

---

## Key Findings (from 8-Phase Pipeline)

1. **Brutalist shadow is context-dependent:** yellow (`#f5d41e`) on login, grey (`#989178`) on register, black (`#000`) on context menu.
2. **JS-generated markup strings also hardcode border-radius:** Pure CSS fix insufficient for SG-8b — must update the JS string literals directly.
3. **Cropper preview exception:** `.token-preview/.framed` may keep `border-radius: 50%` for in-editor UX; battle tokens must be 0.
4. **dashboard.html strict sequence:** 1100+ line file — SG-7a → 7b → 7c must NOT be parallelized.
5. **SG-5 and SG-6 share header recipe:** SG-6.1 must read SG-5.1's header classes and copy them exactly.
6. **data-session-state on `<body>`:** Must be preserved across all shell refactors — required by E2E tests.


1. CSS Class vs Inline Sizing (ASSUMPTION-2)
Issue: Board dimensions are enforced differently per view:

GM Dashboard: Tailwind classes (aspect-video, w-full) — computed dynamically
Player/Spectator: Inline styles (width: 640px; height: 360px) — hardcoded
Recommendation: Deliverable should document both methods under "Aspect Ratio Enforcement" section, not just class names.

2. Measurement Protocol (Implicit)
Issue: "Exact pixel dimensions" (L66) does not specify at what viewport width or using what tool.

Recommendation: Include in deliverable:

Measurement environment (e.g., "1024px minimum design width")
Tool/method (e.g., "DevTools Inspector, 100% zoom")
For flex layouts (w-full), document min/typical dimensions if variable

