from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.config import settings
from app.repositories.health_repository import ping
from app.repositories.unit_of_work import transaction
from app.schemas.health import HealthRead


def read(db: Session) -> HealthRead:
    try:
        with transaction(db):
            ping(db)
    except SQLAlchemyError:
        return HealthRead(status="degraded", environment=settings.environment,
                          database="down", services={"database": "down"})
    return HealthRead(status="ok", environment=settings.environment, database="ok", services={"database": "up"})
