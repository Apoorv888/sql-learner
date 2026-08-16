import logging
from typing import Any, Dict, List, Optional
from src.repositories.session_repo import SessionRepository, session_repo
from src.repositories.learner_repo import LearnerRepository, learner_repo
from src.repositories.problem_repo import ProblemRepository, problem_repo

logger = logging.getLogger("sql_learner.session_service")

class SessionContinuityService:
    """Service for session continuity, draft queries, and end-of-session summaries."""

    def __init__(
        self,
        session_repository: SessionRepository = session_repo,
        learner_repository: LearnerRepository = learner_repo,
        problem_repository: ProblemRepository = problem_repo
    ):
        self.session_repo = session_repository
        self.learner_repo = learner_repository
        self.problem_repo = problem_repository

    def get_resume_state(self, user_id: str = "default_user") -> Dict[str, Any]:
        """Retrieves exact state to resume where the user left off."""
        active_sess = self.session_repo.start_or_get_active_session(user_id=user_id)
        learner_state = self.learner_repo.get_learner_state(user_id=user_id)
        last_summary = self.session_repo.get_last_session_summary(user_id=user_id)
        
        # Determine target problem ID
        problem_id = active_sess.get("active_problem_id") or learner_state.get("active_problem_id") or "prob_001_high_earners"
        
        problem_details = self.problem_repo.get_problem_by_id(problem_id)

        return {
            "session_id": active_sess["id"],
            "active_problem_id": problem_id,
            "problem_title": problem_details["title"] if problem_details else "Practice Workbench",
            "draft_query": active_sess.get("draft_query", ""),
            "learner_state": learner_state,
            "last_session_summary": last_summary
        }

    def record_event(self, session_id: str, event_type: str, problem_id: Optional[str] = None, payload: Optional[Dict[str, Any]] = None) -> None:
        """Logs an event and updates draft query if applicable."""
        self.session_repo.log_event(session_id, event_type, problem_id=problem_id, payload=payload)
        
        if event_type == "DRAFT_SAVE" and payload and "query" in payload:
            self.session_repo.save_draft_query(session_id, payload["query"], problem_id=problem_id)

    def close_and_summarize_session(self, session_id: str, user_id: str = "default_user") -> Dict[str, Any]:
        """Closes active session and generates a structured summary."""
        state = self.learner_repo.get_learner_state(user_id)
        topics = self.learner_repo.get_topic_progress(user_id)
        mistakes = self.learner_repo.get_active_mistakes(user_id)

        practiced_topics = [t["name"] for t in topics if t["total_attempts"] > 0]
        mastered_topics = [t["name"] for t in topics if t["mastery_status"] == "mastered"]
        weak_topics = [t["name"] for t in topics if t["mastery_status"] == "weak"]

        summary = {
            "session_id": session_id,
            "total_solved": state["total_solved"],
            "streak_days": state["current_streak"],
            "learning_score": state["learning_score"],
            "topics_practiced": practiced_topics or ["Fundamentals"],
            "concepts_mastered": mastered_topics or ["Initial query formulation"],
            "weak_concepts": weak_topics or ["Continue standard practice"],
            "active_traps_logged": [m["mistake_title"] for m in mistakes[:3]],
            "recommended_next_action": f"Continue from problem: {state.get('active_problem_id', 'prob_001_high_earners')}"
        }

        self.session_repo.close_session(session_id, summary)
        return summary

session_service = SessionContinuityService()
