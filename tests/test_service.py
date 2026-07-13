from types import SimpleNamespace

import pytest

from lexi.config import Settings
from lexi.service import CallRequest, LexiService
from lexi.store import JsonStore


class FakeCalls:
    def create(self, **kwargs):
        self.kwargs = kwargs
        return SimpleNamespace(sid="CA_test", status="queued")


def settings(tmp_path, approval=True):
    return Settings("ACx", "token", "+15550000000", "", "", "", "https://example.test", "api-token", "", frozenset(), approval, 10, 5, 5, "Owner", "UTC", tmp_path)


def test_calls_are_queued_for_approval(tmp_path):
    client = SimpleNamespace(calls=FakeCalls())
    service = LexiService(settings(tmp_path), JsonStore(tmp_path), client)
    result = service.request_call(CallRequest("+15555550100", "class project"))
    assert result["status"] == "pending"
    assert result["purpose"] == "class project"


def test_approval_starts_call(tmp_path):
    client = SimpleNamespace(calls=FakeCalls())
    service = LexiService(settings(tmp_path), JsonStore(tmp_path), client)
    queued = service.request_call(CallRequest("+15555550100", "class project"))
    result = service.approve(queued["id"])
    assert result["sid"] == "CA_test"
    assert client.calls.kwargs["time_limit"] == 300


def test_rejects_non_e164_numbers(tmp_path):
    service = LexiService(settings(tmp_path), JsonStore(tmp_path), SimpleNamespace(calls=FakeCalls()))
    with pytest.raises(ValueError, match="E.164"):
        service.request_call(CallRequest("555-555-0100", "test"))
