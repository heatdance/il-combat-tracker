# Known Issues (To-Do)

## 0. Global Directions (Current Priority)

- **Stabilize E2E Tests**: Address flakiness in Playwright/WebSocket sync to ensure reliable CI/CD.
- **Selector Hardening**: Replace brittle CSS/ID selectors with `data-testid` for robust automation.

## 1. Defects & Risks (Identified during E2E Baseline)

- [ ] **E2E Test Flakiness (False Positives/Negatives):** E2E tests (`test_battle_lifecycle.py`, `test_board_geometry.py`) occasionally fail to detect background and creature tokens (`#board-background`, `.board-token`) even when they are visually present in the UI. This is likely due to race conditions in WebSocket sync or Playwright's `wait_for_selector` timing out before the DOM fully updates.

## 2. Recommendations for Testability

- [ ] **E2E-2 Background Creation Hardening:** Update `test_board_geometry.py` to include a full UI-driven background creation flow instead of relying on DB seeding, to catch regression in asset management.
- [ ] **E2E-2 Missing Selectors:** Add `data-testid="gm-battle-board"` and `data-testid="board-background"` to `dashboard.html` to replace brittle ID/class selectors in tests.
