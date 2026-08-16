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
        """Returns problem full details enriched with dataset schema structure and preview."""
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

        return problem

    def list_topics(self) -> List[Dict[str, Any]]:
        """Returns curriculum topics list."""
        return self.repo.get_all_topics()

problem_service = ProblemService()
