# Database Design Document — SQL Learner

## 1. Database Architecture & Storage Strategy

SQL Learner employs an embedded local storage architecture powered by **DuckDB**. To guarantee performance, data safety, and sandboxing, storage is bifurcated into two separate scopes:

1. **Application State Database (`data/sql_arena.duckdb`)**:
   - Stores user profiles, settings, topic definitions, problem metadata, test case baseline hashes, submissions, evaluation results, session events, learner mastery metrics, and mistake logs.
   - Initialized and migrated via automated Python schema scripts.

2. **Problem Sandbox Execution Databases (In-Memory / Isolated Ephemeral DuckDB instances)**:
   - Dedicated instances populated with table DDL and seed data specific to problem datasets (e.g. `company_hr`, `ecommerce`, `banking`).
   - Read-only execution context for user SQL queries to eliminate risk of cross-table mutation or application database corruption.

---

## 2. Entity-Relationship Diagram (App Database)

```mermaid
erDiagram
    USERS ||--o{ SESSIONS : has
    USERS ||--o{ LEARNER_STATE : tracks
    USERS ||--o{ LEARNER_TOPIC_PROGRESS : records
    USERS ||--o{ MISTAKES : incurs
    USERS ||--o{ RECOMMENDATIONS : receives
    USERS ||--o{ NOTES : writes

    TOPICS ||--o{ SUBTOPICS : contains
    TOPICS ||--o{ PROBLEMS : categorizes
    TOPICS ||--o{ LEARNER_TOPIC_PROGRESS : measured_in
    TOPICS ||--o{ MISTAKES : classified_under

    DATASETS ||--o{ PROBLEMS : supplies_data

    PROBLEMS ||--o{ PROBLEM_TEST_CASES : has
    PROBLEMS ||--o{ SUBMISSIONS : evaluated_on
    PROBLEMS ||--o{ HINTS : offers
    PROBLEMS ||--o{ RECOMMENDATIONS : suggested_as
    PROBLEMS ||--o{ NOTES : annotated_by

    SESSIONS ||--o{ SESSION_EVENTS : logs
    SESSIONS ||--o{ SUBMISSIONS : contains
    SESSIONS ||--o{ HINTS : logged_in

    SUBMISSIONS ||--o{ SUBMISSION_RESULTS : yields
```

---

## 3. Detailed Table Schema Definitions

### 3.1 `users`
Represents the single learner profile and global configuration.

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | VARCHAR | PRIMARY KEY | User identifier (default `'default_user'`) |
| `display_name` | VARCHAR | NOT NULL | Learner display name |
| `preferred_language` | VARCHAR | DEFAULT `'Hinglish'` | Preferred explanation language (`'Hinglish'`, `'English'`) |
| `direct_solution_allowed` | BOOLEAN | DEFAULT FALSE | Flag indicating if direct query fixes can ever be revealed |
| `teaching_style` | VARCHAR | DEFAULT `'socratic'` | Teaching personality (`'socratic'`, `'direct'`, `'gentle'`) |
| `created_at` | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Account creation timestamp |
| `updated_at` | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Last settings update |

### 3.2 `topics` & `subtopics`
Hierarchical curriculum structure.

**Table: `topics`**
| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | VARCHAR | PRIMARY KEY | Topic ID (e.g. `'level_1_fundamentals'`, `'level_4_joins'`) |
| `level` | INTEGER | NOT NULL | Numeric progression level (1 to 8) |
| `name` | VARCHAR | NOT NULL | Display name (e.g., `'Relational JOINs'`) |
| `slug` | VARCHAR | UNIQUE NOT NULL | URL-safe identifier (`'joins'`) |
| `description` | TEXT | | Comprehensive topic overview |
| `prerequisites` | JSON | | List of topic IDs required before this topic |
| `sort_order` | INTEGER | NOT NULL | UI sequencing order |

