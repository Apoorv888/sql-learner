from src.services.learner_service import LearnerMemoryService

def test_detect_aggregate_in_where_mistake():
    """Verifies regex detection of aggregate in WHERE clause."""
    query = "SELECT department, AVG(salary) FROM employees WHERE AVG(salary) > 50000 GROUP BY department;"
    mistake = LearnerMemoryService.analyze_mistake_pattern(query)
    assert mistake is not None
    assert mistake["category"] == "AGGREGATE_IN_WHERE"
    assert "HAVING" in mistake["title"]

def test_detect_null_equality_mistake():
    """Verifies regex detection of comparing with '= NULL'."""
    query = "SELECT first_name FROM employees WHERE department_id = NULL;"
    mistake = LearnerMemoryService.analyze_mistake_pattern(query)
    assert mistake is not None
    assert mistake["category"] == "NULL_INEQUALITY"
    assert "IS NULL" in mistake["title"]

def test_detect_missing_join_on():
    """Verifies detection of JOIN without ON clause."""
    query = "SELECT e.first_name, d.department_name FROM employees e JOIN departments d WHERE e.salary > 50000;"
    mistake = LearnerMemoryService.analyze_mistake_pattern(query)
    assert mistake is not None
    assert mistake["category"] == "JOIN_MISSING_ON"
