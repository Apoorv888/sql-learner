import logging
from flask import Blueprint, render_template, request, redirect, url_for, jsonify

logger = logging.getLogger("sql_learner.views")
views_bp = Blueprint("views", __name__)

@views_bp.route("/")
def index():
    """Dashboard homepage."""
    return render_template("index.html")

@views_bp.route("/workbench")
@views_bp.route("/workbench/<problem_id>")
def workbench(problem_id=None):
    """Problem practice and AI tutor workbench."""
    return render_template("workbench.html", problem_id=problem_id)

@views_bp.route("/progress")
def progress():
    """Mastery analytics and mistake tracking view."""
    return render_template("progress.html")

@views_bp.route("/history")
def history():
    """Session history timeline view."""
    return render_template("history.html")

@views_bp.route("/interview")
def interview():
    """Mock interview practice view."""
    return render_template("interview.html")
