from types import SimpleNamespace

import pytest

from lexi.config import Settings
from lexi.service import CallRequest, LexiService, MessageRequest
from lexi.store import JsonStore


class FakeCalls:
    def create(self, **kwargs):
        self.kwargs = kwargs
        return SimpleNamespace(sid="CA_test", status="queued")


class FakeMessages:
    def create(self, **kwargs):
        self.kwargs = kwargs
        return SimpleNamespace(sid="SM_test", status="queued")


def settings(tmp_path, approval=True):
    return Settings(
        twilio_account_sid="ACx",
        twilio_auth_token="token",
        twilio_from_number="+15550000000",
        gemini_api_key="",
        elevenlabs_api_key="",
        elevenlabs_voice_id="",
        public_base_url="https://example.test",
        api_token="api-token",
        telegram_bot_token="",
        telegram_allowed_chat_ids=frozenset(),
        require_approval=approval,
        daily_call_limit=10,
        daily_spend_limit_usd=5,
        max_call_minutes=5,
        owner_name="Owner",
        timezone="UTC",
        ai_provider="none",
        ai_model="",
        ai_base_url="",
        ai_api_key="",
        max_conversation_turns=6,
        daily_sms_limit=25,
        calendar_provider="none",
        calendar_json_path=tmp_path / "calendar.json",
        sms_auto_reply=False,
        data_dir=tmp_path,
    )


def test_calls_are_queued_for_approval(tmp_path):
    client = SimpleNamespace(calls=FakeCalls(), messages=FakeMessages())
    service = LexiService(settings(tmp_path), JsonStore(tmp_path), client)
    result = service.request_call(CallRequest("+15555550100", "class project"))
    assert result["status"] == "pending"
    assert result["purpose"] == "class project"


def test_approval_starts_call(tmp_path):
    client = SimpleNamespace(calls=FakeCalls(), messages=FakeMessages())
    service = LexiService(settings(tmp_path), JsonStore(tmp_path), client)
    queued = service.request_call(CallRequest("+15555550100", "class project"))
    result = service.approve(queued["id"])
    assert result["sid"] == "CA_test"
    assert client.calls.kwargs["time_limit"] == 300


def test_rejects_non_e164_numbers(tmp_path):
    service = LexiService(
        settings(tmp_path),
        JsonStore(tmp_path),
        SimpleNamespace(calls=FakeCalls(), messages=FakeMessages()),
    )
    with pytest.raises(ValueError, match="E.164"):
        service.request_call(CallRequest("555-555-0100", "test"))


def test_texts_are_queued_and_approved(tmp_path):
    client = SimpleNamespace(calls=FakeCalls(), messages=FakeMessages())
    service = LexiService(settings(tmp_path), JsonStore(tmp_path), client)
    queued = service.request_message(MessageRequest("+15555550100", "Hello"))
    assert queued["type"] == "sms"
    sent = service.approve(queued["id"])
    assert sent["sid"] == "SM_test"
    assert client.messages.kwargs["body"] == "Hello"
