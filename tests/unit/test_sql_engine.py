from src.services.sql_engine import SQLExecutionService

def test_sql_engine_select_employees():
    """Verifies standard query execution against the company_hr sandbox."""
    res = SQLExecutionService.execute_query(
        "SELECT first_name, salary FROM employees WHERE salary > 100000 ORDER BY salary DESC",
        dataset_id="company_hr"
    )
    assert res.success is True
    assert res.columns == ["first_name", "salary"]
    assert res.row_count >= 3
    assert res.rows[0][0] in ["Fatima", "Priya", "David"]
    assert res.execution_time_ms >= 0

def test_sql_engine_syntax_error_handling():
    """Verifies that syntax errors return formatted messages rather than crashing."""
    res = SQLExecutionService.execute_query(
        "SELEC first_name FORM employees",
        dataset_id="company_hr"
    )
    assert res.success is False
    assert res.error_code == "SYNTAX_ERROR"
    assert "syntax error" in res.error_message.lower()

def test_sql_engine_empty_query():
    """Verifies that empty queries return a clean EMPTY_QUERY code."""
    res = SQLExecutionService.execute_query("   ", dataset_id="company_hr")
    assert res.success is False
    assert res.error_code == "EMPTY_QUERY"

def test_sql_engine_schema_preview():
    """Verifies that dataset schema explorer returns table columns and sample rows."""
    schema = SQLExecutionService.get_dataset_schema_preview("company_hr")
    assert "employees" in schema
    assert "departments" in schema
    assert len(schema["employees"]["columns"]) > 0
    assert len(schema["employees"]["sample_rows"]) > 0
