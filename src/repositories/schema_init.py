import json
import logging
from datetime import datetime
from src.repositories.db import DatabaseManager, db_manager

logger = logging.getLogger("sql_learner.schema")

DDL_STATEMENTS = """
-- 1. Users table (Single user profile & settings)
CREATE TABLE IF NOT EXISTS users (
    id VARCHAR PRIMARY KEY,
    display_name VARCHAR NOT NULL,
    preferred_language VARCHAR DEFAULT 'Hinglish',
    direct_solution_allowed BOOLEAN DEFAULT FALSE,
    teaching_style VARCHAR DEFAULT 'socratic',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 2. Topics table (8 Curriculum Levels)
CREATE TABLE IF NOT EXISTS topics (
    id VARCHAR PRIMARY KEY,
    level INTEGER NOT NULL,
    name VARCHAR NOT NULL,
    slug VARCHAR UNIQUE NOT NULL,
    description TEXT,
    prerequisites JSON,
    sort_order INTEGER NOT NULL
);

-- 3. Subtopics table
CREATE TABLE IF NOT EXISTS subtopics (
    id VARCHAR PRIMARY KEY,
    topic_id VARCHAR,
    name VARCHAR NOT NULL,
    slug VARCHAR NOT NULL,
    description TEXT
);

-- 4. Datasets registry
CREATE TABLE IF NOT EXISTS datasets (
    id VARCHAR PRIMARY KEY,
    name VARCHAR NOT NULL,
    description TEXT,
    schema_ddl TEXT NOT NULL,
    seed_sql TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 5. Problems table
CREATE TABLE IF NOT EXISTS problems (
    id VARCHAR PRIMARY KEY,
    title VARCHAR NOT NULL,
    slug VARCHAR UNIQUE NOT NULL,
    topic_id VARCHAR,
    subtopic_id VARCHAR,
    difficulty VARCHAR NOT NULL,
    dataset_id VARCHAR,
    description TEXT NOT NULL,
    learning_objective TEXT NOT NULL,
    expected_sql TEXT NOT NULL,
    order_matters BOOLEAN DEFAULT FALSE,
    column_order_matters BOOLEAN DEFAULT FALSE,
    hints_json JSON NOT NULL,
    solution_explanation TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 6. Problem test cases (sample & hidden)
CREATE TABLE IF NOT EXISTS problem_test_cases (
    id VARCHAR PRIMARY KEY,
    problem_id VARCHAR,
    test_case_type VARCHAR NOT NULL,
    custom_seed_sql TEXT,
    expected_result_json JSON NOT NULL
);

-- 7. Sessions table
CREATE TABLE IF NOT EXISTS sessions (
    id VARCHAR PRIMARY KEY,
    user_id VARCHAR,
    started_at TIMESTAMP NOT NULL,
    ended_at TIMESTAMP,
    status VARCHAR DEFAULT 'active',
    active_problem_id VARCHAR,
    draft_query TEXT,
    summary_json JSON
);

-- 8. Session events
CREATE TABLE IF NOT EXISTS session_events (
    id BIGINT PRIMARY KEY,
    session_id VARCHAR,
    event_type VARCHAR NOT NULL,
    problem_id VARCHAR,
    payload_json JSON,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Sequence for session_events
CREATE SEQUENCE IF NOT EXISTS seq_session_events_id START 1;

-- 9. Submissions
CREATE TABLE IF NOT EXISTS submissions (
    id VARCHAR PRIMARY KEY,
    session_id VARCHAR,
    user_id VARCHAR,
    problem_id VARCHAR,
    user_sql TEXT NOT NULL,
    status VARCHAR NOT NULL,
    execution_time_ms DOUBLE NOT NULL,
    error_message TEXT,
    submitted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 10. Submission results
CREATE TABLE IF NOT EXISTS submission_results (
    id VARCHAR PRIMARY KEY,
    submission_id VARCHAR,
    test_case_id VARCHAR,
    passed BOOLEAN NOT NULL,
    actual_rows_count INTEGER,
    expected_rows_count INTEGER,
    diff_summary TEXT,
    actual_preview_json JSON,
    expected_preview_json JSON
);

-- 11. Learner state
CREATE TABLE IF NOT EXISTS learner_state (
    user_id VARCHAR PRIMARY KEY,
    current_level INTEGER DEFAULT 1,
    current_topic_id VARCHAR,
    active_problem_id VARCHAR,
    total_solved INTEGER DEFAULT 0,
    total_submissions INTEGER DEFAULT 0,
    current_streak INTEGER DEFAULT 0,
    learning_score INTEGER DEFAULT 0,
    last_active_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 12. Learner topic progress
CREATE TABLE IF NOT EXISTS learner_topic_progress (
    id VARCHAR PRIMARY KEY,
    user_id VARCHAR,
    topic_id VARCHAR,
    total_attempts INTEGER DEFAULT 0,
    success_count INTEGER DEFAULT 0,
    hints_requested INTEGER DEFAULT 0,
    accuracy_rate DOUBLE DEFAULT 0.0,
    mastery_status VARCHAR DEFAULT 'not_started',
    last_practiced_at TIMESTAMP,
    next_review_at TIMESTAMP,
    srs_interval_days INTEGER DEFAULT 1
);

-- 13. Mistakes log
CREATE TABLE IF NOT EXISTS mistakes (
    id VARCHAR PRIMARY KEY,
    user_id VARCHAR,
    topic_id VARCHAR,
    problem_id VARCHAR,
    mistake_category VARCHAR NOT NULL,
    mistake_title VARCHAR NOT NULL,
    query_snippet TEXT,
    occurrence_count INTEGER DEFAULT 1,
    status VARCHAR DEFAULT 'active',
    first_seen_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_seen_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 14. Hints history
CREATE TABLE IF NOT EXISTS hints (
    id VARCHAR PRIMARY KEY,
    user_id VARCHAR,
    session_id VARCHAR,
    problem_id VARCHAR,
    hint_level INTEGER NOT NULL,
    hint_text TEXT NOT NULL,
    concept VARCHAR,
    revealed_solution BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 15. Recommendations
CREATE TABLE IF NOT EXISTS recommendations (
    id VARCHAR PRIMARY KEY,
    user_id VARCHAR,
    problem_id VARCHAR,
    reason TEXT NOT NULL,
    priority INTEGER DEFAULT 1,
    status VARCHAR DEFAULT 'pending',
    generated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 16. Notes
CREATE TABLE IF NOT EXISTS notes (
    id VARCHAR PRIMARY KEY,
    user_id VARCHAR,
    topic_id VARCHAR,
    problem_id VARCHAR,
    content TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
"""

