# Development Log — SQL Learner

## Milestone 0: Discovery, Architecture & Requirements Planning (2026-08-16)
- Initialized project git repository in `d:\Personal\SQL Learner`.
- Configured `.gitignore` and `.env.example`.
- Created SDLC architecture & specifications: `REQUIREMENTS.md`, `ARCHITECTURE.md`, `DATABASE_DESIGN.md`, `API_DESIGN.md`, `AI_TUTOR_DESIGN.md`, `TEST_PLAN.md`, `TRACEABILITY.md`.

---

## Milestone 1: Core Foundation, Persistence & Config Management
- Implemented `config.py` loading `.env` variables and defining sandbox limits.
- Built `src/repositories/db.py` managing `data/sql_arena.duckdb` and in-memory execution sandboxes.
- Built `src/repositories/schema_init.py` executing normalized DDL (16 tables) and seeding 8 curriculum levels and default learner state.
- Created base Flask application factory in `app.py` with structured logging and `/api/health` endpoint.

---

## Milestone 2: Sandboxed SQL Execution & Evaluation Engine
- Created 4 domain datasets in `data/datasets/`: `company_hr.sql`, `ecommerce.sql`, `streaming_app.sql`, `banking_ledger.sql`.
- Built `SQLExecutionService` in `src/services/sql_engine.py` providing isolated execution, query timeout protection, error parsing, and schema explorer previews.
- Built `EvaluationService` in `src/services/evaluation_engine.py` with deterministic multi-case evaluation, order invariance, column order tolerance, NULL equality, and row diff diagnostics.

---

## Milestone 3: Problem Engine & Curated 20-Problem Catalog
- Created `problems/catalog.json` with 20 curated problems across Levels 1 through 7 with sample datasets, hints, and learning objectives.
- Built `ProblemRepository` (`src/repositories/problem_repo.py`) and `ProblemService` (`src/services/problem_service.py`).
- Built Flask Blueprints `src/routes/problems_api.py` and `src/routes/sql_api.py`.

---

## Milestone 4: Persistent Learner Memory & Session Resumption
- Built `LearnerRepository` (`src/repositories/learner_repo.py`) and `LearnerMemoryService` (`src/services/learner_service.py`).
- Implemented mistake classification engine (`AGGREGATE_IN_WHERE`, `NULL_INEQUALITY`, `NON_AGGREGATE_IN_SELECT`, `JOIN_MISSING_ON`, `SYNTAX_ERROR`).
- Built `SessionRepository` (`src/repositories/session_repo.py`) and `SessionContinuityService` (`src/services/session_service.py`) supporting draft query auto-saving, event logging, session resumption, and structured end-of-session summaries.
- Built `src/routes/session_api.py` and `src/routes/progress_api.py`.

---

## Milestone 5: Socratic AI Tutor Engine (Google GenAI)
- Implemented Pydantic structured response schemas in `src/ai/schemas.py` (`HintResponse`, `ErrorExplanationResponse`, `DebugReasoningResponse`, `ConceptExplanationResponse`, `QueryReviewResponse`).
- Implemented `ContextBuilder` (`src/ai/context_builder.py`) for token-efficient pruning.
- Created `GeminiClient` (`src/ai/gemini_client.py`) wrapping official `google-genai` SDK with strict JSON contracts.
- Built `AITutorService` (`src/ai/tutor.py`) with progressive tiered hints (Tier 1: Concept $\to$ Tier 2: Clause $\to$ Tier 3: Structure), Hinglish diagnostics, post-solve execution breakdowns, and 100% offline fallback heuristics.
- Built `src/routes/tutor_api.py`.

---

## Milestone 6: Spaced Repetition (SRS) & Recommendation Engine
- Built `RecommendationService` (`src/services/recommendation_service.py`) generating explainable practice queues based on unfinished sessions, spaced repetition review intervals ($1 \to 3 \to 7 \to 14$ days), weak topics, and active mistake patterns.

---

## Milestone 7: Modern Dark-Mode Workbench & UI Experience
- Developed custom dark-mode CSS design system: `static/css/main.css`, `workbench.css`, `tutor.css`, `components.css`.
- Built 3-pane workbench (`templates/workbench.html`): Problem & Schema Explorer | SQL Editor & Tabbed Diff Results | Socratic AI Mentor.
- Developed client controllers: `static/js/workbench.js`, `tutor.js`, `dashboard.js`, `progress.js`, `history.js`, `app.js`.
- Built Dashboard (`templates/index.html`), Topic Mastery (`templates/progress.html`), Session Timeline (`templates/history.html`), and Mock Interview view (`templates/interview.html`).

---

## Milestone 8: Quality Assurance & Test Verification
- Executed 27 automated tests (`pytest -v`) covering:
  - Unit tests for DB DDL, SQL sandbox, Evaluation diffs, Mastery math, SRS recommender, AI Pydantic schemas.
  - Integration tests for problem lifecycle, submissions, session continuity, and AI tutor fallbacks.
  - E2E test verifying complete learner journey.
- Confirmed zero application files created outside project workspace.
