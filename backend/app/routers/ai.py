from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user, require_role
from app.llm.client import LLMClient, get_llm_client
from app.models import User
from app.schemas.ai import ExplainRead, ExplainRequest
from app.schemas.generate import GenerateRead, GenerateRequest
from app.services import ai_service, explanation_service

router = APIRouter(prefix="/api", tags=["AI explanations"])
Database = Annotated[Session, Depends(get_db)]
Student = Annotated[User, Depends(get_current_user)]


@router.get("/attempts/{attempt_id}/review")
def review(attempt_id: UUID, db: Database, user: Student):
    return explanation_service.review(db, attempt_id, user)


@router.post(
    "/attempts/{attempt_id}/questions/{question_id}/explanation", response_model=ExplainRead
)
def explain(
    attempt_id: UUID,
    question_id: UUID,
    payload: ExplainRequest,
    db: Database,
    user: Student,
    llm: Annotated[LLMClient, Depends(get_llm_client)],
):
    return explanation_service.explain(db, attempt_id, question_id, user, payload, llm)


@router.post("/ai/generate-questions", response_model=GenerateRead, tags=["AI generation"])
def generate_questions(
    payload: GenerateRequest,
    user: Annotated[User, Depends(require_role("teacher", "admin"))],
    llm: Annotated[LLMClient, Depends(get_llm_client)],
):
    return ai_service.generate(payload, llm)
