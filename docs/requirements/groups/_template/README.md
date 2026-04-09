# Group template — `<groupId>`

Replace `<groupId>` with your id (e.g. `SG-9`). Copy this folder to `docs/requirements/groups/<groupId>/`.

## Link back to global plan

- **To-do row:** `docs/requirements-to-do.json` → item with `"id": "<groupId>"`
- **Done row (when shipped):** `docs/requirements-done.json` → item with `"id": "<groupId>"`

## Contents

| File | Purpose |
|------|---------|
| `README.md` | Human summary, scope, links to global JSON |
| `stories.json` | Machine-readable stories (optional until ready) |

After implementation, **fixate** links: global JSON `detailPath` must point here; this README must cite the global `id`.
