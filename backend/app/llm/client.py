"""Local LLM transport. No product-specific AI logic."""
import json
from functools import lru_cache
from typing import Literal, Protocol

import httpx

from app.core.config import settings

LLMStatus = Literal["up", "model-missing", "down"]


class LLMError(Exception):
    """The model request failed or returned malformed JSON."""


class LLMClient(Protocol):
    def generate_json(self, messages: list[dict[str, str]], schema: dict) -> dict: ...
    def status(self) -> LLMStatus: ...


class OllamaClient:
    def __init__(self, base_url: str, model: str, timeout_seconds: float,
                 transport: httpx.BaseTransport | None = None):
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout_seconds = timeout_seconds
        self.transport = transport

    def generate_json(self, messages: list[dict[str, str]], schema: dict) -> dict:
        try:
            with httpx.Client(timeout=self.timeout_seconds, transport=self.transport) as client:
                response = client.post(self.base_url + "/api/chat", json={
                    "model": self.model, "messages": messages, "format": schema,
                    "stream": False, "options": {"temperature": 0.2},
                })
                response.raise_for_status()
                content = response.json()["message"]["content"]
                result = json.loads(content)
                if not isinstance(result, dict):
                    raise ValueError("Expected a JSON object")
                return result
        except (httpx.HTTPError, ValueError, KeyError, TypeError) as exc:
            raise LLMError("LLM request failed or returned invalid JSON") from exc

    def status(self) -> LLMStatus:
        try:
            with httpx.Client(timeout=min(self.timeout_seconds, 3), transport=self.transport) as client:
                response = client.get(self.base_url + "/api/tags")
                response.raise_for_status()
                models = response.json()["models"]
                if not isinstance(models, list):
                    return "down"
                names = {m.get("name") for m in models if isinstance(m, dict)}
                return "up" if self.model in names else "model-missing"
        except (httpx.HTTPError, ValueError, KeyError, TypeError):
            return "down"


class FakeLLMClient:
    def generate_json(self, messages: list[dict[str, str]], schema: dict) -> dict:
        return {"answer": "Тестовый ответ без обращения к модели"}

    def status(self) -> LLMStatus:
        return "up"


@lru_cache(maxsize=1)
def get_llm_client() -> LLMClient:
    if settings.llm_provider == "fake":
        return FakeLLMClient()
    return OllamaClient(settings.llm_base_url, settings.llm_model, settings.llm_timeout_seconds)
