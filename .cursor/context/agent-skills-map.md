# Agent skills map (optional, self-serve)

**Purpose:** Help agents **choose** relevant Cursor Skills **without** the human `@`-mentioning them. If nothing matches, continue normally.

**Facts stay in-repo:** Event names, routes, `data-testid` policy, and stack specifics live in **[`AGENTS.md`](../../AGENTS.md)** and **[`authority-tiers.md`](authority-tiers.md)**. Skills hold **procedure**, not a second copy of those tables.

**Where skills live:** **This repo:** **`.cursor/skills/<skill-folder>/SKILL.md`** (team-shared, versioned). **Personal override:** `~/.cursor/skills/<skill-folder>/SKILL.md` (Windows: `%USERPROFILE%\.cursor\skills\`) — use if you fork procedures without changing the project copy.

**How to use this file:** When the current task **clearly** matches a row in the map, **read** the corresponding **`SKILL.md`** below. Skipping is fine.

---

## Map (triggers → skill)

| If the task involves… | Skill folder | `SKILL.md` |
|----------------------|--------------|------------|
| Changing or adding **Socket.IO** handlers/listeners, or **Flask routes** + **templates** + **static JS** together; keeping **events / routes / copy** in sync; **data-testid** for UI tests | `flask-realtime-fullstack-contract` | [SKILL.md](../skills/flask-realtime-fullstack-contract/SKILL.md) |
| **Playwright** (or browser MCP) checks, **Given/When/Then** validation, E2E flakiness, env base URL | `playwright-use-case-verification` | [SKILL.md](../skills/playwright-use-case-verification/SKILL.md) |
| **`docs/requirements-to-do.json`**, **`docs/requirements/groups/`**, **`SPEC:`** story shape, schema / `detailPath` | `requirements-json-group-stories` | [SKILL.md](../skills/requirements-json-group-stories/SKILL.md) |
| **Debugging** unclear bugs: narrow hypotheses, logs, repro, avoid thrash (Flask + SQLite + realtime) | `evidence-first-debug-flask` | [SKILL.md](../skills/evidence-first-debug-flask/SKILL.md) |

---

## Maintenance

- Edit skill bodies **only** under **`.cursor/skills/<name>/SKILL.md`** — this file is the index + triggers only.
- When you add a new **category** of work, add **one** map row and **one** new folder under **`.cursor/skills/`** — prefer **broad** skills over many tiny ones.
- Update **[`AUDIT-PLAN.md`](../../AUDIT-PLAN.md)** Phase 6 if you treat this file as the canonical skills index.
