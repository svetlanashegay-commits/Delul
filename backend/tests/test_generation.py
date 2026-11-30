from unittest.mock import Mock

import pytest

from app.llm.client import FakeLLMClient, LLMError, get_llm_client
from app.main import app
from app.schemas.generate import GenerateRequest
from app.services.ai_service import generate

TEXT = "HTTP is a protocol for exchanging messages between a client and a server."


def valid():
    return {
        "questions": [
            {
                "text": "What does HTTP exchange?",
                "options": ["Messages", "Trees", "Water", "Stones"],
                "correct_index": 0,
            }
        ]
    }


@pytest.mark.parametrize("language", ["kk", "ru", "en", "ko"])
def test_success_and_fallback(language):
    req = GenerateRequest(text=TEXT, count=1, language=language)
    client = Mock()
    client.generate_json.return_value = valid()
    assert generate(req, client).source == "ai"
    assert generate(req, FakeLLMClient()).source == "fallback"
    client.generate_json.side_effect = LLMError("offline")
    assert generate(req, client).warning


@pytest.mark.parametrize(
    "data",
    [
        {},
        {"questions": []},
        {"questions": [{"text": "Q", "options": ["A", "B"], "correct_index": 9}]},
    ],
)
def test_invalid_response(data):
    client = Mock()
    client.generate_json.return_value = data
    assert generate(GenerateRequest(text=TEXT, count=1), client).source == "fallback"


def test_role_and_validation(demo):
    client, _, identity = demo
    app.dependency_overrides[get_llm_client] = FakeLLMClient
    identity.demo_user_email = "student@demo.kz"
    assert client.post("/api/ai/generate-questions", json={"text": TEXT}).status_code == 403
    identity.demo_user_email = "teacher@demo.kz"
    assert client.post("/api/ai/generate-questions", json={"text": TEXT}).status_code == 200
    assert client.post("/api/ai/generate-questions", json={"text": "short"}).status_code == 422
    assert (
        client.post("/api/ai/generate-questions", json={"text": TEXT, "language": "xx"}).status_code
        == 422
    )
