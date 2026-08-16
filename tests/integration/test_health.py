def test_health_check_endpoint(app_client):
    """Verifies that the /api/health endpoint returns 200 OK with expected JSON keys."""
    response = app_client.get("/api/health")
    assert response.status_code == 200
    data = response.get_json()
    assert data["status"] == "healthy"
    assert data["version"] == "1.0.0"
    assert "db_path" in data

def test_homepage_loads(app_client):
    """Verifies that the dashboard homepage renders with status 200."""
    response = app_client.get("/")
    assert response.status_code == 200
    assert b"SQL Learner" in response.data
    assert b"Ready to Master SQL" in response.data
