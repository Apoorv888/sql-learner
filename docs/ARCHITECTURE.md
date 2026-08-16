# System Architecture & Technical Specification

## 1. Architectural Overview

**SQL Learner** is architected as a modular, lightweight Python-based application using **Flask** and **DuckDB** paired with a responsive modern Single-Page/Multi-View client interface. The system strictly separates the **Application State Database** from the **Problem Execution Sandbox Database**, ensuring data integrity, sandboxing, and performance.

```mermaid
graph TD
    subgraph Client ["Browser Client (HTML5 / Vanilla CSS / Modern JS)"]
        UI_Dash["Dashboard View"]
        UI_Solve["Solve & Practice Workbench"]
        UI_Tutor["AI Tutor Panel"]
        UI_Prog["Progress & Analytics View"]
        UI_Hist["Session History View"]
    end

    subgraph Server ["Flask Backend Server (src/)"]
        subgraph Routes ["API / Routing Layer"]
            R_Prob["/api/problems"]
            R_Exec["/api/sql/execute & submit"]
            R_Tutor["/api/tutor/*"]
            R_Sess["/api/sessions/*"]
            R_Prog["/api/progress & analytics"]
        end

        subgraph CoreServices ["Application Service Layer"]
            S_Exec["SQLExecutionService (Sandbox)"]
            S_Eval["EvaluationService (Diff Engine)"]
            S_Learn["LearnerMemoryService"]
            S_Sess["SessionContinuityService"]
            S_Rec["RecommendationService (SRS)"]
            S_AI["AITutorService"]
        end

        subgraph AIIntegration ["AI Subsystem (src/ai)"]
            AI_Client["GeminiClient (google-genai)"]
            AI_Prompt["PromptRegistry"]
            AI_Context["ContextPruner"]
            AI_Parser["StructuredResponseParser"]
        end

        subgraph StorageLayer ["Persistence Layer"]
            Repo_App["DuckDB App Repository"]
            Repo_Seed["Dataset & Seed Loader"]
        end
    end

    subgraph Databases ["Local Embedded Storage (data/)"]
        DB_App[("App DB: sql_arena.duckdb")]
        DB_Sandbox[("Isolated Problem DB / Memory Sandbox")]
    end

    subgraph External ["External Services"]
        GeminiAPI["Google Gemini API (Gemini 2.5/Flash)"]
    end

    %% Connections
    Client -->|REST JSON API| Routes
    Routes --> CoreServices
    S_AI --> AIIntegration
    AI_Client -->|HTTPS / GenAI SDK| GeminiAPI

    CoreServices --> StorageLayer
    S_Exec --> DB_Sandbox
    S_Eval --> S_Exec
    Repo_App --> DB_App
    Repo_Seed --> DB_Sandbox
```

---

## 2. Technology Stack Selection & Rationale

| Component | Choice | Version / Library | Rationale |
|---|---|---|---|
| **Backend Runtime** | Python | 3.11+ | Native environment version; robust data science, DB, and AI SDK support. |
| **Web Framework** | Flask | 3.0+ | Lightweight, zero-bloat, modular blueprint routing, fast startup. |
| **Data Validation** | Pydantic | 2.6+ | Type-safe DTOs, request/response validation, robust AI JSON schema parsing. |
| **Primary App Database** | DuckDB | 1.1+ | Embedded OLAP SQL database; zero-admin single-file storage (`data/sql_arena.duckdb`). |
| **SQL Sandbox Engine** | DuckDB in-memory / separate file | 1.1+ | Lightning-fast relational query execution, SQL-standard compliance, isolated runtime. |
| **AI LLM SDK** | `google-genai` | Current Official SDK | Official Google GenAI Python library; supports structured outputs and system prompts. |
| **Frontend Framework** | Vanilla HTML5 / Modern CSS / Vanilla ES6+ | Modern Browser Standards | Rich dark-mode aesthetics, zero npm build step required, immediate local portability. |
| **Editor Component** | CodeMirror / Monaco lightweight bundle | Web standards | Syntax highlighting for SQL, auto-indent, keyboard shortcuts. |
| **Testing** | `pytest` + `requests` | Standard pytest | Complete unit, integration, and contract test automation. |

---

## 3. Directory & Module Structure

