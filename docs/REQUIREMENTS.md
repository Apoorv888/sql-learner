# Product Requirements Document (PRD) — SQL Learner

## 1. Product Overview & Goal

### 1.1 Mission Statement
**SQL Learner** is a persistent, personal AI-powered SQL learning platform designed to take a single developer from foundational SQL queries through complex aggregation, transformations, advanced multi-table joins, subqueries, CTEs, and window functions to real-world analytical mastery.

Unlike static question banks (e.g., standard LeetCode/HackerRank) or generic AI chat interfaces, SQL Learner operates as an **active, persistent private SQL tutor**. It maintains long-term memory across learning sessions, tracks specific conceptual weaknesses, detects repeated syntax/semantic mistakes, controls progressive hints through Socratic reasoning, and guarantees deterministic query evaluation via an isolated local execution engine.

### 1.2 Target Audience & Usage Model
- **Primary User**: Single learner (Self-hosted personal tool).
- **Deployment Model**: Local workstation execution (portably contained inside the project root).
- **Out of Scope**: Public SaaS features, user registration/passwords, multi-tenancy, billing/subscriptions, public social feeds, public leaderboards, enterprise permissions.

---

## 2. Core Learning Philosophy & Rules

### 2.1 Socratic & Reasoning-First Teaching
The AI tutor acts as a guide rather than a query solution generator.
```text
Question → Think → Attempt Query → Execute & Inspect Diff → Hint 1 (Guiding concept) → Hint 2 (Targeted clause clue) → Concept Breakdown → Retry → Solution (Only when explicitly unlocked/allowed)
```

### 2.2 Configurable Teaching Rules
- **Direct Solutions**: OFF by default. (AI must guide the user to discover syntax and logic fixes rather than writing the corrected SQL for them).
- **Progressive Hinting**: ON. Delivers exactly one incremental hint per request level.
- **Socratic Questioning**: ON. Asks probing questions regarding SQL execution order, row vs. group grain, NULL behavior, and join Cartesian effects.
- **Language Mode**: Hinglish / Simple English hybrid (accessible, relatable, intuitive conceptual analogies).
- **Execution Flow Explanations**: After successful submissions, the tutor explains the underlying relational execution pipeline (`FROM` → `ON` → `JOIN` → `WHERE` → `GROUP BY` → `HAVING` → `SELECT` → `DISTINCT` → `ORDER BY` → `LIMIT`).
- **Mistake Tracking**: Identifies recurring misconceptions (e.g., filtering aggregates in `WHERE`, non-aggregate columns in `GROUP BY` list, incorrect `JOIN` condition columns, window function framing errors).
- **Spaced Repetition & Revision**: Automatically schedules review of weak topics and recurring error patterns.

---

## 3. SQL Curriculum & Roadmap

The platform structures learning into 8 progressive levels with granular subtopics:

| Level | Name | Core Concepts Covered |
|---|---|---|
| **Level 1** | Fundamentals | `SELECT`, `WHERE`, `ORDER BY` (ASC/DESC default behavior), `LIMIT`/`OFFSET`, `DISTINCT`, Basic Operators (`BETWEEN`, `IN`, `LIKE`, `IS NULL`) |
| **Level 2** | Aggregation | `COUNT`, `SUM`, `AVG`, `MIN`, `MAX`, `GROUP BY`, `HAVING` vs `WHERE` execution phase, Aggregate Aliases, Multi-column Grouping |
| **Level 3** | Transformations & Logic | `CASE WHEN ... THEN ... ELSE END`, `COALESCE`, `NULLIF`, String manipulation (`CONCAT`, `SUBSTRING`, `LOWER`, `UPPER`), Date/Time operations |
| **Level 4** | Relational JOINs | `INNER JOIN`, `LEFT JOIN`, `RIGHT JOIN`, `FULL OUTER JOIN`, Multi-table joins, Self `JOIN`, Cartesian explosion reasoning, Non-equi joins |
| **Level 5** | Subqueries | Scalar subqueries, Subqueries in `WHERE` / `FROM`, `IN` vs `EXISTS`, Correlated subqueries, Set operations (`UNION`, `UNION ALL`, `INTERSECT`, `EXCEPT`) |
| **Level 6** | Common Table Expressions (CTEs) | Basic `WITH` clauses, Multiple chained CTEs, Modular query decomposition, Recursive CTEs (hierarchical data / sequences) |
| **Level 7** | Window Functions | `OVER ()`, `PARTITION BY`, `ORDER BY` within window frames, `ROW_NUMBER()`, `RANK()`, `DENSE_RANK()`, `LAG()`, `LEAD()`, `NTILE()`, Running Totals, Moving Averages |
| **Level 8** | Real-World / Interview SQL | E-commerce funnel analytics, Retention / Churn cohorts, Data engineering deduplication, Financial ledger balancing, Complex multi-metric reporting |

---

## 4. Functional Requirements

### 4.1 SQL Execution & Deterministic Evaluation (REQ-EXEC)
- **REQ-EXEC-01**: Execute user SQL queries against an isolated DuckDB instance populated with deterministic test data.
- **REQ-EXEC-02**: Enforce read-only / sandboxed execution to prevent accidental modification of application state.
- **REQ-EXEC-03**: Compare query output against expected baseline output across multiple test cases (public sample case + hidden test cases).
- **REQ-EXEC-04**: Evaluation engine must verify:
  - Row counts and column counts.
  - Value equivalence with type casting tolerance (e.g., float precision thresholds, date formatting equivalence).
  - Row order invariance unless the problem specification explicitly mandates `ORDER BY`.
  - Column order invariance or column name aliasing matching based on problem requirements.
  - Correct handling of `NULL` values.
