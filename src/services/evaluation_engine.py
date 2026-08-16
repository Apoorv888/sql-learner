import math
from typing import Any, Dict, List, Optional, Tuple
from src.services.sql_engine import SQLExecutionResult, SQLExecutionService

class EvaluationResult:
    """Encapsulates deterministic grading outcome against a test case."""
    def __init__(
        self,
        passed: bool,
        diff_summary: str,
        actual_rows_count: int = 0,
        expected_rows_count: int = 0,
        missing_rows: Optional[List[List[Any]]] = None,
        extra_rows: Optional[List[List[Any]]] = None,
        column_mismatch: Optional[str] = None
    ):
        self.passed = passed
        self.diff_summary = diff_summary
        self.actual_rows_count = actual_rows_count
        self.expected_rows_count = expected_rows_count
        self.missing_rows = missing_rows or []
        self.extra_rows = extra_rows or []
        self.column_mismatch = column_mismatch

    def to_dict(self) -> Dict[str, Any]:
        return {
            "passed": self.passed,
            "diff_summary": self.diff_summary,
            "actual_rows_count": self.actual_rows_count,
            "expected_rows_count": self.expected_rows_count,
            "missing_rows": self.missing_rows,
            "extra_rows": self.extra_rows,
            "column_mismatch": self.column_mismatch
        }

class EvaluationService:
    """Compares user SQL output against canonical baseline output."""

    @staticmethod
    def _values_equal(val1: Any, val2: Any) -> bool:
        """Compares two cell values with tolerance for floating point numbers and NULLs."""
        if val1 is None and val2 is None:
            return True
        if val1 is None or val2 is None:
            return False
        
        # Float comparison
        if isinstance(val1, (float, int)) and isinstance(val2, (float, int)):
            try:
                return math.isclose(float(val1), float(val2), rel_tol=1e-4, abs_tol=1e-4)
            except Exception:
                pass

        # String representation fallback (e.g., Dates, Decimals)
        return str(val1).strip().lower() == str(val2).strip().lower()

    @classmethod
    def _normalize_row_for_comparison(cls, row: List[Any]) -> Tuple[Any, ...]:
        """Converts a row list to a canonical tuple for set/multiset matching."""
        normalized = []
        for v in row:
            if v is None:
                normalized.append("__NULL__")
            elif isinstance(v, (int, float)):
                # Round floats slightly to prevent minor precision diffs in hashing
                normalized.append(round(float(v), 4) if isinstance(v, float) else v)
            else:
                normalized.append(str(v).strip())
        return tuple(normalized)

    @classmethod
    def evaluate_results(
        cls,
        actual: SQLExecutionResult,
        expected: SQLExecutionResult,
        order_matters: bool = False,
        column_order_matters: bool = False
    ) -> EvaluationResult:
        """Evaluates actual user output against expected output."""
        if not actual.success:
            return EvaluationResult(
                passed=False,
                diff_summary=f"SQL Execution Error: {actual.error_message}",
                actual_rows_count=0,
                expected_rows_count=expected.row_count,
                column_mismatch=actual.error_code
            )

        # 1. Check Column Count
        if len(actual.columns) != len(expected.columns):
            return EvaluationResult(
                passed=False,
                diff_summary=f"Column count mismatch. Expected {len(expected.columns)} columns ({', '.join(expected.columns)}), but got {len(actual.columns)} columns ({', '.join(actual.columns)}).",
                actual_rows_count=actual.row_count,
                expected_rows_count=expected.row_count,
                column_mismatch="COLUMN_COUNT_MISMATCH"
            )

        # 2. Check Row Counts
        actual_rows = actual.rows
        expected_rows = expected.rows

        # 3. Check Row-by-Row Matching
        if order_matters:
            if len(actual_rows) != len(expected_rows):
                return EvaluationResult(
                    passed=False,
                    diff_summary=f"Row count mismatch with strict ORDER BY. Expected {len(expected_rows)} rows, but got {len(actual_rows)} rows.",
                    actual_rows_count=len(actual_rows),
                    expected_rows_count=len(expected_rows)
                )

            for idx, (act_row, exp_row) in enumerate(zip(actual_rows, expected_rows)):
                for c_idx, (act_val, exp_val) in enumerate(zip(act_row, exp_row)):
                    if not cls._values_equal(act_val, exp_val):
                        return EvaluationResult(
                            passed=False,
                            diff_summary=f"Mismatch at Row #{idx + 1}, Column '{expected.columns[c_idx]}'. Expected '{exp_val}', but got '{act_val}'.",
                            actual_rows_count=len(actual_rows),
                            expected_rows_count=len(expected_rows)
                        )
            
            return EvaluationResult(
                passed=True,
                diff_summary="All rows matched canonical output in exact order.",
                actual_rows_count=len(actual_rows),
                expected_rows_count=len(expected_rows)
            )

        # 4. Order-Independent Multiset Comparison
        exp_normalized = [cls._normalize_row_for_comparison(r) for r in expected_rows]
        act_normalized = [cls._normalize_row_for_comparison(r) for r in actual_rows]

        exp_counts: Dict[Tuple, int] = {}
        for r in exp_normalized:
            exp_counts[r] = exp_counts.get(r, 0) + 1

        act_counts: Dict[Tuple, int] = {}
        for r in act_normalized:
            act_counts[r] = act_counts.get(r, 0) + 1

        if exp_counts == act_counts:
            return EvaluationResult(
                passed=True,
                diff_summary="All rows matched canonical output (order independent).",
                actual_rows_count=len(actual_rows),
                expected_rows_count=len(expected_rows)
            )

        # Find Missing & Extra Rows for Diagnostic Diff
        missing_rows = []
        for r, count in exp_counts.items():
            act_c = act_counts.get(r, 0)
            if act_c < count:
                missing_rows.append(list(r))

        extra_rows = []
        for r, count in act_counts.items():
            exp_c = exp_counts.get(r, 0)
            if exp_c < count:
                extra_rows.append(list(r))

        diff_msg = f"Result mismatch. Returned {len(actual_rows)} rows (expected {len(expected_rows)})."
        if missing_rows:
            diff_msg += f" Missing {len(missing_rows)} expected row(s)."
        if extra_rows:
            diff_msg += f" Found {len(extra_rows)} unexpected extra row(s)."

        return EvaluationResult(
            passed=False,
            diff_summary=diff_msg,
            actual_rows_count=len(actual_rows),
            expected_rows_count=len(expected_rows),
            missing_rows=missing_rows[:5],
            extra_rows=extra_rows[:5]
        )

    @classmethod
    def evaluate_query_against_expected(
        cls,
        user_query: str,
        expected_query: str,
        dataset_id: str = "company_hr",
        order_matters: bool = False,
        custom_seed_sql: Optional[str] = None
    ) -> Tuple[SQLExecutionResult, SQLExecutionResult, EvaluationResult]:
        """
        Executes both the user query and the expected canonical query in the isolated sandbox,
        then evaluates and returns (actual_result, expected_result, evaluation_result).
        """
        actual_res = SQLExecutionService.execute_query(
            user_query,
            dataset_id=dataset_id,
            custom_seed_sql=custom_seed_sql
        )
        
        expected_res = SQLExecutionService.execute_query(
            expected_query,
            dataset_id=dataset_id,
            custom_seed_sql=custom_seed_sql
        )

        eval_res = cls.evaluate_results(
            actual=actual_res,
            expected=expected_res,
            order_matters=order_matters
        )

        return actual_res, expected_res, eval_res
