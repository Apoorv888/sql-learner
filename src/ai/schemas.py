from typing import List, Optional
from pydantic import BaseModel, Field

class HintResponse(BaseModel):
    """Tiered progressive Socratic hint contract."""
    mode: str = "hint"
    hint_level: int = Field(..., description="Current hint level (1, 2, or 3)")
    concept: str = Field(..., description="SQL concept focus, e.g., WHERE vs HAVING")
    thought_process: str = Field(..., description="Tutor internal pedagogical reasoning")
    socratic_question: str = Field(..., description="Probing question prompting the user to reason")
    message: str = Field(..., description="Targeted clue in friendly Hinglish/English")
    reveals_solution: bool = Field(default=False, description="Strict guard: must remain FALSE")
    next_hint_level: int = Field(..., description="Next hint level available")

class ErrorExplanationResponse(BaseModel):
    """Diagnostic explanation for SQL errors in simple Hinglish."""
    mode: str = "explain_error"
    error_category: str = Field(..., description="e.g. AGGREGATE_IN_WHERE, BINDER_ERROR")
    root_cause_hinglish: str = Field(..., description="Clear explanation in intuitive Hinglish")
    why_it_happens: str = Field(..., description="Underlying relational reason")
    guiding_question: str = Field(..., description="Question to help user spot the fix")
    relational_step_involved: str = Field(..., description="e.g. WHERE vs HAVING execution order")

class DebugReasoningResponse(BaseModel):
    """Socratic debugging interaction when query produces wrong output."""
    mode: str = "debug"
    relational_grain_check: str = Field(..., description="Analysis of row grain vs group grain")
    socratic_probing_questions: List[str] = Field(..., description="Questions to guide user debugging")
    intermediate_thought: str = Field(..., description="Relational pipeline inspection tip")
    actionable_hint: str = Field(..., description="Non-code structural suggestion")

class ConceptExplanationResponse(BaseModel):
    """In-depth SQL concept breakdown with execution flow."""
    mode: str = "explain_concept"
    concept_title: str
    simple_analogy_hinglish: str
    execution_pipeline_breakdown: List[str]
    common_traps: List[str]
    takeaway: str

class QueryReviewResponse(BaseModel):
    """Post-solve pedagogical critique and execution pipeline explanation."""
    mode: str = "review_query"
    correctness_score: int = 100
    execution_flow: List[str] = Field(..., description="Step by step execution breakdown")
    strengths: List[str]
    optimization_tips: List[str]
    learning_takeaway: str

class SessionSummaryAIResponse(BaseModel):
    """Structured AI summary for learning session wrap-up."""
    mode: str = "session_summary"
    topics_practiced: List[str]
    concepts_mastered: List[str]
    weak_concepts: List[str]
    encouragement: str
