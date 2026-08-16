from src.ai.schemas import HintResponse, ErrorExplanationResponse, QueryReviewResponse

def test_hint_response_schema_validation():
    """Verifies that valid JSON correctly parses into HintResponse."""
    data = {
        "mode": "hint",
        "hint_level": 1,
        "concept": "WHERE vs HAVING",
        "thought_process": "User is filtering an aggregate inside WHERE",
        "socratic_question": "Does WHERE operate before or after groups are formed?",
        "message": "WHERE clause rows filter karta hai, groups filter karne ke liye HAVING use karein.",
        "reveals_solution": False,
        "next_hint_level": 2
    }
    hint = HintResponse.model_validate(data)
    assert hint.hint_level == 1
    assert hint.reveals_solution is False
    assert "HAVING" in hint.concept

def test_error_explanation_schema_validation():
    """Verifies error explanation schema structure."""
    data = {
        "mode": "explain_error",
        "error_category": "AGGREGATE_IN_WHERE",
        "root_cause_hinglish": "WHERE clause mein aggregate function allow nahi hota.",
        "why_it_happens": "Execution order mein WHERE pehle execute hota hai.",
        "guiding_question": "Grouped results ke liye kaunsa clause use hota hai?",
        "relational_step_involved": "WHERE vs HAVING"
    }
    err = ErrorExplanationResponse.model_validate(data)
    assert err.error_category == "AGGREGATE_IN_WHERE"
    assert "WHERE" in err.root_cause_hinglish
