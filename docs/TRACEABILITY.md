# Requirements Traceability Matrix (RTM) — SQL Learner

| Req ID | Requirement Description | Design Component | Implementation Target | Test Suite | Verification Method | Status |
|---|---|---|---|---|---|---|
| **REQ-EXEC-01** | Isolated DuckDB execution sandbox | `SQLExecutionService` | `src/services/sql_engine.py` | `tests/unit/test_sql_engine.py` | Unit & API tests | Planned |
| **REQ-EXEC-02** | Read-only sandbox & timeout safety | `SQLExecutionService` | `src/services/sql_engine.py` | `tests/unit/test_sql_engine.py` | Unit test | Planned |
| **REQ-EXEC-03** | Multi-test-case deterministic evaluation | `EvaluationService` | `src/services/evaluation_engine.py` | `tests/unit/test_evaluation_engine.py` | Unit & Integration | Planned |
| **REQ-EXEC-04** | Row/Col order invariance & NULL tolerance | `EvaluationService` | `src/services/evaluation_engine.py` | `tests/unit/test_evaluation_engine.py` | Unit test | Planned |
| **REQ-PROB-01** | Problem metadata model & curriculum | `ProblemService` | `src/services/problem_service.py` | `tests/unit/test_problem_service.py` | Integration test | Planned |
| **REQ-PROB-02** | 20 curated multi-level MVP problems | `ProblemCatalog` | `problems/catalog.json` | `tests/integration/test_problem_workflow.py` | Data integrity check | Planned |
| **REQ-MEM-01** | Persistent single-user profile & settings | `LearnerMemoryService` | `src/repositories/learner_repo.py` | `tests/integration/test_session_continuity.py` | DB persistence | Planned |
| **REQ-MEM-02** | Topic mastery calculation & categorizer | `LearnerMemoryService` | `src/services/learner_service.py` | `tests/unit/test_learner_scoring.py` | Unit test | Planned |
| **REQ-MEM-03** | Recurring mistake tracking & categorization | `LearnerMemoryService` | `src/services/learner_service.py` | `tests/unit/test_learner_scoring.py` | Unit & Integration | Planned |
| **REQ-SESS-01** | Learning session lifecycle management | `SessionService` | `src/services/session_service.py` | `tests/integration/test_session_continuity.py` | Integration test | Planned |
| **REQ-SESS-02** | Exact state session resumption | `SessionService` | `src/services/session_service.py` | `tests/integration/test_session_continuity.py` | Browser E2E | Planned |
| **REQ-SESS-03** | Structured session summary on close | `SessionService` + `AITutor` | `src/services/session_service.py` | `tests/integration/test_session_continuity.py` | Browser & API | Planned |
| **REQ-TUTOR-01**| Google GenAI SDK integration (`google-genai`)| `GeminiClient` | `src/ai/gemini_client.py` | `tests/integration/test_ai_tutor_mocked.py`| Contract test | Planned |
| **REQ-TUTOR-02**| Progressive hints, Socratic debugging, Hinglish | `AITutorService` | `src/ai/tutor.py` | `tests/integration/test_ai_tutor_mocked.py`| API & Browser | Planned |
| **REQ-TUTOR-03**| Structured JSON Pydantic contracts | `AIParser` | `src/ai/schemas.py` | `tests/unit/test_ai_schemas.py` | Unit test | Planned |
| **REQ-TUTOR-04**| Context pruner & minimal payload builder | `ContextBuilder` | `src/ai/context_builder.py` | `tests/unit/test_ai_schemas.py` | Unit test | Planned |
| **REQ-REC-01**  | Spaced repetition (SRS) and weakness queue | `RecommendationService` | `src/services/recommendation_service.py`| `tests/unit/test_recommendation.py` | Unit test | Planned |
| **REQ-UI-01**   | Dark-mode modern 3-pane workbench UI | Web Views | `templates/workbench.html`, `static/css/` | Browser E2E | Browser verification | Planned |
| **REQ-UI-02**   | SQL editor with shortcuts & syntax highlighting | Editor Controller | `static/js/editor.js` | Browser E2E | Browser verification | Planned |
| **REQ-UI-03**   | Tabular result view & diff visualizer | Diff Component | `static/js/workbench.js` | Browser E2E | Browser verification | Planned |
| **REQ-UI-04**   | Progress dashboard & mastery visualization | Dashboard View | `templates/index.html`, `static/js/dashboard.js`| Browser E2E | Browser verification | Planned |
