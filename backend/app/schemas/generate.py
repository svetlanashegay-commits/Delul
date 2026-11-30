from typing import Annotated, Literal

from pydantic import Field, StringConstraints, model_validator

from app.schemas.quiz import InputModel

Text = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=2000)]


class GenerateRequest(InputModel):
    text: Annotated[str, StringConstraints(strip_whitespace=True, min_length=50, max_length=6000)]
    count: int = Field(default=3, ge=1, le=10, strict=True)
    language: Literal["kk", "ru", "en", "ko"] = "ru"


class GeneratedQuestion(InputModel):
    text: Text
    options: list[Text] = Field(min_length=2, max_length=6)
    correct_index: int = Field(ge=0, strict=True)

    @model_validator(mode="after")
    def valid_answer(self):
        if self.correct_index >= len(self.options):
            raise ValueError("correct_index outside options")
        if len({o.casefold() for o in self.options}) != len(self.options):
            raise ValueError("Duplicate options")
        return self


class GeneratedContent(InputModel):
    questions: list[GeneratedQuestion] = Field(min_length=1, max_length=10)


class GenerateRead(GeneratedContent):
    source: Literal["ai", "fallback"]
    warning: str | None = None
    prompt_version: str = "v1"
