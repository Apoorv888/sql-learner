from flask import Blueprint, jsonify, request
from src.ai.tutor import tutor_service
from src.repositories.db import db_manager

tutor_api = Blueprint("tutor_api", __name__, url_prefix="/api/tutor")

@tutor_api.route("/hint", methods=["POST"])
def get_hint():
    """Request progressive Socratic hint."""
    data = request.get_json() or {}
    problem_id = data.get("problem_id")
    user_query = data.get("query", "")
    requested_level = int(data.get("requested_level", 1))
    session_id = data.get("session_id")
    user_id = data.get("user_id", "default_user")

    if not problem_id:
        return jsonify({"success": False, "error": {"message": "problem_id required"}}), 400

    hint_res = tutor_service.get_progressive_hint(
        problem_id=problem_id,
        user_query=user_query,
        requested_level=requested_level,
        user_id=user_id
    )

    # Log hint into hints history table
    try:
        import uuid
        with db_manager.get_connection() as conn:
            conn.execute("""
                INSERT INTO hints (
                    id, user_id, session_id, problem_id, hint_level,
                    hint_text, concept, revealed_solution
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, [
                f"hint_{uuid.uuid4().hex[:10]}", user_id, session_id, problem_id,
                requested_level, hint_res.get("message", ""),
                hint_res.get("concept", ""), False
            ])
    except Exception:
        pass

    return jsonify({
        "success": True,
        "data": hint_res
    })

@tutor_api.route("/explain-error", methods=["POST"])
def explain_error():
    """Request Socratic explanation for SQL error in Hinglish."""
    data = request.get_json() or {}
    problem_id = data.get("problem_id")
    user_query = data.get("query", "")
    error_message = data.get("error_message", "")
    user_id = data.get("user_id", "default_user")

    if not error_message:
        return jsonify({"success": False, "error": {"message": "error_message required"}}), 400

    explanation = tutor_service.explain_error(
        problem_id=problem_id,
        user_query=user_query,
        error_message=error_message,
        user_id=user_id
    )

    return jsonify({
        "success": True,
        "data": explanation
    })

@tutor_api.route("/review-query", methods=["POST"])
def review_query():
    """Request post-solve execution flow breakdown."""
    data = request.get_json() or {}
    problem_id = data.get("problem_id")
    user_query = data.get("query", "")

    review = tutor_service.review_query(problem_id=problem_id, user_query=user_query)
    return jsonify({
        "success": True,
        "data": review
    })