```text
d:\Personal\SQL Learner\
├── app.py                     # Application entry point & factory
├── config.py                  # Environment, paths, and settings configuration
├── requirements.txt           # Python dependency specifications
├── .env.example               # Template environment variables
├── .env                       # Local secrets (ignored in git)
├── .gitignore                 # Git ignore rules
├── README.md                  # Setup & usage documentation
│
├── data/
│   ├── sql_arena.duckdb       # Application persistent database (users, sessions, state)
│   └── datasets/              # SQL seed scripts and dataset schemas
│       ├── company_hr.sql
│       ├── ecommerce.sql
│       ├── streaming_app.sql
│       └── banking_ledger.sql
│
├── docs/                      # Architectural and specification documents
│   ├── REQUIREMENTS.md
│   ├── ARCHITECTURE.md
│   ├── DATABASE_DESIGN.md
│   ├── API_DESIGN.md
│   ├── AI_TUTOR_DESIGN.md
│   ├── TEST_PLAN.md
│   ├── TRACEABILITY.md
│   └── DEVELOPMENT_LOG.md
│
├── problems/                  # Curated problem catalog (YAML / JSON metadata)
│   ├── catalog.json           # Catalog manifest
│   ├── level_1_fundamentals/
│   ├── level_2_aggregation/
│   ├── level_3_transformations/
│   ├── level_4_joins/
│   ├── level_5_subqueries/
│   ├── level_6_cte/
│   └── level_7_window_functions/
│
├── src/
│   ├── __init__.py
│   ├── routes/                # Flask Blueprints
│   │   ├── __init__.py
│   │   ├── views.py           # Web page UI routes
│   │   ├── problems_api.py    # Problem retrieval & listing
│   │   ├── sql_api.py         # Execute & Submit endpoints
│   │   ├── tutor_api.py       # AI hints, debugging, concept explanation
│   │   ├── session_api.py     # Session lifecycle & resume
│   │   └── progress_api.py    # Learning stats & recommendations
│   │
│   ├── services/              # Business logic layer
│   │   ├── problem_service.py
│   │   ├── sql_engine.py      # Sandboxed DuckDB runner
│   │   ├── evaluation_engine.py # Deterministic result diffing & grading
│   │   ├── learner_service.py # Mastery scoring, mistake tracking
│   │   ├── session_service.py # Session state & continuity
│   │   └── recommendation_service.py # Spaced repetition & next problem selection
│   │
│   ├── ai/                    # Gemini AI subsystem
│   │   ├── __init__.py
│   │   ├── gemini_client.py   # google-genai wrapper
│   │   ├── context_builder.py # Context pruning & prompt token optimization
│   │   ├── prompt_templates.py# Pedagogical & Socratic prompts
│   │   └── schemas.py         # Pydantic response models
│   │
│   ├── repositories/          # Database access abstractions
│   │   ├── __init__.py
│   │   ├── db.py              # DuckDB connection manager
│   │   ├── schema_init.py     # DDL initialization & migrations
│   │   ├── problem_repo.py
│   │   ├── learner_repo.py
│   │   └── session_repo.py
│   │
│   └── models/                # Domain models & Pydantic DTOs
│       ├── __init__.py
│       ├── problem.py
│       ├── submission.py
│       ├── learner.py
│       └── session.py
│
├── static/                    # Frontend assets
│   ├── css/
│   │   ├── main.css           # Global theme, layout, variables, typography
│   │   ├── workbench.css      # LeetCode-style 3-pane IDE layout
│   │   ├── components.css     # Tables, badges, modals, charts
│   │   └── tutor.css          # AI chat panel & message bubbles
│   ├── js/
│   │   ├── app.js             # Router & core app coordinator
│   │   ├── editor.js          # SQL editor & shortcuts controller
│   │   ├── workbench.js       # Execution & submission flow
│   │   ├── tutor.js           # AI interaction client
│   │   └── dashboard.js       # Progress charts & session summary widgets
│   └── vendor/                # Lightweight local JS libraries (e.g. Prism / CodeMirror)
│
├── templates/                 # Server-rendered HTML shells
│   ├── base.html
│   ├── index.html             # Dashboard
│   ├── workbench.html         # Practice & Solve view
│   ├── progress.html          # Mastery & Mistake analytics
│   ├── history.html           # Session timeline
│   └── interview.html         # Mock interview mode
│
└── tests/                     # Test suite
    ├── conftest.py            # Fixtures (in-memory DBs, test problems, mocked Gemini)
    ├── unit/
    │   ├── test_sql_engine.py
    │   ├── test_evaluation_engine.py
    │   ├── test_learner_scoring.py
    │   ├── test_recommendation.py
    │   └── test_ai_schemas.py
    ├── integration/
    │   ├── test_problem_workflow.py
    │   ├── test_session_continuity.py
    │   └── test_api_routes.py
    └── e2e/
        └── test_browser_flow.py
```

