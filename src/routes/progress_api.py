from flask import Blueprint, jsonify, request
from src.services.learner_service import learner_service
from src.repositories.problem_repo import problem_repo

progress_api = Blueprint("progress_api", __name__, url_prefix="/api/progress")

@progress_api.route("", methods=["GET"])
def get_progress():
    """Retrieve full learner progress, topic mastery, and active mistake diagnostics."""
    user_id = request.args.get("user_id", "default_user")
    overview = learner_service.get_progress_overview(user_id=user_id)
    
    # Also attach recommendations placeholder or weak topic queue
    overview["recommendations"] = [
        {
            "problem_id": "prob_001_high_earners",
            "title": "High Earning Engineers",
            "reason": "Fundamentals Foundation Workout"
        },
        {
            "problem_id": "prob_006_dept_headcount",
            "title": "Department Headcount",
            "reason": "Practice aggregation with GROUP BY"
        },
        {
            "problem_id": "prob_007_avg_salary_having",
            "title": "High Average Salary Departments",
            "reason": "Master HAVING vs WHERE execution timing"
        }
    ]
    
    return jsonify(overview)
