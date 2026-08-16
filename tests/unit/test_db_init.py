def test_database_tables_created(test_db_manager):
    """Verifies that all required normalized tables exist in DuckDB."""
    expected_tables = [
        "users", "topics", "subtopics", "datasets", "problems",
        "problem_test_cases", "sessions", "session_events",
        "submissions", "submission_results", "learner_state",
        "learner_topic_progress", "mistakes", "hints",
        "recommendations", "notes"
    ]
    
    with test_db_manager.get_connection() as conn:
        tables = [row[0] for row in conn.execute("SHOW TABLES").fetchall()]
        for tbl in expected_tables:
            assert tbl in tables, f"Expected table '{tbl}' not found in DuckDB schema"

def test_default_curriculum_seeded(test_db_manager):
    """Verifies that all 8 curriculum levels are seeded."""
    with test_db_manager.get_connection() as conn:
        count = conn.execute("SELECT COUNT(*) FROM topics").fetchone()[0]
        assert count == 8
        
        user_count = conn.execute("SELECT COUNT(*) FROM users WHERE id = 'default_user'").fetchone()[0]
        assert user_count == 1
