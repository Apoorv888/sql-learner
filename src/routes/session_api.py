from flask import Blueprint, jsonify, request
from src.services.session_service import session_service
from src.repositories.session_repo import session_repo

session_api = Blueprint("session_api", __name__, url_prefix="/api/sessions")

@session_api.route("/start", methods=["POST"])
def start_session():
    """Start or get active session for user."""
    data = request.get_json() or {}
    user_id = data.get("user_id", "default_user")
    problem_id = data.get("problem_id")
    sess = session_repo.start_or_get_active_session(user_id=user_id, problem_id=problem_id)
    return jsonify({
        "success": True,
        "data": sess
    })

@session_api.route("/resume", methods=["GET"])
def resume_session():
    """Resume last state, draft query, and context."""
    user_id = request.args.get("user_id", "default_user")
    state = session_service.get_resume_state(user_id=user_id)
    return jsonify(state)

@session_api.route("/event", methods=["POST"])
def log_event():
    """Log an interaction event and auto-save draft SQL."""
    data = request.get_json() or {}
    session_id = data.get("session_id")
    event_type = data.get("event_type", "UNKNOWN")
    problem_id = data.get("problem_id")
    payload = data.get("payload", {})

    if not session_id:
        return jsonify({"success": False, "error": {"message": "session_id required"}}), 400

    session_service.record_event(session_id, event_type, problem_id=problem_id, payload=payload)
    return jsonify({"success": True})

@session_api.route("/end", methods=["POST"])
def end_session():
    """Close active session and return structured summary."""
    data = request.get_json() or {}
    session_id = data.get("session_id")
    user_id = data.get("user_id", "default_user")

    if not session_id:
        return jsonify({"success": False, "error": {"message": "session_id required"}}), 400

    summary = session_service.close_and_summarize_session(session_id, user_id=user_id)
    return jsonify({
        "success": True,
        "data": summary
    })

@session_api.route("/history", methods=["GET"])
def get_session_history():
    """Retrieve chronological session logs and summaries."""
    user_id = request.args.get("user_id", "default_user")
    history = session_repo.get_all_sessions(user_id=user_id)
    return jsonify({
        "success": True,
        "count": len(history),
        "data": history
    })
