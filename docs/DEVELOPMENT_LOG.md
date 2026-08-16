# Development Log — SQL Learner

## Milestone 0: Discovery, Architecture & Requirements Planning (2026-08-16)

### Key Actions & Discoveries:
1. **Environment Discovery**:
   - Workspace root: `d:\Personal\SQL Learner`.
   - Host OS: Windows.
   - Python: 3.11.5 with pip 23.2.1.
   - Node: v24.15.0.
   - Git: 2.54.0.windows.1 initialized in project root.
   - Workspace was clean and empty.
2. **Architecture & Design Artifacts Produced**:
   - Created [REQUIREMENTS.md](file:///d:/Personal/SQL%20Learner/docs/REQUIREMENTS.md) with learning philosophy, 8-level roadmap, and functional specs.
   - Created [ARCHITECTURE.md](file:///d:/Personal/SQL%20Learner/docs/ARCHITECTURE.md) defining modular monolith with Flask + DuckDB + Google GenAI SDK.
   - Created [DATABASE_DESIGN.md](file:///d:/Personal/SQL%20Learner/docs/DATABASE_DESIGN.md) specifying normalized schema for `data/sql_arena.duckdb` and isolated sandbox execution model.
   - Created [API_DESIGN.md](file:///d:/Personal/SQL%20Learner/docs/API_DESIGN.md) defining RESTful JSON endpoints.
   - Created [AI_TUTOR_DESIGN.md](file:///d:/Personal/SQL%20Learner/docs/AI_TUTOR_DESIGN.md) defining Socratic prompts, Hinglish diagnostics, and Pydantic response schemas.
   - Created [TEST_PLAN.md](file:///d:/Personal/SQL%20Learner/docs/TEST_PLAN.md) detailing unit, integration, and browser verification strategy.
   - Created [TRACEABILITY.md](file:///d:/Personal/SQL%20Learner/docs/TRACEABILITY.md) linking requirements to design, code, and test cases.
   - Created `.gitignore` ignoring secrets (`.env`), Python caches, and runtime database WAL files.

### Architectural Decisions:
- **Decision 1**: Enforce strict separation between Application Metadata DB (`data/sql_arena.duckdb`) and Problem Execution Sandboxes (isolated in-memory or ephemeral DuckDB instances) to prevent state corruption.
- **Decision 2**: Keep the entire application strictly self-contained within the project root directory for 100% portability.
- **Decision 3**: Standardize AI integration on the official `google-genai` SDK with Pydantic JSON contracts and graceful offline fallback.