- **REQ-EXEC-05**: Provide query execution metrics (execution time in milliseconds, row count returned, memory/scan indicators).

### 4.2 Problem System (REQ-PROB)
- **REQ-PROB-01**: Problems must include: ID, Slug, Title, Level, Topic, Subtopics, Difficulty (Easy, Medium, Hard), Problem Description, Schema Definition, Sample Table Previews, Learning Objective, Prerequisites, Expected Query / Seed Generator, and Hints Hierarchy.
- **REQ-PROB-02**: Initial question bank of 20 high-quality curated problems spanning Levels 1 to 7 with realistic datasets (Employees & Departments, E-commerce, Streaming, Banking).
- **REQ-PROB-03**: Problems support metadata flags (`order_matters`, `column_order_matters`, `require_distinct`).

### 4.3 Persistent Learner State & Memory (REQ-MEM)
- **REQ-MEM-01**: Persist single-user profile, settings (teaching style, language, solution revelation rules).
- **REQ-MEM-02**: Track topic-level mastery scores:
  $$\text{Mastery Score} = \left( \frac{\text{Successes}}{\text{Total Attempts}} \right) \times 0.6 + \left( 1 - \frac{\text{Hints Used}}{\text{Total Solved} \times 3} \right) \times 0.2 + (\text{Recency Factor}) \times 0.2$$
  Categorize into: *Mastered*, *Proficient*, *Weak*, *Critical Weakness*.
- **REQ-MEM-03**: Track recurring mistake log with status (`active`, `improving`, `fixed`), occurrence count, and query context snippets.
- **REQ-MEM-04**: Persist active problem context (current SQL code draft, error states, test case outputs, hint levels accessed).

### 4.4 Session Management & Continuity (REQ-SESS)
- **REQ-SESS-01**: Start, pause, resume, and close learning sessions.
- **REQ-SESS-02**: Resume from exact state on return (active problem, draft query, unresolved error, last hint received).
- **REQ-SESS-03**: Auto-generate a structured session summary upon closing a session (topics practiced, concepts mastered, weaknesses flagged, mistakes registered, next recommended actions).

### 4.5 AI Tutor Engine (REQ-TUTOR)
- **REQ-TUTOR-01**: Integrate with Google GenAI SDK (`google-genai`) using `GEMINI_API_KEY` from `.env`.
- **REQ-TUTOR-02**: Support dedicated pedagogical modes:
  - **Hint Mode**: Incremental level-based clues (conceptual clue → clause focus → syntax structure).
  - **Explain Error Mode**: Hinglish / plain English diagnostic of DuckDB syntax or semantic runtime errors.
  - **Debug Reasoning Mode**: Socratic Q&A to prompt the user to inspect intermediate relational states.
  - **Explain Concept Mode**: In-depth conceptual breakdown with ASCII execution visual diagrams.
  - **Review Query Mode**: Post-solve critique on elegance, efficiency, alternate formulations (e.g. `JOIN` vs `EXISTS`), and edge cases.
- **REQ-TUTOR-03**: Enforce structured JSON contracts with strict Pydantic parsing and graceful fallback for unformatted responses.
- **REQ-TUTOR-04**: Context pruning layer: Send only necessary schema, problem objective, user query, execution diff, and learner state.

### 4.6 Recommendation Engine & Spaced Repetition (REQ-REC)
- **REQ-REC-01**: Calculate next recommended problems dynamically based on:
  - Weakest topic score.
  - Unresolved recurring mistakes.
  - Spaced repetition intervals ($1 \to 3 \to 7 \to 14$ days) for failed or high-hint problems.
  - Unfinished problems from previous sessions.
- **REQ-REC-02**: Provide a "Daily Workout" / "Next Practice" queue on the dashboard.

### 4.7 Web Interface & User Experience (REQ-UI)
- **REQ-UI-01**: Dark-mode, modern developer aesthetic (LeetCode layout + SQL workbench + ChatGPT sidebar).
- **REQ-UI-02**: Split-pane layout: Problem description & schema on left; SQL editor & result tables on center/bottom; AI Tutor chat and diagnostic panel on right.
- **REQ-UI-03**: In-browser SQL editor with syntax highlighting, line numbers, autocomplete tokens, and keyboard shortcuts (`Ctrl+Enter` to Run, `Ctrl+Shift+Enter` to Submit).
- **REQ-UI-04**: Interactive Result Table with diff visualization (expected vs actual rows highlighted).
- **REQ-UI-05**: Progress dashboard with topic mastery radar/bars, mistake log, streak tracker, and session timeline.

---

## 5. Non-Functional Requirements

### 5.1 Portability & Zero External Infrastructure
- Entire application, database (`data/sql_arena.duckdb`), schemas, datasets, and logs must reside strictly within the project directory.
- No standalone PostgreSQL, MySQL, Redis, or Docker services required.

### 5.2 Security & Safety
- User SQL queries executed only on isolated ephemeral DuckDB tables or sandboxed connections.
- Server-side API key management via `.env` (never transmitted to browser client).
- No system/shell execution commands exposed via SQL engine.

### 5.3 Reliability & Graceful Degradation
- Deterministic SQL evaluation works 100% offline without Gemini API key.
- If Gemini API is unreachable or rate-limited, user receives informative fallback messages and can continue running SQL and verifying submissions normally.
