import json
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional
from config import config
from src.repositories.db import DatabaseManager, db_manager

logger = logging.getLogger("sql_learner.problem_repo")

class ProblemRepository:
    """Handles problem persistence and querying in DuckDB."""

    def __init__(self, manager: DatabaseManager = db_manager):
        self.manager = manager

    def sync_problems_from_catalog(self, catalog_path: Optional[Path] = None) -> int:
        """Loads problems from catalog.json into the DuckDB problems table."""
        path = catalog_path or (config.BASE_DIR / "problems/catalog.json")
        if not path.exists():
            logger.warning("Problem catalog not found at %s", path)
            return 0

        with open(path, "r", encoding="utf-8") as f:
            problems = json.load(f)

        count = 0
        with self.manager.get_connection() as conn:
            for p in problems:
                exists = conn.execute("SELECT COUNT(*) FROM problems WHERE id = ?", [p["id"]]).fetchone()[0]
                hints_str = json.dumps(p.get("hints_json", []))
                
                if exists == 0:
                    conn.execute("""
                        INSERT INTO problems (
                            id, title, slug, topic_id, subtopic_id, difficulty, dataset_id,
                            description, learning_objective, expected_sql, order_matters,
                            column_order_matters, hints_json, solution_explanation
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, [
                        p["id"], p["title"], p["slug"], p.get("topic_id"), p.get("subtopic_id"),
                        p["difficulty"], p["dataset_id"], p["description"], p["learning_objective"],
                        p["expected_sql"], p.get("order_matters", False),
                        p.get("column_order_matters", False), hints_str,
                        p.get("solution_explanation", "")
                    ])
                    count += 1
                else:
                    # Update existing problem definition if changed
                    conn.execute("""
                        UPDATE problems SET
                            title = ?, slug = ?, topic_id = ?, subtopic_id = ?, difficulty = ?,
                            dataset_id = ?, description = ?, learning_objective = ?, expected_sql = ?,
                            order_matters = ?, column_order_matters = ?, hints_json = ?, solution_explanation = ?
                        WHERE id = ?
                    """, [
                        p["title"], p["slug"], p.get("topic_id"), p.get("subtopic_id"),
                        p["difficulty"], p["dataset_id"], p["description"], p["learning_objective"],
                        p["expected_sql"], p.get("order_matters", False),
                        p.get("column_order_matters", False), hints_str,
                        p.get("solution_explanation", ""), p["id"]
                    ])
        logger.info("Synced %d new problems from catalog.", count)
        return count

    def get_all_problems(self, topic_id: Optional[str] = None, difficulty: Optional[str] = None) -> List[Dict[str, Any]]:
        """Retrieves problem summaries with optional filters."""
        query = """
            SELECT p.id, p.title, p.slug, p.topic_id, t.name as topic_name, p.difficulty,
                   p.dataset_id, p.learning_objective, p.order_matters
            FROM problems p
            LEFT JOIN topics t ON p.topic_id = t.id
            WHERE 1=1
        """
        params: List[Any] = []
        if topic_id:
            query += " AND p.topic_id = ?"
            params.append(topic_id)
        if difficulty:
            query += " AND p.difficulty = ?"
            params.append(difficulty)

        query += " ORDER BY p.id ASC"

        with self.manager.get_connection(read_only=True) as conn:
            rows = conn.execute(query, params).fetchall()
            return [
                {
                    "id": r[0],
                    "title": r[1],
                    "slug": r[2],
                    "topic_id": r[3],
                    "topic_name": r[4],
                    "difficulty": r[5],
                    "dataset_id": r[6],
                    "learning_objective": r[7],
                    "order_matters": bool(r[8])
                }
                for r in rows
            ]

    def get_problem_by_id(self, problem_id: str) -> Optional[Dict[str, Any]]:
        """Retrieves full details for a specific problem."""
        with self.manager.get_connection(read_only=True) as conn:
            row = conn.execute("""
                SELECT p.id, p.title, p.slug, p.topic_id, t.name as topic_name, p.subtopic_id,
                       p.difficulty, p.dataset_id, p.description, p.learning_objective,
                       p.expected_sql, p.order_matters, p.column_order_matters,
                       p.hints_json, p.solution_explanation
                FROM problems p
                LEFT JOIN topics t ON p.topic_id = t.id
                WHERE p.id = ? OR p.slug = ?
            """, [problem_id, problem_id]).fetchone()

            if not row:
                return None

            hints = json.loads(row[13]) if isinstance(row[13], str) else row[13]

            return {
                "id": row[0],
                "title": row[1],
                "slug": row[2],
                "topic_id": row[3],
                "topic_name": row[4],
                "subtopic_id": row[5],
                "difficulty": row[6],
                "dataset_id": row[7],
                "description": row[8],
                "learning_objective": row[9],
                "expected_sql": row[10],
                "order_matters": bool(row[11]),
                "column_order_matters": bool(row[12]),
                "hints": hints or [],
                "hints_count": len(hints or []),
                "solution_explanation": row[14]
            }

    def get_all_topics(self) -> List[Dict[str, Any]]:
        """Retrieves all 8 curriculum levels with sort ordering."""
        with self.manager.get_connection(read_only=True) as conn:
            rows = conn.execute("""
                SELECT id, level, name, slug, description, prerequisites, sort_order
                FROM topics
                ORDER BY sort_order ASC
            """).fetchall()

            return [
                {
                    "id": r[0],
                    "level": r[1],
                    "name": r[2],
                    "slug": r[3],
                    "description": r[4],
                    "prerequisites": json.loads(r[5]) if isinstance(r[5], str) else r[5],
                    "sort_order": r[6]
                }
                for r in rows
            ]

problem_repo = ProblemRepository()
