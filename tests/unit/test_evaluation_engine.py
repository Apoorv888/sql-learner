from src.services.evaluation_engine import EvaluationService
from src.services.sql_engine import SQLExecutionResult

def test_evaluation_exact_match():
    """Verifies that identical query results evaluate to passed."""
    actual = SQLExecutionResult(
        success=True,
        columns=["dept", "avg_sal"],
        rows=[["Engineering", 105000.0], ["Finance", 105000.0]],
        row_count=2
    )
    expected = SQLExecutionResult(
        success=True,
        columns=["dept", "avg_sal"],
        rows=[["Engineering", 105000.0], ["Finance", 105000.0]],
        row_count=2
    )
    res = EvaluationService.evaluate_results(actual, expected, order_matters=False)
    assert res.passed is True

def test_evaluation_order_independent():
    """Verifies that rows matching in different order pass when order_matters=False."""
    actual = SQLExecutionResult(
        success=True,
        columns=["name"],
        rows=[["Priya"], ["Alex"], ["Elena"]],
        row_count=3
    )
    expected = SQLExecutionResult(
        success=True,
        columns=["name"],
        rows=[["Alex"], ["Elena"], ["Priya"]],
        row_count=3
    )
    res = EvaluationService.evaluate_results(actual, expected, order_matters=False)
    assert res.passed is True

def test_evaluation_order_dependent_failure():
    """Verifies that different row orders fail when order_matters=True."""
    actual = SQLExecutionResult(
        success=True,
        columns=["name"],
        rows=[["Priya"], ["Alex"]],
        row_count=2
    )
    expected = SQLExecutionResult(
        success=True,
        columns=["name"],
        rows=[["Alex"], ["Priya"]],
        row_count=2
    )
    res = EvaluationService.evaluate_results(actual, expected, order_matters=True)
    assert res.passed is False
    assert "Mismatch at Row #1" in res.diff_summary

def test_evaluation_missing_and_extra_rows_diff():
    """Verifies that missing and extra rows are isolated in the diff summary."""
    actual = SQLExecutionResult(
        success=True,
        columns=["dept"],
        rows=[["Engineering"], ["Marketing"]],
        row_count=2
    )
    expected = SQLExecutionResult(
        success=True,
        columns=["dept"],
        rows=[["Engineering"], ["Sales"]],
        row_count=2
    )
    res = EvaluationService.evaluate_results(actual, expected, order_matters=False)
    assert res.passed is False
    assert len(res.missing_rows) == 1
    assert len(res.extra_rows) == 1
    assert "Sales" in str(res.missing_rows[0])
    assert "Marketing" in str(res.extra_rows[0])
