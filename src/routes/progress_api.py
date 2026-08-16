from flask import Blueprint, jsonify, request
from src.services.learner_service import learner_service
from src.repositories.problem_repo import problem_repo

from src.services.recommendation_service import recommendation_service

progress_api = Blueprint("progress_api", __name__, url_prefix="/api/progress")

@progress_api.route("", methods=["GET"])
def get_progress():
    """Retrieve full learner progress, topic mastery, and active mistake diagnostics."""
    user_id = request.args.get("user_id", "default_user")
    overview = learner_service.get_progress_overview(user_id=user_id)
    overview["recommendations"] = recommendation_service.generate_recommended_queue(user_id=user_id)
    return jsonify(overview)
