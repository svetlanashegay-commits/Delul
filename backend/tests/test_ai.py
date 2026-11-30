from datetime import UTC, datetime
from unittest.mock import Mock
from uuid import uuid4

import pytest
from sqlalchemy import select

from app.models import Attempt, Quiz, User
from app.repositories import quiz_repository
from app.schemas.ai import ExplainRequest
from app.services.errors import ConflictError, ForbiddenError, NotFoundError
from app.services.explanation_service import explain


@pytest.mark.parametrize("language", ["ko", "kk", "en", "ru"])
def test_explanation_gates_and_fallback(demo, language):
    _, db, _ = demo
    user = db.scalar(select(User).where(User.role == "student"))
    quiz = db.scalar(select(Quiz))
    question = quiz_repository.questions(db, quiz.id)[0]
    attempt = Attempt(
        user_id=user.id, quiz_id=quiz.id, status="submitted", submitted_at=datetime.now(UTC)
    )
    db.add(attempt)
    db.commit()
    llm = Mock()
    req = ExplainRequest(language=language)
    with pytest.raises(ConflictError):
        explain(db, attempt.id, question.id, user, req, llm)
    llm.generate_json.assert_not_called()
    quiz.status = "closed"
    quiz.results_released_at = datetime.now(UTC)
    db.commit()
    llm.generate_json.return_value = {
        "explanation": "Explanation",
        "correct_answer_explanation": "Correct",
        "next_step": "Review",
    }
    assert explain(db, attempt.id, question.id, user, req, llm).source == "ai"
    llm.generate_json.return_value = {"invalid": True}
    assert explain(db, attempt.id, question.id, user, req, llm).source == "fallback"
    with pytest.raises(NotFoundError):
        explain(db, attempt.id, uuid4(), user, req, llm)
    attempt.status = "blocked"
    db.commit()
    with pytest.raises(ConflictError):
        explain(db, attempt.id, question.id, user, req, llm)
    user.role = "teacher"
    with pytest.raises(ForbiddenError):
        explain(db, attempt.id, question.id, user, req, llm)
