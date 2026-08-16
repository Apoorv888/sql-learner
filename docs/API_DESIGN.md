# REST API Specification — SQL Learner

## 1. Overview
The SQL Learner backend exposes a clean, typed RESTful JSON API organized under `/api/`. All endpoints return consistent JSON structures with standard HTTP status codes.

### Standard Response Envelope
```json
{
  "success": true,
  "data": { ... },
  "error": null,
  "timestamp": "2026-08-16T10:00:00Z"
}
```

### Standard Error Response
```json
{
  "success": false,
  "data": null,
  "error": {
    "code": "SYNTAX_ERROR",
    "message": "Binder Error: Referenced column 'salry' does not exist in table 'employees'",
    "details": {}
  },
  "timestamp": "2026-08-16T10:00:00Z"
}
```

---

## 2. API Endpoints

### 2.1 System & Health
- **`GET /api/health`**
  - Response: `{ "status": "healthy", "version": "1.0.0", "db": "connected" }`

### 2.2 Problems & Catalog
- **`GET /api/problems`**
  - Query params: `topic`, `difficulty`, `level`, `status`
  - Response: List of problem summaries with completion status, difficulty, topic badge.
- **`GET /api/problems/:id`**
  - Response: Detailed problem object, description markdown, learning objectives, dataset schema table previews, sample inputs, hints count, and user's saved draft query.
- **`GET /api/topics`**
  - Response: 8-level curriculum tree with subtopics and mastery progress.

### 2.3 SQL Execution & Evaluation
- **`POST /api/sql/execute`**
  - Body: `{ "problem_id": "prob_001", "query": "SELECT ... FROM ..." }`
  - Purpose: Ad-hoc query execution in playground / test mode without submitting for grading.
  - Response: Columns, row data array, execution time in ms, row count, DuckDB diagnostic info.
- **`POST /api/sql/submit`**
  - Body: `{ "problem_id": "prob_001", "session_id": "sess_123", "query": "SELECT ... FROM ..." }`
  - Purpose: Full evaluation against all test cases (public + hidden) and persistence to submissions.
  - Response: `passed` (boolean), test case breakdown, diff matrix (missing/extra rows), score update, mistake detection flag.

### 2.4 AI Tutor & Reasoning
- **`POST /api/tutor/hint`**
  - Body: `{ "problem_id": "prob_001", "session_id": "sess_123", "query": "...", "requested_level": 1 }`
  - Response: Structured hint message, concept tag, next available hint level, `reveals_solution: false`.
- **`POST /api/tutor/explain-error`**
  - Body: `{ "problem_id": "prob_001", "query": "...", "error_message": "..." }`
  - Response: Plain-language / Hinglish explanation of why DuckDB rejected the query and how to reason about fixing it.
- **`POST /api/tutor/debug`**
  - Body: `{ "problem_id": "prob_001", "query": "...", "diff_summary": "..." }`
  - Response: Socratic diagnostic questions guiding user to spot logic flaws (e.g. Cartesian products, group filter timing).
- **`POST /api/tutor/explain-concept`**
  - Body: `{ "topic_id": "level_2_aggregation", "concept": "HAVING vs WHERE" }`
  - Response: In-depth tutorial explanation with ASCII execution flow diagrams and key takeaways.
- **`POST /api/tutor/review-query`**
  - Body: `{ "problem_id": "prob_001", "query": "..." }`
  - Response: Critique on code readability, execution flow breakdown, alternative relational approaches.

### 2.5 Sessions & Continuity
- **`POST /api/sessions/start`**
  - Body: `{ "user_id": "default_user", "problem_id": "..." }`
  - Response: Session ID, start timestamp, restored draft state.
- **`GET /api/sessions/resume`**
  - Response: Active/last session details, unfinished problem ID, query draft, unresolved mistakes, next recommended step.
- **`POST /api/sessions/event`**
  - Body: `{ "session_id": "...", "event_type": "DRAFT_SAVE", "payload": { "query": "..." } }`
  - Response: `{ "saved": true }`
- **`POST /api/sessions/end`**
  - Body: `{ "session_id": "..." }`
  - Response: Structured session summary (topics covered, mastered concepts, weak spots, mistakes made, recommended practice queue).

### 2.6 Learner State & Analytics
- **`GET /api/progress`**
  - Response: Comprehensive learning score, streak days, solved problems by level, accuracy metrics, active mistake log, SRS review queue.
- **`GET /api/recommendations`**
  - Response: Prioritized list of next 3-5 problems tailored to current weaknesses and spaced repetition intervals.
- **`GET /api/history`**
  - Response: Chronological list of previous sessions and generated summary reports.
