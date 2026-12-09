"""AI provider calls against a fake OpenAI-compatible provider: request bodies, retry and failure logs."""

import json
import logging
from types import SimpleNamespace

import httpx
import pytest

from app.services import llm_service
from app.services.llm_service import LLMProviderError, LLMService

FAKE_KEY = "sk-fake-provider-key-for-tests"


@pytest.fixture
def provider_log(caplog):
    """Capture the service's warnings even when an earlier migration run disabled its logger.

    Alembic's env.py calls logging.config.fileConfig, which disables every logger that already
    exists; a migration test earlier in the same process would otherwise leave this one silent.
    """
    logger = logging.getLogger(llm_service.__name__)
    disabled = logger.disabled
    logger.disabled = False
    yield caplog
    logger.disabled = disabled


def service(provider="openai", **values):
    settings = SimpleNamespace(
        llm_provider=provider, llm_api_key=FAKE_KEY,
        llm_api_url="" if provider != "custom" else "https://llm.example.com/v1/chat/completions",
        llm_model="test-model", llm_temperature=0.2, llm_max_output_tokens=321,
        app_ui_language="en", ai_language_mode="auto", **values)
    return LLMService(settings_override=settings)


class FakeProvider:
    """Answers chat completions from a queue of (status, body) pairs and records every request."""

    def __init__(self, monkeypatch, *answers):
        self.answers = list(answers)
        self.requests = []
        real = httpx.AsyncClient

        def client(*args, **kwargs):
            return real(transport=httpx.MockTransport(self.handle))

        monkeypatch.setattr(llm_service.httpx, "AsyncClient", client)

    def handle(self, request):
        self.requests.append(json.loads(request.content))
        status, body = self.answers.pop(0)
        return httpx.Response(status, json=body)


def completion(content, finish_reason="stop"):
    return 200, {"choices": [{"message": {"content": content}, "finish_reason": finish_reason}]}


def refusal(code, message, param=None):
    return 400, {"error": {"message": message, "type": "invalid_request_error", "param": param, "code": code}}


TEMPERATURE_REFUSED = refusal(
    "unsupported_value",
    "Unsupported value: 'temperature' does not support 0.2 with this model. Only the default (1) value is supported.",
    "temperature")


@pytest.mark.parametrize("provider, sent, absent", [
    ("openai", "max_completion_tokens", "max_tokens"),
    ("openrouter", "max_tokens", "max_completion_tokens"),
    ("nvidia", "max_tokens", "max_completion_tokens"),
    ("custom", "max_tokens", "max_completion_tokens"),
])
async def test_the_token_limit_field_follows_the_provider(monkeypatch, provider, sent, absent):
    fake = FakeProvider(monkeypatch, completion("ok"))
    assert await service(provider)._call_llm("Say ok") == "ok"
    [body] = fake.requests
    assert body[sent] == 321 and absent not in body
    assert body["temperature"] == 0.2 and body["model"] == "test-model"
    assert body["messages"] == [{"role": "user", "content": "Say ok"}]


async def test_a_refused_temperature_is_retried_once_without_it(monkeypatch):
    fake = FakeProvider(monkeypatch, TEMPERATURE_REFUSED, completion("second answer"))
    assert await service()._call_llm("Say ok") == "second answer"
    first, second = fake.requests
    assert first["temperature"] == 0.2
    assert "temperature" not in second and second["max_completion_tokens"] == 321


async def test_a_second_failure_is_raised_with_the_providers_error(monkeypatch):
    fake = FakeProvider(monkeypatch, TEMPERATURE_REFUSED, refusal("model_not_found", "The model does not exist."))
    with pytest.raises(LLMProviderError) as raised:
        await service()._call_llm("Say ok")
    assert (raised.value.status_code, raised.value.code) == (400, "model_not_found")
    assert raised.value.message == "The model does not exist."
    assert len(fake.requests) == 2


@pytest.mark.parametrize("answer", [
    refusal("unsupported_parameter", "Unsupported parameter: 'max_tokens' is not supported with this model.", "max_tokens"),
    refusal("invalid_value", "Invalid value for 'temperature'.", "temperature"),
    (500, {"error": {"message": "temperature service unavailable", "code": "unsupported_value"}}),
])
async def test_any_other_failure_sends_exactly_one_request(monkeypatch, answer):
    fake = FakeProvider(monkeypatch, answer)
    with pytest.raises(LLMProviderError):
        await service()._call_llm("Say ok")
    assert len(fake.requests) == 1


async def test_a_failed_call_logs_the_providers_error_without_credentials(monkeypatch, provider_log):
    echoed = f"Incorrect API key provided: {FAKE_KEY}. Authorization: Bearer {FAKE_KEY}"
    FakeProvider(monkeypatch, (401, {"error": {"message": echoed, "code": "invalid_api_key"}}))
    result = await service().improve_description("Fix the login page")
    assert result.improved_description == "Fix the login page"
    text = "\n".join(record.getMessage() for record in provider_log.records) + provider_log.text
    assert "HTTP 401" in text and "invalid_api_key" in text and "Incorrect API key provided" in text
    assert FAKE_KEY not in text
    assert "Bearer sk-" not in text and "Authorization: Bearer [redacted]" in text


async def test_a_long_provider_message_is_cut(monkeypatch):
    FakeProvider(monkeypatch, refusal("bad_request", "x" * 2000))
    with pytest.raises(LLMProviderError) as raised:
        await service()._call_llm("Say ok")
    assert len(raised.value.message) == llm_service.PROVIDER_ERROR_MESSAGE_LIMIT


async def test_a_suggestion_cut_by_the_token_limit_is_truncated(monkeypatch):
    content = json.dumps({"suggested_title": "Fix login", "suggested_description": "Fix the login page"})
    FakeProvider(monkeypatch, completion(content, finish_reason="length"))
    result = await service().suggest_task({"form": {"title": "Fix login", "description": "Fix the login page"}})
    assert result.is_fallback is False
    assert result.finish_reason == "length" and result.is_truncated is True


async def test_classification_with_a_failing_provider_falls_back(monkeypatch, provider_log):
    FakeProvider(monkeypatch, (503, {"error": {"message": "Service unavailable", "code": "overloaded"}}))
    result = await service().classify_triage_item(
        {"id": 7, "title": "Login page fails", "body": "The login page returns an error."},
        label_groups=[], projects=[], assignees=[], duplicate_candidates=[])
    assert result.is_fallback is True
    assert "HTTP 503" in provider_log.text and "Service unavailable" in provider_log.text
    assert FAKE_KEY not in provider_log.text
