from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.llm.client import LLMClient, get_llm_client
from app.schemas.health import HealthRead
from app.services import health_service

router = APIRouter(prefix="/api")


@router.get("/health", response_model=HealthRead)
def read_health(db: Annotated[Session, Depends(get_db)],
                llm: Annotated[LLMClient, Depends(get_llm_client)]) -> HealthRead:
    result = health_service.read(db)
    result.services["llm"] = llm.status()
    if result.services["llm"] != "up":
        result.status = "degraded"
    return result