---

## 4. Subsystem Design & Key Workflows

### 4.1 SQL Execution Sandbox & Isolation Architecture
To guarantee absolute safety and avoid mutating application metadata:
1. **Application Connection**: Reads and writes to `data/sql_arena.duckdb` using explicit connection handlers.
2. **Sandbox Execution Connection**: When a user executes SQL:
   - An ephemeral DuckDB in-memory or detached database is loaded with the problem's dataset seed SQL.
   - The user query is executed with read constraints.
   - Query execution has a strict timeout (e.g., 3.0 seconds) and memory limit to prevent infinite Cartesian loops or memory leaks.
   - Results are converted to serializable tabular JSON (columns, types, row tuples, row count, execution time).

### 4.2 Deterministic Query Evaluation Workflow
```text
User Submission (SQL)
    │
    ▼
[SQLExecutionService] ──────────► Executes against Test Dataset A (Sample)
    │                              │
    │                              ▼
    │                           Actual Result A
    │                              │
    │                              ▼
    ├─────────────────────────► [EvaluationService] ◄── Expected Baseline Result A
    │                              │
    ▼                              ▼
Executes against Hidden Dataset B  PASS / FAIL + Diff Matrix (Missing rows, Extra rows, Value mismatch)
    │                              │
    ▼                              ▼
Actual Result B ──────────────► [EvaluationService] ◄── Expected Baseline Result B
                                   │
                                   ▼
                            Final Evaluation Result
                                   │
                    ┌──────────────┴──────────────┐
                    ▼                             ▼
                 [PASS]                        [FAIL]
             Update Mastery ↑             Log Mistake Type
             Update Streak                Trigger Hint Availability
             Review Available             Recommend Diagnostic
```

### 4.3 Learner State & Continuous Memory Model
- **Continuous Topic Score**: Calculated dynamically per topic:
  - Total attempts vs. clean first-try passes.
  - Frequency of hint usage (Hint level 1, 2, 3).
  - Time elapsed since last successful solve.
- **Mistake Engine**:
  - Classifies errors into structural categories:
    - `AGG_IN_WHERE`: Used aggregate function in `WHERE` instead of `HAVING`.
    - `NON_AGG_SELECT`: Selected column not present in `GROUP BY` without aggregation.
    - `NULL_INEQUALITY`: Compared `NULL` with `= NULL` instead of `IS NULL`.
    - `JOIN_CARTESIAN`: Missing or misaligned join condition.
    - `WINDOW_ORDER_MISSING`: Used ranking function without explicit window `ORDER BY`.
    - `SYNTAX_ERROR`: General SQL parse failure.
- **Session Continuity Protocol**:
  - Every meaningful event (`SELECT_PROBLEM`, `RUN_QUERY`, `SUBMIT_QUERY`, `REQUEST_HINT`, `EXPLAIN_ERROR`) writes a `session_event` row.
  - When re-opening the application, `SessionContinuityService.get_resume_state()` retrieves the most recent active session, restoring the exact problem ID, query text draft, error state, and hint level.

### 4.4 AI Subsystem & Prompt Architecture
The AI layer uses Google GenAI SDK (`google-genai`) with structured JSON schema outputs:
- **Context Pruning**: Never feeds raw historical database records to the model. Constructs a minimal targeted payload:
  1. Current problem statement and learning objective.
  2. Dataset schema and preview (column names and sample values).
  3. User's query draft.
  4. Execution outcome (DuckDB error message OR result diff against expected).
  5. Active hint level (0, 1, 2).
  6. Learner's known mistakes in this topic.
- **Pedagogical Safeguard**: Strict system instruction disallowing direct code output unless mode is explicitly `solution_reveal` (which is locked by default).
- **Graceful Fallback**: If Gemini returns invalid JSON, the parser sanitizes the response or falls back to standard text rendering without crashing the application.
