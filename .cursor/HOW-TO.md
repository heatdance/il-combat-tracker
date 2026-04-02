# Cursor HOW-TO: Agents & Keywords

This workspace uses a structured system of **Personas** (Rules) and **Pipelines** (Skills) to handle development tasks.

## 1. Quick Invocation Keywords

Start your message with one of these keywords to trigger the corresponding agent and its mandatory pipeline.

| Keyword | Agent Persona | Primary Task |
| :--- | :--- | :--- |
| **ANALYST:** | `persona-analyst` | Requirements, User Stories, Data Modeling |
| **DESIGNER:** | `persona-designer` | UI/UX Review, Design-to-Code Audit |
| **AUDIT:** | `persona-analyst` | Deep consistency check of requirements vs. code |
| **DEV:** | `persona-tutor` | Mentorship, Code Review (Teaches, doesn't just code) |
| **SENIOR:** | `persona-architect` | High-stakes refactoring, debugging (Scientific Method) |
| **TEST-PLAN:** | `persona-qa` | **(New)** 12-step Coverage Matrix generation |
| **TEST-RUN:** | `persona-qa` | Implementation of pytest/Playwright automation |

## 2. Folder Structure

- **`.cursor/rules/`**: Defines **Who** the agent is.
    - `global/`: Global rules (Mentorship defaults, Router).
    - `persona/`: Specific agent roles (Analyst, QA, Architect).
    - `domain/`: Game-specific rules (Mork Borg).
- **`.cursor/skills/`**: Defines **How** the agent works.
    - `audit/`: Alignment and consistency checks.
    - `development/`: Tutoring and Scientific Method pipelines.
    - `qa/`: Coverage matrix and automation pipelines.

## 3. Core Constraints

- **Target Directory**: All development MUST happen within the root directory.
- **Mentorship Mode**: By default, agents teach and review. Use **"implement this"** or **"write code for me"** to opt-in to direct implementation.
- **Subprocesses**: The `TEST:` keyword triggers an autonomous 4-phase subprocess workflow.
