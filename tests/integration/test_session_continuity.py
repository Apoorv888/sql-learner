def test_session_start_and_resume_flow(app_client):
    """Verifies that starting a session, saving a draft, and resuming restores exact state."""
    # 1. Start Session
    start_res = app_client.post("/api/sessions/start", json={
        "user_id": "default_user",
        "problem_id": "prob_006_dept_headcount"
    })
    assert start_res.status_code == 200
    sess_data = start_res.get_json()["data"]
    session_id = sess_data["id"]
    assert sess_data["active_problem_id"] == "prob_006_dept_headcount"

    # 2. Save a Draft SQL via session event
    draft_query = "SELECT department_id, COUNT(*) FROM employees WHERE department_id IS NOT NULL GROUP BY department_id"
    event_res = app_client.post("/api/sessions/event", json={
        "session_id": session_id,
        "event_type": "DRAFT_SAVE",
        "problem_id": "prob_006_dept_headcount",
        "payload": {"query": draft_query}
    })
    assert event_res.status_code == 200
    assert event_res.get_json()["success"] is True

    # 3. Resume Session
    resume_res = app_client.get("/api/sessions/resume")
    assert resume_res.status_code == 200
    resume_data = resume_res.get_json()
    assert resume_data["session_id"] == session_id
    assert resume_data["active_problem_id"] == "prob_006_dept_headcount"
    assert resume_data["draft_query"] == draft_query

    # 4. End Session and verify summary
    end_res = app_client.post("/api/sessions/end", json={"session_id": session_id})
    assert end_res.status_code == 200
    summary = end_res.get_json()["data"]
    assert "topics_practiced" in summary
    assert "recommended_next_action" in summary
