from src.services.recommendation_service import RecommendationService
from src.repositories.problem_repo import problem_repo
from src.repositories.learner_repo import learner_repo
from src.repositories.session_repo import session_repo

def test_generate_recommendation_queue(test_db_manager):
    """Verifies that the recommendation engine returns a non-empty list of recommended problems."""
    service = RecommendationService(
        problem_repository=problem_repo,
        learner_repository=learner_repo,
        session_repository=session_repo
    )
    recs = service.generate_recommended_queue(user_id="default_user", limit=4)
    assert len(recs) > 0
    assert len(recs) <= 4
    for r in recs:
        assert "problem_id" in r
        assert "title" in r
        assert "reason" in r
