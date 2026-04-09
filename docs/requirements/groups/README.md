# Story groups & sprints (detailed scope)

**Purpose:** Keep the **global** plans (`docs/requirements-to-do.json`, `docs/requirements-done.json`) as **short machine-readable checklists**. Put **detailed** requirements, user stories, use cases, and agent-oriented context **here**—one folder per story group or sprint.

## Layout

```text
docs/requirements/groups/
  README.md                 ← this file
  _template/                ← copy to create a new group
  <groupId>/                ← e.g. SG-9, sprint-2026-05
    README.md               ← human overview + link back to global JSON rows
    stories.json            ← optional: machine-readable stories (same schema as _template)
    ...                     ← supporting notes, diagrams (optional)
```

## Bidirectional links (fixation after implementation)

1. **Global → group:** Each **open** item in `requirements-to-do.json` that represents a body of work SHOULD set `detailPath` to this folder (e.g. `docs/requirements/groups/my-feature/`). **Done** history lives as rows in `requirements-done.json` with `detailPath: null` — do not create new group folders solely to archive completed releases.

2. **Group → global:** Each group folder MUST contain a `README.md` (or `manifest.json`) that states:
   - `groupId` matching the global JSON item `id`
   - Link to the **canonical global row** (which file + which `id`)

3. **When work is completed:** Add or update rows in `requirements-done.json`, trim `requirements-to-do.json`, and keep or drop the group folder per team preference (global done JSON remains canonical for shipped scope).

## Stories format

- **JSON:** `stories.json` in the group folder (see `_template/stories.example.json`) — preferred for agents and validation.
- **Markdown-only:** acceptable for early drafts; migrate to JSON when stabilizing.

Do **not** paste full story text into the global JSON files—only titles, ids, status, and `detailPath`.
