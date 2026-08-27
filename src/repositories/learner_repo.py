import json
import logging
from datetime import datetime, date, timedelta
from typing import Any, Dict, List, Optional
from src.repositories.db import DatabaseManager, db_manager

logger = logging.getLogger("sql_learner.learner_repo")

class LearnerRepository:
    """Handles learner profile, topic progress, mistake logs, and score persistence."""

    def __init__(self, manager: DatabaseManager = db_manager):
        self.manager = manager

    def get_learner_state(self, user_id: str = "default_user") -> Dict[str, Any]:
        """Retrieves global learner state and streak data."""
        with self.manager.get_connection(read_only=True) as conn:
            row = conn.execute("""
                SELECT user_id, current_level, current_topic_id, active_problem_id,
                       total_solved, total_submissions, current_streak, learning_score, last_active_at
                FROM learner_state
                WHERE user_id = ?
            """, [user_id]).fetchone()

            if not row:
                return {
                    "user_id": user_id,
                    "current_level": 1,
                    "current_topic_id": "level_1_fundamentals",
                    "active_problem_id": None,
                    "total_solved": 0,
                    "total_submissions": 0,
                    "current_streak": 0,
                    "learning_score": 0,
                    "last_active_at": None
                }

            return {
                "user_id": row[0],
                "current_level": row[1],
                "current_topic_id": row[2],
                "active_problem_id": row[3],
                "total_solved": row[4],
                "total_submissions": row[5],
                "current_streak": row[6],
                "learning_score": row[7],
                "last_active_at": str(row[8]) if row[8] else None
            }

    def get_solved_problem_ids(self, user_id: str = "default_user") -> List[str]:
        """Retrieves all distinct problem IDs successfully solved by the user."""
        with self.manager.get_connection(read_only=True) as conn:
            rows = conn.execute("""
                SELECT DISTINCT problem_id
                FROM submissions
                WHERE user_id = ? AND status = 'PASSED'
            """, [user_id]).fetchall()
            return [r[0] for r in rows if r[0]]

    def update_learner_state(
        self,
        user_id: str = "default_user",
        active_problem_id: Optional[str] = None,
        current_topic_id: Optional[str] = None,
        increment_solved: bool = False,
        increment_submissions: bool = True,
        xp_gain: int = 10
    ) -> None:
        """Updates learner state after an activity."""
        with self.manager.get_connection() as conn:
            # Check last active date to update streak
            row = conn.execute("""
                SELECT current_streak, learning_score, last_active_at, current_level
                FROM learner_state
                WHERE user_id = ?
            """, [user_id]).fetchone()

            current_streak = row[0] if row else 0
            learning_score = row[1] if row else 0
            last_active = str(row[2]) if (row and row[2]) else None
            current_level = row[3] if row else 1
            
            today = date.today()
            if last_active:
                try:
                    last_date = datetime.fromisoformat(last_active[:10]).date()
                    if last_date == today:
                        current_streak = max(1, current_streak)
                    elif last_date == today - timedelta(days=1):
                        current_streak += 1
                    elif last_date < today - timedelta(days=1):
                        current_streak = 1
                except Exception:
                    current_streak = max(1, current_streak)
            else:
                current_streak = 1

            # Accurately compute unique solved problems and submissions from database
            solved_count_row = conn.execute(
                "SELECT COUNT(DISTINCT problem_id) FROM submissions WHERE user_id = ? AND status = 'PASSED'",
                [user_id]
            ).fetchone()
            total_solved = solved_count_row[0] if solved_count_row else 0

            subs_count_row = conn.execute(
                "SELECT COUNT(*) FROM submissions WHERE user_id = ?",
                [user_id]
            ).fetchone()
            total_subs = subs_count_row[0] if subs_count_row else 0

            new_score = learning_score + xp_gain

            # Update level according to solved milestones
            if total_solved >= 18:
                calc_level = 8
            elif total_solved >= 15:
                calc_level = 7
            elif total_solved >= 12:
                calc_level = 6
            elif total_solved >= 9:
                calc_level = 5
            elif total_solved >= 6:
                calc_level = 4
            elif total_solved >= 4:
                calc_level = 3
            elif total_solved >= 2:
                calc_level = 2
            else:
                calc_level = 1
            new_level = max(current_level, calc_level)

            conn.execute("""
                UPDATE learner_state SET
                    active_problem_id = COALESCE(?, active_problem_id),
                    current_topic_id = COALESCE(?, current_topic_id),
                    current_level = ?,
                    total_solved = ?,
                    total_submissions = ?,
                    current_streak = ?,
                    learning_score = ?,
                    last_active_at = CURRENT_TIMESTAMP
                WHERE user_id = ?
            """, [active_problem_id, current_topic_id, new_level, total_solved, total_subs, current_streak, new_score, user_id])

    def get_topic_progress(self, user_id: str = "default_user") -> List[Dict[str, Any]]:
        """Retrieves progress and mastery breakdown for each curriculum topic."""
        with self.manager.get_connection(read_only=True) as conn:
            rows = conn.execute("""
                SELECT t.id, t.level, t.name, t.slug, t.description,
                       COALESCE(p.total_attempts, 0),
                       COALESCE(p.success_count, 0),
                       COALESCE(p.hints_requested, 0),
                       COALESCE(p.accuracy_rate, 0.0),
                       COALESCE(p.mastery_status, 'not_started'),
                       p.last_practiced_at,
                       p.next_review_at
                FROM topics t
                LEFT JOIN learner_topic_progress p ON t.id = p.topic_id AND p.user_id = ?
                ORDER BY t.sort_order ASC
            """, [user_id]).fetchall()

            return [
                {
                    "topic_id": r[0],
                    "level": r[1],
                    "name": r[2],
                    "slug": r[3],
                    "description": r[4] or "",
                    "total_attempts": r[5],
                    "success_count": r[6],
                    "hints_requested": r[7],
                    "accuracy_rate": round(float(r[8]), 2),
                    "mastery_status": r[9],
                    "last_practiced_at": str(r[10]) if r[10] else None,
                    "next_review_at": str(r[11]) if r[11] else None
                }
                for r in rows
            ]

    def record_topic_attempt(
        self,
        topic_id: str,
        user_id: str = "default_user",
        passed: bool = False,
        hints_used: int = 0
    ) -> None:
        """Updates mastery stats and spaced repetition review interval for a topic."""
        with self.manager.get_connection() as conn:
            row = conn.execute("""
                SELECT total_attempts, success_count, hints_requested, srs_interval_days
                FROM learner_topic_progress
                WHERE user_id = ? AND topic_id = ?
            """, [user_id, topic_id]).fetchone()

            if not row:
                attempts = 1
                successes = 1 if passed else 0
                total_hints = hints_used
                srs_interval = 1
            else:
                attempts = row[0] + 1
                successes = row[1] + (1 if passed else 0)
                total_hints = row[2] + hints_used
                srs_interval = row[3] or 1

            accuracy = successes / attempts if attempts > 0 else 0.0
            
            # Determine Mastery Category
            if successes >= 3 and accuracy >= 0.8:
                mastery = "mastered"
                srs_interval = min(14, srs_interval * 2)
            elif accuracy >= 0.5:
                mastery = "learning"
                srs_interval = max(3, srs_interval)
            else:
                mastery = "weak"
                srs_interval = 1

            next_review = datetime.now() + timedelta(days=srs_interval)

            conn.execute("""
                INSERT INTO learner_topic_progress (
                    id, user_id, topic_id, total_attempts, success_count,
                    hints_requested, accuracy_rate, mastery_status,
                    last_practiced_at, next_review_at, srs_interval_days
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP, ?, ?)
                ON CONFLICT (id) DO UPDATE SET
                    total_attempts = excluded.total_attempts,
                    success_count = excluded.success_count,
                    hints_requested = excluded.hints_requested,
                    accuracy_rate = excluded.accuracy_rate,
                    mastery_status = excluded.mastery_status,
                    last_practiced_at = CURRENT_TIMESTAMP,
                    next_review_at = excluded.next_review_at,
                    srs_interval_days = excluded.srs_interval_days
            """, [
                f"prog_{topic_id}", user_id, topic_id, attempts, successes,
                total_hints, accuracy, mastery, next_review, srs_interval
            ])

    def log_mistake(
        self,
        mistake_category: str,
        mistake_title: str,
        topic_id: str,
        problem_id: str,
        query_snippet: str,
        user_id: str = "default_user"
    ) -> None:
        """Logs or increments a recurring mistake pattern."""
        mistake_id = f"mst_{user_id}_{mistake_category.lower()}"
        with self.manager.get_connection() as conn:
            row = conn.execute("SELECT occurrence_count FROM mistakes WHERE id = ?", [mistake_id]).fetchone()
            if row:
                conn.execute("""
                    UPDATE mistakes SET
                        occurrence_count = occurrence_count + 1,
                        query_snippet = ?,
                        problem_id = ?,
                        topic_id = ?,
                        last_seen_at = CURRENT_TIMESTAMP,
                        status = 'active'
                    WHERE id = ?
                """, [query_snippet[:500], problem_id, topic_id, mistake_id])
            else:
                conn.execute("""
                    INSERT INTO mistakes (
                        id, user_id, topic_id, problem_id, mistake_category,
                        mistake_title, query_snippet, occurrence_count, status
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, 1, 'active')
                """, [
                    mistake_id, user_id, topic_id, problem_id,
                    mistake_category, mistake_title, query_snippet[:500]
                ])

    def get_active_mistakes(self, user_id: str = "default_user") -> List[Dict[str, Any]]:
        """Retrieves active recurring mistakes for diagnostics."""
        with self.manager.get_connection(read_only=True) as conn:
            rows = conn.execute("""
                SELECT id, topic_id, problem_id, mistake_category, mistake_title,
                       query_snippet, occurrence_count, status, last_seen_at
                FROM mistakes
                WHERE user_id = ? AND status = 'active'
                ORDER BY occurrence_count DESC, last_seen_at DESC
                LIMIT 10
            """, [user_id]).fetchall()

            return [
                {
                    "id": r[0],
                    "topic_id": r[1],
                    "problem_id": r[2],
                    "mistake_category": r[3],
                    "mistake_title": r[4],
                    "query_snippet": r[5],
                    "occurrence_count": r[6],
                    "status": r[7],
                    "last_seen_at": str(r[8])
                }
                for r in rows
            ]

learner_repo = LearnerRepository()
