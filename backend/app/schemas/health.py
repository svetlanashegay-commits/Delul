from pydantic import BaseModel


class HealthRead(BaseModel):
    status: str
    environment: str
    database: str
    services: dict[str, str]
