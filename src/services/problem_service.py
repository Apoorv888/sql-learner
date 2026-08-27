import logging
from typing import Any, Dict, List, Optional
from src.repositories.problem_repo import ProblemRepository, problem_repo
from src.services.sql_engine import SQLExecutionService

logger = logging.getLogger("sql_learner.problem_service")

class ProblemService:
    """Business logic service for problems, curriculum, and dataset schema views."""

    def __init__(self, repo: ProblemRepository = problem_repo):
        self.repo = repo

    def list_problems(self, topic_id: Optional[str] = None, difficulty: Optional[str] = None) -> List[Dict[str, Any]]:
        """Returns catalog problem summaries."""
        return self.repo.get_all_problems(topic_id=topic_id, difficulty=difficulty)

    def get_problem_details(self, problem_id: str) -> Optional[Dict[str, Any]]:
        """Returns problem full details enriched with dataset schema structure, preview, and next/prev navigation."""
        problem = self.repo.get_problem_by_id(problem_id)
        if not problem:
            return None

        # Fetch schema preview for the problem's dataset
        dataset_id = problem.get("dataset_id", "company_hr")
        try:
            schema_preview = SQLExecutionService.get_dataset_schema_preview(dataset_id)
            problem["schema_preview"] = schema_preview
        except Exception as e:
            logger.warning("Could not load schema preview for dataset %s: %s", dataset_id, e)
            problem["schema_preview"] = {}

        # Add next and previous problem references
        problem["next_problem"] = self.get_next_problem(problem["id"])
        problem["prev_problem"] = self.get_prev_problem(problem["id"])

        return problem

    def get_next_problem(self, current_problem_id: str) -> Optional[Dict[str, Any]]:
        """Returns the next sequential problem in the curriculum."""
        all_problems = self.repo.get_all_problems()
        for idx, prob in enumerate(all_problems):
            if prob["id"] == current_problem_id or prob.get("slug") == current_problem_id:
                if idx + 1 < len(all_problems):
                    next_p = all_problems[idx + 1]
                    return {
                        "id": next_p["id"],
                        "title": next_p["title"],
                        "difficulty": next_p["difficulty"],
                        "topic_name": next_p.get("topic_name", "SQL")
                    }
                return None
        return None

    def get_prev_problem(self, current_problem_id: str) -> Optional[Dict[str, Any]]:
        """Returns the previous sequential problem in the curriculum."""
        all_problems = self.repo.get_all_problems()
        for idx, prob in enumerate(all_problems):
            if prob["id"] == current_problem_id or prob.get("slug") == current_problem_id:
                if idx > 0:
                    prev_p = all_problems[idx - 1]
                    return {
                        "id": prev_p["id"],
                        "title": prev_p["title"],
                        "difficulty": prev_p["difficulty"],
                        "topic_name": prev_p.get("topic_name", "SQL")
                    }
                return None
        return None

    def list_topics(self) -> List[Dict[str, Any]]:
        """Returns curriculum topics list."""
        return self.repo.get_all_topics()

problem_service = ProblemService()
