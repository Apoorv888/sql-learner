import re
import logging
from typing import Any, Dict, List, Optional
from src.repositories.learner_repo import LearnerRepository, learner_repo

logger = logging.getLogger("sql_learner.learner_service")

class LearnerMemoryService:
    """Business logic service for learner scoring, mistake diagnostics, and mastery updates."""

    def __init__(self, repo: LearnerRepository = learner_repo):
        self.repo = repo

    @staticmethod
    def analyze_mistake_pattern(query: str, error_message: Optional[str] = None) -> Optional[Dict[str, str]]:
        """Identifies structural and conceptual mistake patterns from the user query and runtime error."""
        q_upper = query.upper()

        # 1. Aggregate in WHERE clause
        if re.search(r"\bWHERE\b.*?\b(AVG|SUM|COUNT|MIN|MAX)\s*\(", q_upper, re.DOTALL):
            return {
                "category": "AGGREGATE_IN_WHERE",
                "title": "Filtered aggregate function in WHERE clause (use HAVING instead)"
            }

        # 2. Comparing with NULL using equality operators
        if re.search(r"(=|!=|<>)\s*NULL\b", q_upper):
            return {
                "category": "NULL_INEQUALITY",
                "title": "Used '=' or '!=' with NULL (use IS NULL / IS NOT NULL)"
            }

        # 3. DuckDB Binder error for non-aggregate grouping
        if error_message and ("must appear in the GROUP BY clause" in error_message or "not in GROUP BY" in error_message.lower()):
            return {
                "category": "NON_AGGREGATE_IN_SELECT",
                "title": "Selected un-aggregated column not present in GROUP BY"
            }

        # 4. DuckDB Binder error for missing column / typo
        if error_message and "Referenced column" in error_message and "does not exist" in error_message:
            return {
                "category": "COLUMN_NOT_FOUND",
                "title": "Referenced invalid column name or alias typo"
            }

        # 5. Join without ON or Cartesian issue
        if "JOIN" in q_upper and not re.search(r"\bJOIN\b.*?\bON\b", q_upper, re.DOTALL) and "CROSS JOIN" not in q_upper and "NATURAL JOIN" not in q_upper:
            return {
                "category": "JOIN_MISSING_ON",
                "title": "JOIN used without ON condition (Cartesian trap)"
            }

        # 6. Syntax error fallback
        if error_message and ("syntax error" in error_message.lower() or "parser" in error_message.lower()):
            return {
                "category": "SYNTAX_ERROR",
                "title": "SQL Syntax parse error"
            }

        return None

    def process_submission_result(
        self,
        problem_id: str,
        topic_id: str,
        user_query: str,
        passed: bool,
        error_message: Optional[str] = None,
        hints_used: int = 0,
        xp_gain: Optional[int] = None,
        user_id: str = "default_user"
    ) -> Optional[Dict[str, str]]:
        """Updates learner state and registers any detected mistake patterns."""
        if xp_gain is None:
            xp_gain = 30 if passed else 5

        self.repo.update_learner_state(
            user_id=user_id,
            active_problem_id=problem_id,
            current_topic_id=topic_id,
            increment_solved=passed,
            increment_submissions=True,
            xp_gain=xp_gain
        )

        self.repo.record_topic_attempt(
            topic_id=topic_id,
            user_id=user_id,
            passed=passed,
            hints_used=hints_used
        )

        detected_mistake = None
        if not passed:
            detected_mistake = self.analyze_mistake_pattern(user_query, error_message)
            if detected_mistake:
                self.repo.log_mistake(
                    mistake_category=detected_mistake["category"],
                    mistake_title=detected_mistake["title"],
                    topic_id=topic_id,
                    problem_id=problem_id,
                    query_snippet=user_query,
                    user_id=user_id
                )

        return detected_mistake

    def get_progress_overview(self, user_id: str = "default_user") -> Dict[str, Any]:
        """Gathers full learner progress, mastery levels, and mistake logs."""
        state = self.repo.get_learner_state(user_id)
        topics = self.repo.get_topic_progress(user_id)
        mistakes = self.repo.get_active_mistakes(user_id)

        return {
            "learner_state": state,
            "topics": topics,
            "mistakes": mistakes
        }

learner_service = LearnerMemoryService()
