import uuid
from flask import Blueprint, jsonify, request
from src.services.sql_engine import SQLExecutionService
from src.services.evaluation_engine import EvaluationService
from src.services.problem_service import problem_service
from src.repositories.db import db_manager

sql_api = Blueprint("sql_api", __name__, url_prefix="/api/sql")

@sql_api.route("/execute", methods=["POST"])
def execute_sql():
    """
    Playground / test execution endpoint.
    Runs ad-hoc SQL against problem dataset without grading.
    """
    data = request.get_json() or {}
    query = data.get("query", "").strip()
    problem_id = data.get("problem_id")
    dataset_id = data.get("dataset_id", "company_hr")

    if problem_id:
        prob = problem_service.get_problem_details(problem_id)
        if prob:
            dataset_id = prob.get("dataset_id", dataset_id)

    res = SQLExecutionService.execute_query(query, dataset_id=dataset_id)
    return jsonify({
        "success": res.success,
        "data": res.to_dict(),
        "error": {"code": res.error_code, "message": res.error_message} if not res.success else None
    })

@sql_api.route("/submit", methods=["POST"])
def submit_solution():
    """
    Submits user query for deterministic grading against canonical baseline.
    Persists submission to DuckDB and returns evaluation diff.
    """
    data = request.get_json() or {}
    query = data.get("query", "").strip()
    problem_id = data.get("problem_id")
    session_id = data.get("session_id")
    user_id = data.get("user_id", "default_user")

    if not problem_id:
        return jsonify({
            "success": False,
            "error": {"code": "MISSING_PROBLEM_ID", "message": "problem_id is required."}
        }), 400

    problem = problem_service.get_problem_details(problem_id)
    if not problem:
        return jsonify({
            "success": False,
            "error": {"code": "PROBLEM_NOT_FOUND", "message": f"Problem '{problem_id}' not found."}
        }), 404

    dataset_id = problem.get("dataset_id", "company_hr")
    expected_sql = problem["expected_sql"]
    order_matters = problem.get("order_matters", False)

    # Deterministic Evaluation
    actual_res, expected_res, eval_res = EvaluationService.evaluate_query_against_expected(
        user_query=query,
        expected_query=expected_sql,
        dataset_id=dataset_id,
        order_matters=order_matters
    )

    status = "PASSED" if eval_res.passed else ("RUNTIME_ERROR" if not actual_res.success else "FAILED")
    submission_id = f"sub_{uuid.uuid4().hex[:12]}"

    # Persist submission in App DB and update learner memory
    topic_id = problem.get("topic_id", "level_1_fundamentals")
    detected_mistake = None
    try:
        from src.services.learner_service import learner_service
        detected_mistake = learner_service.process_submission_result(
            problem_id=problem_id,
            topic_id=topic_id,
            user_query=query,
            passed=eval_res.passed,
            error_message=actual_res.error_message,
            user_id=user_id
        )

        with db_manager.get_connection() as conn:
            conn.execute("""
                INSERT INTO submissions (
                    id, session_id, user_id, problem_id, user_sql,
                    status, execution_time_ms, error_message
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, [
                submission_id, session_id, user_id, problem_id, query,
                status, actual_res.execution_time_ms, actual_res.error_message
            ])
    except Exception as e:
        pass

    return jsonify({
        "success": True,
        "data": {
            "submission_id": submission_id,
            "status": status,
            "passed": eval_res.passed,
            "evaluation": eval_res.to_dict(),
            "actual_result": actual_res.to_dict(),
            "expected_result": expected_res.to_dict() if not eval_res.passed else None,
            "learning_objective": problem["learning_objective"]
        }
    })
