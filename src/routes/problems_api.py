from flask import Blueprint, jsonify, request
from src.services.problem_service import problem_service

problems_api = Blueprint("problems_api", __name__, url_prefix="/api/problems")

@problems_api.route("", methods=["GET"])
def list_problems():
    """List all problems with optional query filters."""
    topic_id = request.args.get("topic")
    difficulty = request.args.get("difficulty")
    problems = problem_service.list_problems(topic_id=topic_id, difficulty=difficulty)
    return jsonify({
        "success": True,
        "count": len(problems),
        "data": problems
    })

@problems_api.route("/<problem_id>", methods=["GET"])
def get_problem(problem_id: str):
    """Retrieve detailed problem specification, description, and dataset schema."""
    problem = problem_service.get_problem_details(problem_id)
    if not problem:
        return jsonify({
            "success": False,
            "error": {"code": "PROBLEM_NOT_FOUND", "message": f"Problem '{problem_id}' does not exist."}
        }), 404

    return jsonify({
        "success": True,
        "data": problem
    })

@problems_api.route("/topics", methods=["GET"])
def list_topics():
    """Retrieve all curriculum topics."""
    topics = problem_service.list_topics()
    return jsonify({
        "success": True,
        "count": len(topics),
        "data": topics
    })