**Table: `subtopics`**
| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | VARCHAR | PRIMARY KEY | Subtopic ID (e.g. `'inner_join'`, `'left_join'`) |
| `topic_id` | VARCHAR | REFERENCES `topics(id)` | Parent topic foreign key |
| `name` | VARCHAR | NOT NULL | Subtopic name |
| `slug` | VARCHAR | NOT NULL | URL slug |
| `description` | TEXT | | Detailed subtopic explanation |

### 3.3 `datasets`
Curated dataset registry.

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | VARCHAR | PRIMARY KEY | Dataset identifier (`'company_hr'`, `'ecommerce'`) |
| `name` | VARCHAR | NOT NULL | Human-readable dataset name |
| `description` | TEXT | | Domain description |
| `schema_ddl` | TEXT | NOT NULL | SQL DDL defining all tables in the dataset |
| `seed_sql` | TEXT | NOT NULL | SQL `INSERT` statements with realistic domain data |
| `created_at` | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Dataset registration timestamp |

### 3.4 `problems` & `problem_test_cases`
Question bank and deterministic test baselines.

**Table: `problems`**
| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | VARCHAR | PRIMARY KEY | Problem ID (e.g. `'prob_001_emp_high_salary'`) |
| `title` | VARCHAR | NOT NULL | Problem title |
| `slug` | VARCHAR | UNIQUE NOT NULL | Problem URL slug |
| `topic_id` | VARCHAR | REFERENCES `topics(id)` | Primary topic |
| `subtopic_id` | VARCHAR | REFERENCES `subtopics(id)` | Specific subtopic |
| `difficulty` | VARCHAR | NOT NULL | `'Easy'`, `'Medium'`, `'Hard'` |
| `dataset_id` | VARCHAR | REFERENCES `datasets(id)` | Dataset environment required |
| `description` | TEXT | NOT NULL | Problem prompt / question narrative |
| `learning_objective` | TEXT | NOT NULL | What this problem teaches |
| `expected_sql` | TEXT | NOT NULL | Canonical baseline reference SQL query |
| `order_matters` | BOOLEAN | DEFAULT FALSE | Whether row order in results must strictly match |
| `column_order_matters` | BOOLEAN | DEFAULT FALSE | Whether column positioning must match |
| `hints_json` | JSON | NOT NULL | Array of tiered hint strings `[hint1, hint2, hint3]` |
| `solution_explanation` | TEXT | | Full concept breakdown after pass or unlocked solution |
| `created_at` | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Problem creation time |

**Table: `problem_test_cases`**
| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | VARCHAR | PRIMARY KEY | Test case ID |
| `problem_id` | VARCHAR | REFERENCES `problems(id)` | Associated problem |
| `test_case_type` | VARCHAR | NOT NULL | `'sample'` (public preview) or `'hidden'` (edge cases) |
| `custom_seed_sql` | TEXT | | Optional override seed to test edge conditions |
| `expected_result_json`| JSON | NOT NULL | Serialized JSON of canonical output columns and rows |

### 3.5 `sessions` & `session_events`
Learning session lifecycle and granular event log.

**Table: `sessions`**
| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | VARCHAR | PRIMARY KEY | Unique session UUID |
| `user_id` | VARCHAR | REFERENCES `users(id)` | Learner reference |
| `started_at` | TIMESTAMP | NOT NULL | Session start timestamp |
| `ended_at` | TIMESTAMP | | Session close timestamp (NULL if active) |
| `status` | VARCHAR | DEFAULT `'active'` | `'active'`, `'paused'`, `'completed'` |
| `active_problem_id` | VARCHAR | REFERENCES `problems(id)` | Currently open problem at pause/exit |
| `draft_query` | TEXT | | Unsubmitted / current editor draft SQL |
| `summary_json` | JSON | | Generated session summary on closure |

