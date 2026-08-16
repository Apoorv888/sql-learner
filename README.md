# SQL Learner — Persistent Personal SQL Teacher

**SQL Learner** is a self-hosted, personal SQL learning platform powered by **DuckDB** and **Google Gemini** (`google-genai`). It is built to make you independently proficient at SQL through **Socratic reasoning**, **deterministic execution sandboxing**, and **persistent learner memory**.

---

## Key Features

1. **Deterministic Execution Sandbox (DuckDB)**:
   - Sandboxed execution isolated completely from application metadata.
   - Evaluates multi-case public & hidden baselines with order-invariance matching, column-order tolerance, float precision handling, and detailed row diff diagnostics.
2. **Socratic AI Tutor (Google GenAI SDK)**:
   - Built on the official `google-genai` library.
   - **Direct solutions locked by default**: The tutor guides you to discover fixes via relational execution order reasoning (`FROM` $\to$ `WHERE` $\to$ `GROUP BY` $\to$ `HAVING` $\to$ `SELECT`).
   - Progressive 3-Tier Clues: Tier 1 (Concept) $\to$ Tier 2 (Clause & Grain) $\to$ Tier 3 (Structural Clue).
   - Plain Hinglish / English error diagnostics and post-solve relational execution breakdowns.
   - **100% Offline Capable**: Built-in deterministic heuristics ensure full learning flow even without internet or an API key.
3. **Persistent Learner Memory & Session Resumption**:
   - Maintains mastery scoring across 8 curriculum levels.
   - Tracks repeated cognitive traps (`AGGREGATE_IN_WHERE`, `NULL_INEQUALITY`, `NON_AGGREGATE_IN_SELECT`, `JOIN_MISSING_ON`).
   - Resumes exact uncommitted draft queries and diagnostic states across sessions.
   - Auto-generates structured end-of-session summaries.
4. **Spaced Repetition & Recommendation Queue**:
   - Calculates revision intervals ($1 \to 3 \to 7 \to 14$ days) for weak or error-prone concepts.
   - Generates an explainable daily workout queue.
5. **Modern 3-Pane Developer Workbench**:
   - LeetCode-style layout with Problem & Schema Explorer | SQL Editor & Diff Output | Socratic AI Mentor.

---

## 8-Level Curriculum & 20 MVP Problems

| Level | Name | Concepts | MVP Problems |
|---|---|---|---|
| **Level 1** | Fundamentals | `SELECT`, `WHERE`, `ORDER BY`, `LIMIT`, `DISTINCT`, `IS NULL` | 5 Problems |
| **Level 2** | Aggregation | `COUNT`, `SUM`, `AVG`, `MIN`, `MAX`, `GROUP BY`, `HAVING` | 5 Problems |
| **Level 3** | Transformations | `CASE WHEN`, `COALESCE`, String & Date manipulation | 2 Problems |
| **Level 4** | Relational JOINs | `INNER JOIN`, `LEFT JOIN`, Self-joins, Anti-joins | 3 Problems |
| **Level 5** | Subqueries | Scalar subqueries, Correlated subqueries, `IN`/`EXISTS` | 2 Problems |
| **Level 6** | Common Table Expressions | Basic `WITH`, Chained CTEs, Multi-metric ratios | 2 Problems |
| **Level 7** | Window Functions | `OVER()`, `PARTITION BY`, `DENSE_RANK()`, Running Totals | 1 Problem |
| **Level 8** | Real-World Interviews | Multi-level timed technical interview challenges | Integrated |

---

## Quick Start & Setup

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure Environment (Optional for Gemini AI)
Copy `.env.example` to `.env`:
```bash
cp .env.example .env
```
Add your Google Gemini API key to `.env` (optional — core execution & built-in Socratic hints work 100% offline):
```env
GEMINI_API_KEY=your_actual_gemini_api_key
GEMINI_MODEL=gemini-2.5-flash
```

### 3. Run the Application
```bash
python app.py
```
Open your browser at **`http://127.0.0.1:5000`**.

### 4. Run Automated Tests
```bash
pytest -v
```

---

## Project Structure
```text
sql-learner/
├── app.py                      # Flask Application Entrypoint
├── config.py                   # Configuration & Environment Variables
├── requirements.txt            # Python Dependencies
├── pytest.ini                  # Pytest Configuration
├── data/
│   ├── sql_arena.duckdb        # Application Metadata & Learner Memory DB
│   └── datasets/               # Sandboxed SQL DDL & Seed Files (HR, Ecommerce, Banking, Streaming)
├── docs/                       # Specifications & SDLC Documentation
│   ├── REQUIREMENTS.md
│   ├── ARCHITECTURE.md
│   ├── DATABASE_DESIGN.md
│   ├── API_DESIGN.md
│   ├── AI_TUTOR_DESIGN.md
│   ├── TEST_PLAN.md
│   ├── TRACEABILITY.md
│   └── DEVELOPMENT_LOG.md
├── problems/
│   └── catalog.json            # 20 Curated Curriculum Problems
├── src/
│   ├── ai/                     # Gemini Client, Context Pruner, Pydantic Schemas, Socratic Prompts
│   ├── models/                 # Domain DTOs
│   ├── repositories/           # DuckDB Repositories & DDL Initializer
│   ├── routes/                 # Flask Blueprints (views, problems, sql, tutor, session, progress)
│   └── services/               # Execution Sandbox, Evaluation Engine, Learner Memory, SRS Recommender
├── static/                     # CSS (main, workbench, tutor, components) & JS Controllers
├── templates/                  # Server-rendered HTML Views (Dashboard, Workbench, Progress, History, Interview)
└── tests/                      # 27 Unit, Integration, and E2E Tests
```

---

## Verification & Quality
- **Automated Tests**: 27 unit, integration, and E2E tests passing.
- **Portability**: All data, caches, and configuration reside strictly within the project folder. Zero global dependencies.
