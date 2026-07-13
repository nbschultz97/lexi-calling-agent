from __future__ import annotations

import json
from dataclasses import dataclass
from urllib.parse import urlparse

import httpx


SYSTEM_PROMPT = """You are Lexi, a disclosed automated phone assistant.
Speak naturally but briefly: one or two sentences, under 45 words.
Complete only the stated purpose. Never claim an action succeeded unless the context confirms it.
Never request passwords, payment-card data, medical details, or other sensitive information.
Repeat dates, times, names, and commitments before treating them as confirmed.
If the person opts out, objects to automation, says goodbye, or the task is complete, end politely.
Return strict JSON: {"reply":"spoken response","done":false}.
"""


@dataclass
class ReasoningResult:
    reply: str
    done: bool = False


class Reasoner:
    async def respond(
        self, purpose: str, history: list[dict[str, str]], calendar_context: str
    ) -> ReasoningResult:
        last = history[-1]["content"] if history else ""
        return ReasoningResult(
            f"Thank you. I recorded your response: {last[:160]}. The person I represent can follow up.",
            True,
        )


class GeminiReasoner(Reasoner):
    def __init__(self, api_key: str, model: str = "gemini-2.5-flash-lite"):
        self.api_key = api_key
        self.model = model

    async def respond(
        self, purpose: str, history: list[dict[str, str]], calendar_context: str
    ) -> ReasoningResult:
        contents = [
            {
                "role": "model" if item["role"] == "assistant" else "user",
                "parts": [{"text": item["content"]}],
            }
            for item in history[-8:]
        ]
        body = {
            "systemInstruction": {
                "parts": [{"text": _context_prompt(purpose, calendar_context)}]
            },
            "contents": contents,
            "generationConfig": {
                "temperature": 0.3,
                "maxOutputTokens": 120,
                "responseMimeType": "application/json",
            },
        }
        url = (
            f"https://generativelanguage.googleapis.com/v1beta/models/"
            f"{self.model}:generateContent"
        )
        async with httpx.AsyncClient(timeout=8) as client:
            response = await client.post(url, params={"key": self.api_key}, json=body)
            response.raise_for_status()
        text = response.json()["candidates"][0]["content"]["parts"][0]["text"]
        return _parse_result(text)


class OpenAICompatibleReasoner(Reasoner):
    def __init__(self, base_url: str, model: str, api_key: str = ""):
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.api_key = api_key
        _validate_base_url(self.base_url)

    async def respond(
        self, purpose: str, history: list[dict[str, str]], calendar_context: str
    ) -> ReasoningResult:
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        messages = [
            {"role": "system", "content": _context_prompt(purpose, calendar_context)},
            *history[-8:],
        ]
        body = {
            "model": self.model,
            "messages": messages,
            "temperature": 0.3,
            "max_tokens": 120,
            "response_format": {"type": "json_object"},
        }
        async with httpx.AsyncClient(timeout=8) as client:
            response = await client.post(
                f"{self.base_url}/chat/completions", headers=headers, json=body
            )
            response.raise_for_status()
        text = response.json()["choices"][0]["message"]["content"]
        return _parse_result(text)


def build_reasoner(
    provider: str, api_key: str, model: str, base_url: str
) -> Reasoner:
    if provider == "gemini":
        return GeminiReasoner(api_key, model or "gemini-2.5-flash-lite")
    if provider == "openai_compatible":
        return OpenAICompatibleReasoner(base_url, model, api_key)
    return Reasoner()


def _context_prompt(purpose: str, calendar_context: str) -> str:
    return f"{SYSTEM_PROMPT}\nCALL PURPOSE:\n{purpose}\n\n{calendar_context}"


def _parse_result(text: str) -> ReasoningResult:
    try:
        payload = json.loads(text)
        reply = str(payload["reply"]).strip()
        if not reply or len(reply) > 500:
            raise ValueError
        return ReasoningResult(reply, bool(payload.get("done", False)))
    except (json.JSONDecodeError, KeyError, TypeError, ValueError):
        return ReasoningResult(
            "Thank you. I have recorded that response and will pass it along.", True
        )


def _validate_base_url(value: str) -> None:
    parsed = urlparse(value)
    safe = parsed.scheme == "https" or (
        parsed.scheme == "http" and parsed.hostname in {"127.0.0.1", "localhost", "::1"}
    )
    if not safe:
        raise ValueError("AI base URL must use HTTPS or loopback HTTP")
