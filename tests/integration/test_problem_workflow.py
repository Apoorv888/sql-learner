def test_list_all_problems(app_client):
    """Verifies that all 20 curated problems are served via API."""
    res = app_client.get("/api/problems")
    assert res.status_code == 200
    data = res.get_json()
    assert data["success"] is True
    assert data["count"] == 20
    assert len(data["data"]) == 20

def test_get_problem_details_with_schema(app_client):
    """Verifies retrieval of detailed problem metadata and schema preview."""
    res = app_client.get("/api/problems/prob_001_high_earners")
    assert res.status_code == 200
    data = res.get_json()
    assert data["success"] is True
    prob = data["data"]
    assert prob["title"] == "High Earning Engineers"
    assert prob["difficulty"] == "Easy"
    assert "schema_preview" in prob
    assert "employees" in prob["schema_preview"]
    assert len(prob["hints"]) >= 3

def test_submit_correct_query(app_client):
    """Verifies that submitting the canonical SQL query passes evaluation and updates progress."""
    res = app_client.post("/api/sql/submit", json={
        "problem_id": "prob_001_high_earners",
        "query": "SELECT first_name, last_name, salary FROM employees WHERE department_id = 1 AND salary > 90000.00 ORDER BY salary DESC;"
    })
    assert res.status_code == 200
    data = res.get_json()
    assert data["success"] is True
    assert data["data"]["passed"] is True
    assert data["data"]["status"] == "PASSED"
    assert data["data"]["actual_result"]["row_count"] >= 2
    assert "next_problem" in data["data"]
    assert data["data"]["next_problem"]["id"] == "prob_002_distinct_locations"

    # Verify progress state was persisted
    prog_res = app_client.get("/api/progress")
    assert prog_res.status_code == 200
    prog_data = prog_res.get_json()
    assert prog_data["learner_state"]["total_solved"] >= 1
    assert prog_data["learner_state"]["learning_score"] >= 30

def test_submit_incorrect_query_fails_with_diff(app_client):
    """Verifies that submitting an incorrect query fails with diagnostic diff."""
    res = app_client.post("/api/sql/submit", json={
        "problem_id": "prob_001_high_earners",
        "query": "SELECT first_name, last_name, salary FROM employees WHERE department_id = 1;"
    })
    assert res.status_code == 200
    data = res.get_json()
    assert data["success"] is True
    assert data["data"]["passed"] is False
    assert data["data"]["status"] == "FAILED"
    assert "diff_summary" in data["data"]["evaluation"]
