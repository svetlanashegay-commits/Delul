import json

import httpx
import pytest

from app.llm.client import FakeLLMClient, LLMError, OllamaClient, get_llm_client
from app.main import app


def test_json_request_contract():
    def handler(request):
        assert request.url.path == "/api/chat"
        body = json.loads(request.content)
        assert body["format"] == {"type": "object"}
        assert body["stream"] is False
        assert body["options"]["temperature"] == 0.2
        return httpx.Response(200, json={"message": {"content": '{"ok": true}'}})
    client = OllamaClient("http://local", "qwen2.5:3b", 10, httpx.MockTransport(handler))
    assert client.generate_json([], {"type": "object"}) == {"ok": True}


@pytest.mark.parametrize("body, expected", [
    ({"models": [{"name": "qwen2.5:3b"}]}, "up"),
    ({"models": []}, "model-missing"),
    ({"invalid": True}, "down"),
])
def test_status(body, expected):
    transport = httpx.MockTransport(lambda request: httpx.Response(200, json=body))
    assert OllamaClient("http://local", "qwen2.5:3b", 10, transport).status() == expected


@pytest.mark.parametrize("failure", ["timeout", "http", "json"])
def test_failures_are_domain_errors(failure):
    def handler(request):
        if failure == "timeout":
            raise httpx.ReadTimeout("timeout", request=request)
        if failure == "http":
            return httpx.Response(500)
        return httpx.Response(200, json={"message": {"content": "not JSON"}})
    client = OllamaClient("http://local", "model", 10, httpx.MockTransport(handler))
    with pytest.raises(LLMError):
        client.generate_json([], {})


def test_offline_status_and_fake():
    def handler(request):
        raise httpx.ConnectError("offline", request=request)
    assert OllamaClient("http://local", "model", 10, httpx.MockTransport(handler)).status() == "down"
    fake = FakeLLMClient()
    assert fake.status() == "up"
    assert fake.generate_json([], {}) == fake.generate_json([], {})


@pytest.mark.parametrize("status", ["up", "down", "model-missing"])
def test_health_survives_llm_failure(demo, status):
    client, _, _ = demo
    class Stub:
        def status(self):
            return status
    app.dependency_overrides[get_llm_client] = Stub
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["services"]["llm"] == status
    assert response.json()["status"] == ("ok" if status == "up" else "degraded")
