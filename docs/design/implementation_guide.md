# Design-to-Code Implementation Guide

**Target Agent:** `@agent-senior-developer`
**Purpose:** This document provides strict rules for translating the static HTML designs (located in `docs/design/v1/`) into production-ready Flask/Jinja2 templates.

## Translation Rules for the Developer Agent

When asked to implement a design from the `v1/` folder, you **MUST** adhere to the following rules:

### 1. Extract Structure & Style, Discard Content
* **KEEP:** Tailwind utility classes for layout (Grid, Flexbox, `aspect-video`), typography, colors, borders, and effects (like `mix-blend-mode` or `grayscale`).
* **DISCARD:** All hardcoded text placeholders (e.g., `[CHARACTER NAME]`, `[PORTRAIT]`, `[RESULT]`). These must be replaced entirely with dynamic Jinja2 variables (e.g., `{{ character.name }}`, `url_for('static', filename=...)`).

### 2. Strict Adherence to Requirements
* The designs have been scrubbed of RPG stats (levels, classes) to match the MVP scope. Do NOT re-introduce any stats other than HP.

### 3. Maintain Core Layout Constraints (CRITICAL)
* **Minimum Widths:** The designs use `min-w-[1280px]` (or `1024px` for lobby) on the `<body>` tag combined with `overflow-x-auto`. This is intentional. We are not building a fully responsive mobile UI. If the user resizes their browser too small, the UI should scroll horizontally rather than crushing the grid columns or overlapping elements. **Do not remove these `min-w` constraints.**
* **The 16:9 Battle Board:** The battle board uses a specific flex-wrapper (`flex-1 min-w-0 flex items-center justify-center h-full`) around an `aspect-video max-h-full` container. This ensures the 16:9 ratio is preserved without squishing the side panels. **Do not alter this wrapper logic.**
* **Fixed Side Panels:** The action/log panels use fixed widths (e.g., `w-96 shrink-0`) to prevent them from being crushed. Preserve these constraints.

### 4. Keep it Modular
* Break the UI down into logical Jinja2 partials or macros (e.g., `_player_card.html`, `_creature_token.html`, `_throw_tracker.html`).
* The GM and Player have separate battle board files (`battle_board_gm.html` and `battle_board_player.html`). They share the 16:9 board structure but differ in their action panels and headers. Use Jinja `{% include %}` for shared components to avoid duplication.