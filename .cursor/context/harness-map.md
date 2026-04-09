# Agent harness map

**Where next:** [`AGENTS.md`](../../AGENTS.md) (operations). **Doc precedence:** [`authority-tiers.md`](authority-tiers.md).

**Skip** purely conversational turns. If **`.cursor/temp/session_handoff.md`** exists, read it first (see **`global-session-handoff.mdc`**).

---

## Flow

1. **Keyword?** (`SPEC:` / `AUDIT:` / `THINK:` / `TEACH:` / `DEV:`) → **[`global-router.mdc`](../rules/global/global-router.mdc)** — then **`Read`** the mapped playbook and run it from its **first phase** (intel: Phase 0 + one fork; dev/tutor: Phase 1).
2. **Touch app / templates / app static / tests?** → **`AGENTS.md`** before editing.
3. **Which doc wins?** → **`authority-tiers.md`**.
4. **Where is X?** → **`AGENTS.md`** + search.

**Subprocesses:** separate **`Task`** when the playbook requires it; else inline phases per **HOW-TO** / playbook.

**Precedence:** User chat → always-applied rules → pipeline forbiddens → **`AGENTS.md`** + **`authority-tiers`** → README → Tier B/C.

---

## Links

| Need | File |
|------|------|
| Keywords + execution | [`global-router.mdc`](../rules/global/global-router.mdc) |
| `.cursor/` layout | [`HOW-TO.md`](../HOW-TO.md) |
| Commands, contracts | [`AGENTS.md`](../../AGENTS.md) |
| Tier A/B/C | [`authority-tiers.md`](authority-tiers.md) |
| Optional skills | [`agent-skills-map.md`](agent-skills-map.md) |
