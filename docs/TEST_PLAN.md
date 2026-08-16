# Test Plan & Verification Strategy — SQL Learner

## 1. Overview & Quality Objectives

The test strategy for **SQL Learner** ensures deterministic correctness of SQL execution, query evaluation, learner memory tracking, session continuity, and AI interaction.

Quality Objectives:
1. **Zero False Positives / False Negatives**: Correct SQL must always pass; incorrect or incomplete SQL must deterministically fail with an actionable diff.
2. **Isolation Guarantee**: User SQL cannot modify or corrupt application data or leak state across problem attempts.
3. **Session Resiliency**: Interrupting a session, refreshing the browser, or rebooting the server must never lose draft queries, hint history, or mastery progress.
4. **Offline Viability**: Core execution, evaluation, and curriculum navigation work seamlessly without external internet or AI availability.

---

## 2. Test Pyramid & Automation Levels

```text
        ▲
       / \
      /   \      E2E / Browser Tests (Browser Subagent / Playwright / Selenium)
     / E2E \     - Verify full interactive workbench, execution, diff rendering, AI chat
    /───────\
   /         \   Integration Tests (Flask test client + Test DuckDB)
  /Integratn  \  - Problem lifecycle, submission grading, session summaries, API contracts
 /─────────────\
/  Unit Tests   \ Unit Tests (pytest)
───────────────── - SQL Sandbox, Diff algorithm, Mastery math, SRS scheduler, Pydantic schemas
```

---

## 3. Test Suites Breakdown

### 3.1 Unit Testing (`tests/unit/`)
| Test Module | Coverage Scope | Key Assertions |
|---|---|---|
| `test_sql_engine.py` | `SQLExecutionService` | Safe execution, syntax error extraction, timeout cutoff, read-only guarantees, tabular data serialization. |
| `test_evaluation_engine.py` | `EvaluationService` | Exact matches, row order tolerance (when `order_matters=False`), column order tolerance, `NULL` equality, floating-point precision comparisons, diff generator. |
| `test_learner_scoring.py` | `LearnerMemoryService` | Topic mastery math, streak calculations, mistake categorization and frequency counters, score updates. |
| `test_recommendation.py` | `RecommendationService` | Weakness detection, spaced repetition interval progression ($1 \to 3 \to 7 \to 14$ days), problem queue generation. |
| `test_ai_schemas.py` | `src/ai/schemas.py` | Pydantic JSON parsing, fallback extraction from raw markdown code blocks, validation error resilience. |

### 3.2 Integration Testing (`tests/integration/`)
| Test Module | Coverage Scope | Key Assertions |
|---|---|---|
| `test_problem_workflow.py` | End-to-End Problem Cycle | Load problem $\to$ execute query $\to$ submit solution $\to$ grade against test cases $\to$ update learner state $\to$ assert database records. |
| `test_session_continuity.py` | Session Lifecycle | Start session $\to$ record events $\to$ pause $\to$ resume session (assert exact draft query & state restored) $\to$ close session (assert summary generated). |
| `test_api_routes.py` | Flask API Endpoints | HTTP status codes, JSON response envelope schema, error response structure for `/api/*`. |
| `test_ai_tutor_mocked.py` | AI Tutor Flow (Mocked) | Hint progression (Level 1 $\to$ 2 $\to$ 3), error explanation formatting, query review pipeline with mocked GenAI client. |

### 3.3 Browser & End-to-End Verification (`tests/e2e/` & Browser Verification)
1. **Workbench Flow**:
   - Navigate to Dashboard $\to$ select a problem.
   - Enter invalid SQL $\to$ Click "Run" $\to$ Verify error message panel.
   - Click "Ask AI to Explain Error" $\to$ Verify Hinglish diagnostic response.
   - Request Hint 1 $\to$ Verify incremental clue display.
   - Enter correct SQL $\to$ Click "Submit" $\to$ Verify success celebration, diff check, and updated mastery.
2. **Session Continuity Flow**:
   - Type unsubmitted query $\to$ Navigate away $\to$ Return to app $\to$ Click "Resume Session" $\to$ Verify editor restores draft query and context.
3. **Session End Flow**:
   - Click "End Session" $\to$ Verify structured summary modal showing mastered concepts, weak points, and next practice queue.

---

## 4. Test Execution Commands

```bash
# Run complete test suite
pytest -v

# Run unit tests only
pytest tests/unit -v

# Run integration tests only
pytest tests/integration -v

# Run with coverage report
pytest --cov=src tests/
```
