CURSOR HOW-TO (humans only)

Work from the repository root. Commands and contracts: **`AGENTS.md`**. This file is the **`.cursor/`** layout + keyword list; **map and how to run** live in **`global-router.mdc`** (always applied).


WHAT IS .cursor/

  .cursor/HOW-TO.md          this file
  .cursor/rules/global/      global-*.mdc (router, bootstrap, harness, handoff)
  .cursor/rules/pipelines/   pipeline-intel.mdc (SPEC AUDIT THINK) · pipeline-tutor.mdc (TEACH) · pipeline-dev.mdc (DEV)
  .cursor/context/           harness-map, authority-tiers, agent-skills-map
  .cursor/skills/            optional SKILL.md
  .cursor/temp/              scratch; session handoff


KEYWORDS

**SPEC:** · **AUDIT:** · **THINK:** · **TEACH:** · **DEV:** — one keyword at message start (with colon). Routing and execution: **`.cursor/rules/global/global-router.mdc`**.

| Keyword | Playbook |
|--------|----------|
| SPEC / AUDIT / THINK | `pipeline-intel.mdc` |
| TEACH | `pipeline-tutor.mdc` |
| DEV | `pipeline-dev.mdc` |

If **`Task`** is unavailable, run the pipeline phase **inline** and label **`[PHASE N: NAME]`** (or the label style the playbook uses).


COPYING THIS HARNESS

Reuse layout + router pattern; rewrite playbook bodies and **AGENTS.md** per repo.
