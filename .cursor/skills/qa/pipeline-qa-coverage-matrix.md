# Tester Coverage Pipeline (SKILL.md)

A strict, 12-step pipeline for generating a comprehensive Testing Matrix (`COVERAGE.md`) before implementing tests. This skill is optimized for autonomous subprocess execution with mandatory artifact-driven handoffs and internal validation.

## Phase 1: Discovery & RDF Mapping (Subprocess: `discovery-agent`)
**MANDATORY ARTIFACT:** `docs/testing/temp_rdf_map.md`

1. **Discovery**: Read `docs/context/`, `docs/requirements-done.md`, and `docs/design/v2/`.
2. **RDF Mapping (Requirement-Design-File)**: Create a traceability table mapping:
   - `Requirement ID` (e.g., `F1.2`)
   - `Design File` (e.g., `v2/battle_board_gm.html`)
   - `Implementation File` (e.g., `app/routes_gm.py`)
   - `Functional Intent` (e.g., "GM-led initiative roll")
3. **Internal Review**: Verify the RDF map covers all requirements from A to M and O.
4. **Trigger**: Launch the next phase autonomously once the artifact is written.

## Phase 2: Checklist Generation (Subprocess: `checklist-agent`)
**MANDATORY INPUT:** `docs/testing/temp_rdf_map.md`
**MANDATORY ARTIFACT:** `docs/testing/temp_checklist_draft.md`

5. **Input Validation**: Read the RDF map and verify it contains all required mappings.
6. **Checklist Expansion**: For every entry in the RDF map, generate at least one Positive and one Negative test case.
7. **Edge Case Injection**: Inject specific cases for:
    - **Persistence**: State survival across server restarts (Requirement O1/O7).
    - **Dice Logic**: NdE combinations and 1d6 initiative (both sides winning).
    - **Spectator Flows**: Forced (4-player limit) vs. Choice (HP < 0) spectating.
    - **Load**: Basic concurrency for up to 10 users.
8. **Trigger**: Launch the next phase autonomously once the artifact is written.

## Phase 3: Audit & Hardening (Subprocess: `audit-agent`)
**MANDATORY INPUT:** `docs/testing/temp_checklist_draft.md`
**MANDATORY ARTIFACT:** `docs/testing/temp_checklist_audited.md`

9. **Traceability Audit**: Cross-reference the draft against the RDF map. Flag any requirement without a corresponding test case.
10. **Transcript Mining**: Search past agent transcripts for "Pivots" or "Bugs" (e.g., initiative winner round increment bug) and add regression cases.
11. **Hallucination Check**: Verify all test cases correspond to actual requirements/design.
12. **Trigger**: Launch the final delivery phase autonomously.

## Phase 4: Delivery (Subprocess: `delivery-agent`)
**MANDATORY INPUT:** `docs/testing/temp_checklist_audited.md`

13. **Finalize COVERAGE.md**: Format the audited checklist into the final `docs/testing/COVERAGE.md`.
14. **Final Review**: Perform a final sanity check of the document structure.
15. **Cleanup**: Delete all `temp_*` artifacts in `docs/testing/`.

## Mandatory Constraints
- **Autonomous Subprocesses**: Each Phase MUST be triggered as a separate subprocess. The agent MUST NOT wait for user input between phases.
- **Artifact-Driven Handoffs**: Each subprocess MUST start by reading the artifact from the previous phase and validating it.
- **Clean DB**: Assume a clean database for E2E tests, except for the explicit "Persistence" test case.
- **Player Limit**: Verify flows for a 4-player limit (restored from the testing limit of 2).
- **No Implementation**: This skill ONLY generates the documentation. It does NOT write pytest or Playwright code.
