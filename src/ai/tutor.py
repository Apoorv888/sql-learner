import logging
from typing import Any, Dict, List, Optional
from src.ai.gemini_client import GeminiClient, gemini_client
from src.ai.context_builder import ContextBuilder
from src.ai.prompt_templates import (
    HINT_PROMPT_TEMPLATE, ERROR_EXPLAIN_TEMPLATE,
    DEBUG_PROMPT_TEMPLATE, QUERY_REVIEW_TEMPLATE,
    CONCEPT_EXPLAIN_TEMPLATE
)
from src.ai.schemas import (
    HintResponse, ErrorExplanationResponse,
    DebugReasoningResponse, ConceptExplanationResponse,
    QueryReviewResponse
)
from src.services.problem_service import problem_service
from src.repositories.learner_repo import learner_repo

logger = logging.getLogger("sql_learner.tutor")

class AITutorService:
    """Core AI Socratic Tutor Service coordinating prompts, fallback heuristics, and persistence."""

    def __init__(self, client: GeminiClient = gemini_client):
        self.client = client

    def get_progressive_hint(
        self,
        problem_id: str,
        user_query: str,
        requested_level: int = 1,
        execution_signal: Optional[str] = None,
        user_id: str = "default_user"
    ) -> Dict[str, Any]:
        """Delivers a tiered Socratic hint (Tier 1: Concept, Tier 2: Clause focus, Tier 3: Structure)."""
        problem = problem_service.get_problem_details(problem_id)
        if not problem:
            return {
                "mode": "hint",
                "hint_level": requested_level,
                "concept": "General SQL",
                "message": "Problem details not found. Check your query syntax.",
                "socratic_question": "What is the problem asking you to extract?",
                "reveals_solution": False,
                "next_hint_level": 1
            }

        # Check if Gemini is available
        if self.client.is_available:
            weaknesses = [m["mistake_title"] for m in learner_repo.get_active_mistakes(user_id)]
            ctx = ContextBuilder.build_hint_context(
                problem=problem,
                user_query=user_query,
                hint_level=requested_level,
                execution_signal=execution_signal,
                known_weaknesses=weaknesses
            )
            prompt = HINT_PROMPT_TEMPLATE.format(**ctx)
            ai_res = self.client.generate_structured_response(prompt, HintResponse)
            if ai_res:
                return ai_res.model_dump()

        # Offline / Fallback Heuristic using Problem's tiered hints
        hints = problem.get("hints", [])
        idx = min(requested_level - 1, len(hints) - 1) if hints else 0
        hint_text = hints[idx] if hints else "Focus on identifying the required table and columns."
        next_level = requested_level + 1 if requested_level < len(hints) else requested_level

        return {
            "mode": "hint",
            "hint_level": requested_level,
            "concept": problem.get("topic_name", "SQL Reasoning"),
            "thought_process": "Providing curated progressive clue.",
            "socratic_question": "Think about the relational execution order: which clause processes data first?",
            "message": hint_text,
            "reveals_solution": False,
            "next_hint_level": next_level
        }

    def explain_error(
        self,
        problem_id: str,
        user_query: str,
        error_message: str,
        user_id: str = "default_user"
    ) -> Dict[str, Any]:
        """Explains SQL syntax or runtime error in simple Hinglish without revealing the fix."""
        problem = problem_service.get_problem_details(problem_id) or {}
        
        if self.client.is_available:
            ctx = ContextBuilder.build_error_context(
                problem=problem,
                user_query=user_query,
                error_message=error_message
            )
            prompt = ERROR_EXPLAIN_TEMPLATE.format(**ctx)
            ai_res = self.client.generate_structured_response(prompt, ErrorExplanationResponse)
            if ai_res:
                return ai_res.model_dump()

        # Fallback explanation
        from src.services.learner_service import LearnerMemoryService
        mistake = LearnerMemoryService.analyze_mistake_pattern(user_query, error_message)
        category = mistake["category"] if mistake else "SQL_ERROR"
        title = mistake["title"] if mistake else "Database error during execution"

        return {
            "mode": "explain_error",
            "error_category": category,
            "root_cause_hinglish": f"DuckDB ko query execute karte waqt issue mila: {error_message}",
            "why_it_happens": title,
            "guiding_question": "Clause ke syntax aur column names ko verify karein. Kya koi spelling ya execution order mistake hai?",
            "relational_step_involved": "Query Execution Pipeline"
        }

    def review_query(
        self,
        problem_id: str,
        user_query: str
    ) -> Dict[str, Any]:
        """Provides execution flow breakdown and takeaways for a correctly solved query."""
        problem = problem_service.get_problem_details(problem_id) or {}

        if self.client.is_available:
            prompt = QUERY_REVIEW_TEMPLATE.format(
                title=problem.get("title", "SQL Query"),
                learning_objective=problem.get("learning_objective", "Relational reasoning"),
                user_query=user_query
            )
            ai_res = self.client.generate_structured_response(prompt, QueryReviewResponse)
            if ai_res:
                return ai_res.model_dump()

        # Fallback review
        return {
            "mode": "review_query",
            "correctness_score": 100,
            "execution_flow": [
                "1. Scanned source dataset tables specified in the FROM / JOIN clauses.",
                "2. Applied row-level filters in the WHERE clause.",
                "3. Formed group buckets (if GROUP BY used) and evaluated HAVING conditions.",
                "4. Evaluated projections and computed aggregates in SELECT.",
                "5. Applied ORDER BY sorting and LIMIT bounds."
            ],
            "strengths": ["Clean relational logic", "Correct query output"],
            "optimization_tips": ["Ensure appropriate index coverage on filtered columns in production"],
            "learning_takeaway": problem.get("solution_explanation", "Great job solving this SQL challenge!")
        }

tutor_service = AITutorService()
