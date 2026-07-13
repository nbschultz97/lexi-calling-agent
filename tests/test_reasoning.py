import pytest

from lexi.reasoning import OpenAICompatibleReasoner, _parse_result


def test_parses_structured_reply():
    result = _parse_result('{"reply":"Friday at seven is available.","done":false}')
    assert result.reply == "Friday at seven is available."
    assert result.done is False


def test_invalid_model_output_fails_closed():
    result = _parse_result("not JSON")
    assert result.done is True
    assert "recorded" in result.reply


def test_rejects_plain_http_remote_ai_endpoint():
    with pytest.raises(ValueError, match="HTTPS"):
        OpenAICompatibleReasoner("http://example.com/v1", "model")


def test_allows_loopback_http_ai_endpoint():
    reasoner = OpenAICompatibleReasoner("http://127.0.0.1:11434/v1", "local")
    assert reasoner.base_url.endswith("/v1")