DEFAULT_TOPICS = [
    {
        "id": "level_1_fundamentals",
        "level": 1,
        "name": "Level 1: Fundamentals",
        "slug": "fundamentals",
        "description": "Master SELECT, WHERE filters, ORDER BY (ASC/DESC default), LIMIT, DISTINCT, and relational column projection.",
        "prerequisites": "[]",
        "sort_order": 1
    },
    {
        "id": "level_2_aggregation",
        "level": 2,
        "name": "Level 2: Aggregation & Grouping",
        "slug": "aggregation",
        "description": "COUNT, SUM, AVG, MIN, MAX, GROUP BY, and master the critical difference between WHERE (row filter) and HAVING (group filter).",
        "prerequisites": json.dumps(["level_1_fundamentals"]),
        "sort_order": 2
    },
    {
        "id": "level_3_transformations",
        "level": 3,
        "name": "Level 3: Transformations & Logic",
        "slug": "transformations",
        "description": "Conditional branching with CASE WHEN, COALESCE for NULL handling, string manipulation, and date arithmetic.",
        "prerequisites": json.dumps(["level_1_fundamentals"]),
        "sort_order": 3
    },
    {
        "id": "level_4_joins",
        "level": 4,
        "name": "Level 4: Relational JOINs",
        "slug": "joins",
        "description": "INNER JOIN, LEFT JOIN, RIGHT JOIN, FULL OUTER JOIN, Multi-table joins, Self-joins, and avoiding Cartesian explosive traps.",
        "prerequisites": json.dumps(["level_2_aggregation"]),
        "sort_order": 4
    },
    {
        "id": "level_5_subqueries",
        "level": 5,
        "name": "Level 5: Subqueries & Set Operators",
        "slug": "subqueries",
        "description": "Scalar subqueries, Correlated subqueries, IN vs EXISTS, and Set operations (UNION, UNION ALL, INTERSECT, EXCEPT).",
        "prerequisites": json.dumps(["level_4_joins"]),
        "sort_order": 5
    },
    {
        "id": "level_6_cte",
        "level": 6,
        "name": "Level 6: Common Table Expressions (CTEs)",
        "slug": "cte",
        "description": "Decompose complex logic with WITH expressions, chained CTEs, and recursive hierarchy navigation.",
        "prerequisites": json.dumps(["level_5_subqueries"]),
        "sort_order": 6
    },
    {
        "id": "level_7_window_functions",
        "level": 7,
        "name": "Level 7: Window Functions",
        "slug": "window-functions",
        "description": "OVER(), PARTITION BY, ORDER BY frames, ROW_NUMBER(), RANK(), DENSE_RANK(), LAG(), LEAD(), Running Totals & Moving Averages.",
        "prerequisites": json.dumps(["level_6_cte"]),
        "sort_order": 7
    },
    {
        "id": "level_8_real_world",
        "level": 8,
        "name": "Level 8: Real-World & Analytics Interviews",
        "slug": "real-world-analytics",
        "description": "Complex multi-metric business reporting, e-commerce conversion funnels, user retention cohorts, and data engineering deduplication.",
        "prerequisites": json.dumps(["level_7_window_functions"]),
        "sort_order": 8
    }
]

