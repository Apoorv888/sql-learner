import pytest
import json

def test_complete_e2e_learner_journey(app_client):
    """
    End-to-End simulation of the entire user journey:
    1. Open Dashboard & check curriculum / recommendation queue
    2. Start learning session
    3. Open problem prob_001_high_earners
    4. Run playground query
    5. Request Socratic hints progressively
    6. Submit wrong answer -> verify diff & mistake tracking
    7. Submit correct answer -> verify pass & mastery update
    8. Request query review
    9. Resume session from another tab/endpoint
    10. Close session and verify session summary
    """
    # 1. Dashboard & Progress
    dash_res = app_client.get("/api/progress")
    assert dash_res.status_code == 200
    dash_data = dash_res.get_json()
    assert "topics" in dash_data
    assert "recommendations" in dash_data
    assert len(dash_data["topics"]) == 8

    # 2. Start Session
    sess_res = app_client.post("/api/sessions/start", json={
        "user_id": "default_user",
        "problem_id": "prob_001_high_earners"
    })
    assert sess_res.status_code == 200
    session_id = sess_res.get_json()["data"]["id"]

    # 3. Load Problem Details with schema
    prob_res = app_client.get("/api/problems/prob_001_high_earners")
    assert prob_res.status_code == 200
    prob_data = prob_res.get_json()["data"]
    assert prob_data["id"] == "prob_001_high_earners"
    assert "employees" in prob_data["schema_preview"]

    # 4. Run Playground Query
    exec_res = app_client.post("/api/sql/execute", json={
        "problem_id": "prob_001_high_earners",
        "query": "SELECT first_name, salary FROM employees WHERE salary > 100000;"
    })
    assert exec_res.status_code == 200
    exec_data = exec_res.get_json()["data"]
    assert exec_data["success"] is True
    assert exec_data["row_count"] >= 3

    # 5. Request Progressive Hints
    hint1 = app_client.post("/api/tutor/hint", json={
        "problem_id": "prob_001_high_earners",
        "session_id": session_id,
        "query": "SELECT first_name, salary FROM employees",
        "requested_level": 1
    }).get_json()["data"]
    assert hint1["hint_level"] == 1
    assert hint1["reveals_solution"] is False

    hint2 = app_client.post("/api/tutor/hint", json={
        "problem_id": "prob_001_high_earners",
        "session_id": session_id,
        "query": "SELECT first_name, salary FROM employees",
        "requested_level": 2
    }).get_json()["data"]
    assert hint2["hint_level"] == 2

    # 6. Submit Wrong Query -> Verify Rejection
    wrong_sub = app_client.post("/api/sql/submit", json={
        "problem_id": "prob_001_high_earners",
        "session_id": session_id,
        "query": "SELECT first_name, last_name, salary FROM employees WHERE department_id = 1;"
    }).get_json()["data"]
    assert wrong_sub["passed"] is False
    assert wrong_sub["status"] == "FAILED"
    assert "diff_summary" in wrong_sub["evaluation"]

    # 7. Submit Correct Query -> Verify Accepted
    correct_sub = app_client.post("/api/sql/submit", json={
        "problem_id": "prob_001_high_earners",
        "session_id": session_id,
        "query": "SELECT first_name, last_name, salary FROM employees WHERE department_id = 1 AND salary > 90000.00 ORDER BY salary DESC;"
    }).get_json()["data"]
    assert correct_sub["passed"] is True
    assert correct_sub["status"] == "PASSED"

    # 8. Query Review
    review_res = app_client.post("/api/tutor/review-query", json={
        "problem_id": "prob_001_high_earners",
        "query": "SELECT first_name, last_name, salary FROM employees WHERE department_id = 1 AND salary > 90000.00 ORDER BY salary DESC;"
    }).get_json()["data"]
    assert review_res["mode"] == "review_query"
    assert len(review_res["execution_flow"]) >= 3

    # 9. Resume Session
    resume_res = app_client.get("/api/sessions/resume").get_json()
    assert resume_res["session_id"] == session_id
    assert resume_res["active_problem_id"] == "prob_001_high_earners"

    # 10. End Session & Retrieve Summary
    end_res = app_client.post("/api/sessions/end", json={"session_id": session_id}).get_json()["data"]
    assert "topics_practiced" in end_res
    assert "streak_days" in end_res
    assert "learning_score" in end_res
