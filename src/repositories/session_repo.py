import json
import uuid
import logging
from datetime import datetime
from typing import Any, Dict, List, Optional
from src.repositories.db import DatabaseManager, db_manager

logger = logging.getLogger("sql_learner.session_repo")

class SessionRepository:
    """Handles session tracking, resume states, event logs, and summary persistence."""

    def __init__(self, manager: DatabaseManager = db_manager):
        self.manager = manager

    def start_or_get_active_session(self, user_id: str = "default_user", problem_id: Optional[str] = None) -> Dict[str, Any]:
        """Finds the current active session or creates a new one."""
        with self.manager.get_connection() as conn:
            row = conn.execute("""
                SELECT id, user_id, started_at, status, active_problem_id, draft_query
                FROM sessions
                WHERE user_id = ? AND status = 'active'
                ORDER BY started_at DESC
                LIMIT 1
            """, [user_id]).fetchone()

            if row:
                session_id = row[0]
                # Update problem if provided
                if problem_id and problem_id != row[4]:
                    conn.execute("UPDATE sessions SET active_problem_id = ? WHERE id = ?", [problem_id, session_id])
                return {
                    "id": session_id,
                    "user_id": row[1],
                    "started_at": str(row[2]),
                    "status": row[3],
                    "active_problem_id": problem_id or row[4],
                    "draft_query": row[5] or ""
                }

            # Create new session
            new_id = f"sess_{uuid.uuid4().hex[:12]}"
            conn.execute("""
                INSERT INTO sessions (id, user_id, started_at, status, active_problem_id, draft_query)
                VALUES (?, ?, CURRENT_TIMESTAMP, 'active', ?, '')
            """, [new_id, user_id, problem_id])

            return {
                "id": new_id,
                "user_id": user_id,
                "started_at": str(datetime.now()),
                "status": "active",
                "active_problem_id": problem_id,
                "draft_query": ""
            }

    def save_draft_query(self, session_id: str, query: str, problem_id: Optional[str] = None) -> None:
        """Saves current workbench draft query."""
        with self.manager.get_connection() as conn:
            conn.execute("""
                UPDATE sessions SET
                    draft_query = ?,
                    active_problem_id = COALESCE(?, active_problem_id)
                WHERE id = ?
            """, [query, problem_id, session_id])

    def log_event(self, session_id: str, event_type: str, problem_id: Optional[str] = None, payload: Optional[Dict[str, Any]] = None) -> None:
        """Logs an event inside the session timeline."""
        payload_str = json.dumps(payload or {})
        with self.manager.get_connection() as conn:
            # Using nextval from sequence
            conn.execute("""
                INSERT INTO session_events (id, session_id, event_type, problem_id, payload_json)
                VALUES (nextval('seq_session_events_id'), ?, ?, ?, ?)
            """, [session_id, event_type, problem_id, payload_str])

    def close_session(self, session_id: str, summary_data: Dict[str, Any]) -> None:
        """Closes session and persists generated structured summary."""
        summary_str = json.dumps(summary_data)
        with self.manager.get_connection() as conn:
            conn.execute("""
                UPDATE sessions SET
                    status = 'completed',
                    ended_at = CURRENT_TIMESTAMP,
                    summary_json = ?
                WHERE id = ?
            """, [summary_str, session_id])

    def get_last_session_summary(self, user_id: str = "default_user") -> Optional[Dict[str, Any]]:
        """Retrieves the most recent closed session summary."""
        with self.manager.get_connection(read_only=True) as conn:
            row = conn.execute("""
                SELECT id, started_at, ended_at, summary_json, active_problem_id
                FROM sessions
                WHERE user_id = ? AND summary_json IS NOT NULL
                ORDER BY ended_at DESC
                LIMIT 1
            """, [user_id]).fetchone()

            if not row:
                return None

            summary = json.loads(row[3]) if isinstance(row[3], str) else row[3]
            return {
                "session_id": row[0],
                "started_at": str(row[1]),
                "ended_at": str(row[2]),
                "summary": summary,
                "active_problem_id": row[4]
            }

    def get_all_sessions(self, user_id: str = "default_user") -> List[Dict[str, Any]]:
        """Retrieves chronological list of sessions."""
        with self.manager.get_connection(read_only=True) as conn:
            rows = conn.execute("""
                SELECT id, started_at, ended_at, status, active_problem_id, summary_json
                FROM sessions
                WHERE user_id = ?
                ORDER BY started_at DESC
                LIMIT 30
            """, [user_id]).fetchall()

            return [
                {
                    "id": r[0],
                    "started_at": str(r[1]),
                    "ended_at": str(r[2]) if r[2] else None,
                    "status": r[3],
                    "active_problem_id": r[4],
                    "summary": json.loads(r[5]) if r[5] else None
                }
                for r in rows
            ]

session_repo = SessionRepository()
