def test_tutor_progressive_hints(app_client):
    """Verifies that requesting hints delivers progressive levels without giving direct solutions."""
    # Level 1 Hint
    res1 = app_client.post("/api/tutor/hint", json={
        "problem_id": "prob_001_high_earners",
        "query": "SELECT * FROM employees",
        "requested_level": 1
    })
    assert res1.status_code == 200
    data1 = res1.get_json()["data"]
    assert data1["hint_level"] == 1
    assert data1["reveals_solution"] is False
    assert len(data1["message"]) > 0

    # Level 2 Hint
    res2 = app_client.post("/api/tutor/hint", json={
        "problem_id": "prob_001_high_earners",
        "query": "SELECT * FROM employees",
        "requested_level": 2
    })
    assert res2.status_code == 200
    data2 = res2.get_json()["data"]
    assert data2["hint_level"] == 2
    assert data2["reveals_solution"] is False

def test_tutor_explain_error(app_client):
    """Verifies error explanation endpoint response format."""
    res = app_client.post("/api/tutor/explain-error", json={
        "problem_id": "prob_001_high_earners",
        "query": "SELECT * FROM employees WHERE AVG(salary) > 50000",
        "error_message": "Binder Error: aggregate function calls cannot be nested in WHERE"
    })
    assert res.status_code == 200
    data = res.get_json()["data"]
    assert data["mode"] == "explain_error"
    assert "guiding_question" in data

def test_tutor_review_query(app_client):
    """Verifies query review endpoint response format."""
    res = app_client.post("/api/tutor/review-query", json={
        "problem_id": "prob_001_high_earners",
        "query": "SELECT first_name, last_name, salary FROM employees WHERE department_id = 1 AND salary > 90000 ORDER BY salary DESC;"
    })
    assert res.status_code == 200
    data = res.get_json()["data"]
    assert data["mode"] == "review_query"
    assert len(data["execution_flow"]) >= 3
