from typing import Literal

from pydantic import BaseModel, Field

from app.schemas.quiz import InputModel


class ExplainRequest(InputModel):
    language: Literal["ko", "kk", "en", "ru"] = "ru"
    message: str | None = Field(default=None, min_length=1, max_length=1000)


class ExplainContent(InputModel):
    explanation: str = Field(min_length=1, max_length=6000)
    correct_answer_explanation: str = Field(min_length=1, max_length=6000)
    next_step: str = Field(min_length=1, max_length=2000)


class ExplainRead(BaseModel):
    source: Literal["ai", "fallback"]
    language: str
    explanation: str
    correct_answer_explanation: str
    next_step: str
    warning: str | None = None
    prompt_version: str = "v1"
