import logging
from datetime import datetime
from typing import Any, Dict, List, Optional
from src.repositories.problem_repo import ProblemRepository, problem_repo
from src.repositories.learner_repo import LearnerRepository, learner_repo
from src.repositories.session_repo import SessionRepository, session_repo

logger = logging.getLogger("sql_learner.recommendation")

class RecommendationService:
    """Intelligent recommendation engine using Spaced Repetition (SRS) and weakness tracking."""

    def __init__(
        self,
        problem_repository: ProblemRepository = problem_repo,
        learner_repository: LearnerRepository = learner_repo,
        session_repository: SessionRepository = session_repo
    ):
        self.problem_repo = problem_repository
        self.learner_repo = learner_repository
        self.session_repo = session_repository

    def generate_recommended_queue(self, user_id: str = "default_user", limit: int = 4) -> List[Dict[str, Any]]:
        """Generates an explainable queue of next practice problems."""
        all_problems = self.problem_repo.get_all_problems()
        topics_progress = {t["topic_id"]: t for t in self.learner_repo.get_topic_progress(user_id)}
        active_mistakes = self.learner_repo.get_active_mistakes(user_id)
        learner_state = self.learner_repo.get_learner_state(user_id)
        last_session = self.session_repo.get_last_session_summary(user_id)
        solved_ids = set(self.learner_repo.get_solved_problem_ids(user_id))

        recommendations = []
        seen_problem_ids = set()

        # 1. Unfinished problem from last session (only if not already solved)
        if last_session and last_session.get("active_problem_id"):
            pid = last_session["active_problem_id"]
            if pid not in solved_ids:
                prob = self.problem_repo.get_problem_by_id(pid)
                if prob and pid not in seen_problem_ids:
                    recommendations.append({
                        "problem_id": pid,
                        "title": prob["title"],
                        "difficulty": prob["difficulty"],
                        "topic_name": prob.get("topic_name", "SQL"),
                        "reason": "Resume unfinished problem from your previous session",
                        "priority": 1
                    })
                    seen_problem_ids.add(pid)

        # 2. Spaced Repetition (SRS) Review Due
        now_str = datetime.now().isoformat()
        for topic_id, prog in topics_progress.items():
            if prog.get("next_review_at") and prog["next_review_at"] <= now_str:
                matching = [p for p in all_problems if p.get("topic_id") == topic_id and p["id"] not in seen_problem_ids]
                if matching:
                    target_p = matching[0]
                    recommendations.append({
                        "problem_id": target_p["id"],
                        "title": target_p["title"],
                        "difficulty": target_p["difficulty"],
                        "topic_name": prog["name"],
                        "reason": f"Spaced Repetition Review ({prog['name']})",
                        "priority": 2
                    })
                    seen_problem_ids.add(target_p["id"])

        # 3. Weak Topic Drill
        weak_topics = [t for t in topics_progress.values() if t.get("mastery_status") == "weak"]
        for wt in weak_topics:
            matching = [p for p in all_problems if p.get("topic_id") == wt["topic_id"] and p["id"] not in seen_problem_ids]
            if matching:
                target_p = matching[0]
                recommendations.append({
                    "problem_id": target_p["id"],
                    "title": target_p["title"],
                    "difficulty": target_p["difficulty"],
                    "topic_name": wt["name"],
                    "reason": f"Strengthen identified weakness in {wt['name']}",
                    "priority": 3
                })
                seen_problem_ids.add(target_p["id"])

        # 4. Recurring Mistake Targeted Practice
        if active_mistakes and len(recommendations) < limit:
            top_mistake = active_mistakes[0]
            matching = [p for p in all_problems if p.get("topic_id") == top_mistake.get("topic_id") and p["id"] not in seen_problem_ids]
            if matching:
                target_p = matching[0]
                recommendations.append({
                    "problem_id": target_p["id"],
                    "title": target_p["title"],
                    "difficulty": target_p["difficulty"],
                    "topic_name": target_p.get("topic_name", "SQL"),
                    "reason": f"Targeted practice to eliminate recurring trap: '{top_mistake['mistake_category']}'",
                    "priority": 4
                })
                seen_problem_ids.add(target_p["id"])

        # 5. Curriculum Progression Fallback (prioritize unsolved problems)
        if len(recommendations) < limit:
            # First add unsolved problems in sequence
            for p in all_problems:
                if p["id"] not in seen_problem_ids and p["id"] not in solved_ids:
                    recommendations.append({
                        "problem_id": p["id"],
                        "title": p["title"],
                        "difficulty": p["difficulty"],
                        "topic_name": p.get("topic_name", "SQL"),
                        "reason": f"Next curriculum step ({p.get('topic_name', 'Fundamentals')})",
                        "priority": 5
                    })
                    seen_problem_ids.add(p["id"])
                    if len(recommendations) >= limit:
                        break

        # If still under limit (e.g. user solved all problems), include any remaining problems
        if len(recommendations) < limit:
            for p in all_problems:
                if p["id"] not in seen_problem_ids:
                    recommendations.append({
                        "problem_id": p["id"],
                        "title": p["title"],
                        "difficulty": p["difficulty"],
                        "topic_name": p.get("topic_name", "SQL"),
                        "reason": f"Revision practice ({p.get('topic_name', 'Fundamentals')})",
                        "priority": 6
                    })
                    seen_problem_ids.add(p["id"])
                    if len(recommendations) >= limit:
                        break

        return recommendations[:limit]

recommendation_service = RecommendationService()
