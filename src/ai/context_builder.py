from typing import Any, Dict, List, Optional

class ContextBuilder:
    """Token-efficient context builder for AI tutor requests."""

    @staticmethod
    def format_schema_summary(schema_preview: Dict[str, Any]) -> str:
        """Formats a concise textual summary of table columns without sending huge datasets."""
        if not schema_preview:
            return "Schema: Standard tables available."
        
        lines = []
        for table, data in schema_preview.items():
            cols = [f"{c['name']} ({c['type']})" for c in data.get("columns", [])]
            lines.append(f"Table `{table}`: [{', '.join(cols)}]")
        return "\n".join(lines)

    @classmethod
    def build_hint_context(
        cls,
        problem: Dict[str, Any],
        user_query: str,
        hint_level: int,
        execution_signal: Optional[str] = None,
        known_weaknesses: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """Assembles prompt parameters for progressive hint requests."""
        schema_summary = cls.format_schema_summary(problem.get("schema_preview", {}))
        return {
            "title": problem.get("title", "SQL Challenge"),
            "learning_objective": problem.get("learning_objective", "Master SQL reasoning"),
            "dataset_id": problem.get("dataset_id", "company_hr"),
            "schema_summary": schema_summary,
            "user_query": user_query or "-- No query written yet --",
            "execution_signal": execution_signal or "Query not yet executed or in draft state.",
            "hint_level": min(3, max(1, hint_level)),
            "known_weaknesses": ", ".join(known_weaknesses) if known_weaknesses else "None recorded"
        }

    @classmethod
    def build_error_context(
        cls,
        problem: Dict[str, Any],
        user_query: str,
        error_message: str
    ) -> Dict[str, Any]:
        """Assembles prompt parameters for error explanation."""
        schema_summary = cls.format_schema_summary(problem.get("schema_preview", {}))
        return {
            "title": problem.get("title", "SQL Challenge"),
            "learning_objective": problem.get("learning_objective", "Understand SQL errors"),
            "schema_summary": schema_summary,
            "user_query": user_query,
            "error_message": error_message
        }