**Table: `session_events`**
| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | BIGINT | PRIMARY KEY | Auto-incrementing event ID |
| `session_id` | VARCHAR | REFERENCES `sessions(id)` | Associated session |
| `event_type` | VARCHAR | NOT NULL | `'OPEN_PROBLEM'`, `'RUN_QUERY'`, `'SUBMIT'`, `'HINT_REQUEST'`, etc. |
| `problem_id` | VARCHAR | | Context problem |
| `payload_json` | JSON | | Event specific data (query text, error string, hint index) |
| `created_at` | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Timestamp of occurrence |

### 3.6 `submissions` & `submission_results`
Execution logs, query evaluation diffs, and grading results.

**Table: `submissions`**
| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | VARCHAR | PRIMARY KEY | Submission UUID |
| `session_id` | VARCHAR | REFERENCES `sessions(id)` | Associated session |
| `user_id` | VARCHAR | REFERENCES `users(id)` | Learner ID |
| `problem_id` | VARCHAR | REFERENCES `problems(id)` | Problem ID |
| `user_sql` | TEXT | NOT NULL | Executed SQL query |
| `status` | VARCHAR | NOT NULL | `'PASSED'`, `'FAILED'`, `'RUNTIME_ERROR'`, `'TIMEOUT'` |
| `execution_time_ms` | DOUBLE | NOT NULL | Execution latency |
| `error_message` | TEXT | | Database runtime error message if failed |
| `submitted_at` | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Timestamp |

**Table: `submission_results`**
| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | VARCHAR | PRIMARY KEY | Result item UUID |
| `submission_id` | VARCHAR | REFERENCES `submissions(id)` | Submission reference |
| `test_case_id` | VARCHAR | REFERENCES `problem_test_cases(id)` | Test case reference |
| `passed` | BOOLEAN | NOT NULL | Whether this specific test case passed |
| `actual_rows_count` | INTEGER | | Returned row count |
| `expected_rows_count`| INTEGER | | Baseline row count |
| `diff_summary` | TEXT | | Human-readable diff summary (e.g. Missing 2 rows, Extra 1 row) |
| `actual_preview_json`| JSON | | Sample row preview of user output |
| `expected_preview_json`| JSON | | Sample row preview of expected output |

### 3.7 `learner_state` & `learner_topic_progress`
Persistent memory, mastery scoring, and SRS data.

**Table: `learner_state`**
| Column | Type | Constraints | Description |
|---|---|---|---|
| `user_id` | VARCHAR | PRIMARY KEY REFERENCES `users(id)` | Single learner key |
| `current_level` | INTEGER | DEFAULT 1 | Current curriculum tier |
| `current_topic_id` | VARCHAR | REFERENCES `topics(id)` | Active topic |
| `active_problem_id` | VARCHAR | REFERENCES `problems(id)` | Last engaged problem |
| `total_solved` | INTEGER | DEFAULT 0 | Count of distinct solved problems |
| `total_submissions`| INTEGER | DEFAULT 0 | Cumulative submission count |
| `current_streak` | INTEGER | DEFAULT 0 | Consecutive daily learning streak |
| `learning_score` | INTEGER | DEFAULT 0 | Cumulative XP / mastery rating |
| `last_active_at` | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Last active timestamp |

**Table: `learner_topic_progress`**
| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | VARCHAR | PRIMARY KEY | Progress ID |
| `user_id` | VARCHAR | REFERENCES `users(id)` | Learner ID |
| `topic_id` | VARCHAR | REFERENCES `topics(id)` | Topic reference |
| `total_attempts` | INTEGER | DEFAULT 0 | Total problem attempts in topic |
| `success_count` | INTEGER | DEFAULT 0 | Successful solves in topic |
| `hints_requested` | INTEGER | DEFAULT 0 | Cumulative hints taken |
| `accuracy_rate` | DOUBLE | DEFAULT 0.0 | Success ratio ($0.0 \to 1.0$) |
| `mastery_status` | VARCHAR | DEFAULT `'not_started'` | `'not_started'`, `'learning'`, `'weak'`, `'mastered'` |
| `last_practiced_at`| TIMESTAMP | | Timestamp of last activity |
| `next_review_at` | TIMESTAMP | | Spaced repetition target date |
| `srs_interval_days`| INTEGER | DEFAULT 1 | Spaced repetition interval ($1 \to 3 \to 7 \to 14$) |