def init_db(manager: DatabaseManager = db_manager) -> None:
    """Executes DDL statements and seeds initial curriculum data idempotently."""
    logger.info("Initializing DuckDB schema in %s", manager.db_path)
    with manager.get_connection() as conn:
        # 1. Run DDL
        conn.execute(DDL_STATEMENTS)
        
        # 2. Seed Default User if absent
        user_exists = conn.execute("SELECT COUNT(*) FROM users WHERE id = 'default_user'").fetchone()[0]
        if user_exists == 0:
            conn.execute("""
                INSERT INTO users (id, display_name, preferred_language, direct_solution_allowed, teaching_style)
                VALUES ('default_user', 'Learner', 'Hinglish', FALSE, 'socratic')
            """)
            conn.execute("""
                INSERT INTO learner_state (user_id, current_level, current_topic_id, total_solved, learning_score)
                VALUES ('default_user', 1, 'level_1_fundamentals', 0, 0)
            """)
            logger.info("Seeded default user and initial learner state.")
        
        # 3. Seed Topics
        for t in DEFAULT_TOPICS:
            exists = conn.execute("SELECT COUNT(*) FROM topics WHERE id = ?", [t["id"]]).fetchone()[0]
            if exists == 0:
                conn.execute("""
                    INSERT INTO topics (id, level, name, slug, description, prerequisites, sort_order)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, [t["id"], t["level"], t["name"], t["slug"], t["description"], t["prerequisites"], t["sort_order"]])
                
                # Seed learner progress record for this topic
                progress_exists = conn.execute(
                    "SELECT COUNT(*) FROM learner_topic_progress WHERE user_id = 'default_user' AND topic_id = ?",
                    [t["id"]]
                ).fetchone()[0]
                if progress_exists == 0:
                    conn.execute("""
                        INSERT INTO learner_topic_progress (id, user_id, topic_id, mastery_status)
                        VALUES (?, 'default_user', ?, 'not_started')
                    """, [f"prog_{t['id']}", t["id"]])

        # 4. Sync Problems from Catalog
        from src.repositories.problem_repo import ProblemRepository
        synced_count = ProblemRepository(manager).sync_problems_from_catalog()
        if synced_count > 0:
            logger.info("Seeded %d problems into database.", synced_count)

        logger.info("DuckDB schema initialized successfully.")

if __name__ == "__main__":
    init_db()
    print("Database initialized successfully.")
