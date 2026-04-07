# Cursor HOW-TO

Work only in the **project root**. Defaults: **`global/global-mentorship.mdc`**. Enforcement: **`global/global-router.mdc`**.

One **keyword** per pipeline — start your message with **`KEYWORD:`** (include the colon) and run that pipeline from Phase 1:

| Keyword | Pipeline |
| :--- | :--- |
| **AUDIT:** | `pipelines/pipeline-audit.mdc` |
| **DEV:** | `pipelines/pipeline-tutor.mdc` |
| **THINKER:** | `pipelines/pipeline-thinker.mdc` |
| **QA:** | `pipelines/pipeline-qa.mdc` |
| **GENERAL:** | `pipelines/pipeline-general.mdc` |
| **IMPLEMENT:** | `pipelines/pipeline-dev.mdc` |

**AUDIT** — Inspect code, docs, or design; trace claims to sources; red-team; one structured, sourced report.

**DEV** — Mentor flow: teach, review, scaffold; no autonomous rewrite of project app code unless the user opts in.

**THINKER** — Analysis or planning (features, architecture, decisions); temp artifacts and validation; not a substitute for **IMPLEMENT:**.

**QA** — Tests and verification only; pipeline picks WRITE vs VERIFY from your wording; does not edit app source except as the pipeline allows.

**GENERAL** — Internal draft → validation → final answer; does not alone authorize editing application code (see mentorship).

**IMPLEMENT** — Autonomous task delivery: implement, test, document per pipeline; use when you want full repo work without tutor gates.

Otherwise **`@pipelines/<file>.mdc`**. **Keyword** overrides a conflicting `@`. If **`Task`** is unavailable, run validation phases **inline** (`[PHASE N: NAME]`).