### 3.8 `mistakes` & `hints`
Granular error diagnosis and hint interaction history.

**Table: `mistakes`**
| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | VARCHAR | PRIMARY KEY | Mistake log ID |
| `user_id` | VARCHAR | REFERENCES `users(id)` | Learner ID |
| `topic_id` | VARCHAR | REFERENCES `topics(id)` | Associated topic |
| `problem_id` | VARCHAR | REFERENCES `problems(id)` | Context problem |
| `mistake_category` | VARCHAR | NOT NULL | Tag (e.g. `'AGGREGATE_IN_WHERE'`, `'NON_EQUIVALENT_JOIN'`) |
| `mistake_title` | VARCHAR | NOT NULL | Short summary of the error |
| `query_snippet` | TEXT | | Erroneous query snippet |
| `occurrence_count` | INTEGER | DEFAULT 1 | Number of times this mistake repeated |
| `status` | VARCHAR | DEFAULT `'active'` | `'active'`, `'improving'`, `'resolved'` |
| `first_seen_at` | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | First occurrence timestamp |
| `last_seen_at` | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Most recent occurrence timestamp |

**Table: `hints`**
| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | VARCHAR | PRIMARY KEY | Hint transaction ID |
| `user_id` | VARCHAR | REFERENCES `users(id)` | Learner reference |
| `session_id` | VARCHAR | REFERENCES `sessions(id)` | Active session |
| `problem_id` | VARCHAR | REFERENCES `problems(id)` | Problem ID |
| `hint_level` | INTEGER | NOT NULL | 1 (Concept), 2 (Clause focus), 3 (Structural clue) |
| `hint_text` | TEXT | NOT NULL | AI-delivered hint text |
| `concept` | VARCHAR | | Highlighted SQL concept |
| `revealed_solution`| BOOLEAN | DEFAULT FALSE | Whether direct code was given (strictly guarded) |
| `created_at` | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Timestamp |

### 3.9 `recommendations` & `notes`
Personalized revision items and user scratchpad notes.

**Table: `recommendations`**
| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | VARCHAR | PRIMARY KEY | Recommendation ID |
| `user_id` | VARCHAR | REFERENCES `users(id)` | Learner reference |
| `problem_id` | VARCHAR | REFERENCES `problems(id)` | Recommended problem |
| `reason` | TEXT | NOT NULL | Explainable rationale (e.g. "Review GROUP BY aliases due to 3 past errors") |
| `priority` | INTEGER | DEFAULT 1 | Priority ordering (1 = Highest) |
| `status` | VARCHAR | DEFAULT `'pending'` | `'pending'`, `'accepted'`, `'completed'`, `'dismissed'` |
| `generated_at` | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Generation timestamp |

**Table: `notes`**
| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | VARCHAR | PRIMARY KEY | Note ID |
| `user_id` | VARCHAR | REFERENCES `users(id)` | Learner reference |
| `topic_id` | VARCHAR | REFERENCES `topics(id)` | Optional topic tag |
| `problem_id` | VARCHAR | REFERENCES `problems(id)` | Optional problem tag |
| `content` | TEXT | NOT NULL | User's personal concept note or trick |
| `created_at` | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Timestamp |
| `updated_at` | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Update timestamp |

---

## 4. DDL & Migration Strategy

All schema initialization will be managed through `src/repositories/schema_init.py`.
- On application boot, `init_db()` runs deterministic idempotent DDL (`CREATE TABLE IF NOT EXISTS`).
- Indexes are applied on high-cardinality foreign keys (`session_id`, `problem_id`, `topic_id`, `user_id`).
- Default records (e.g. default user, standard topics, curriculum subtopics) are seeded automatically if missing.
