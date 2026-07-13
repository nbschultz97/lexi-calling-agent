from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlparse

from dotenv import load_dotenv


def _bool(name: str, default: bool) -> bool:
    return os.getenv(name, str(default)).lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class Settings:
    twilio_account_sid: str
    twilio_auth_token: str
    twilio_from_number: str
    gemini_api_key: str
    elevenlabs_api_key: str
    elevenlabs_voice_id: str
    public_base_url: str
    api_token: str
    telegram_bot_token: str
    telegram_allowed_chat_ids: frozenset[int]
    require_approval: bool
    daily_call_limit: int
    daily_spend_limit_usd: float
    max_call_minutes: int
    owner_name: str
    timezone: str
    ai_provider: str
    ai_model: str
    ai_base_url: str
    ai_api_key: str
    max_conversation_turns: int
    daily_sms_limit: int
    calendar_provider: str
    calendar_json_path: Path
    sms_auto_reply: bool
    data_dir: Path

    @classmethod
    def from_env(cls) -> "Settings":
        load_dotenv()
        ids = frozenset(
            int(value.strip())
            for value in os.getenv("TELEGRAM_ALLOWED_CHAT_IDS", "").split(",")
            if value.strip()
        )
        return cls(
            twilio_account_sid=os.getenv("TWILIO_ACCOUNT_SID", ""),
            twilio_auth_token=os.getenv("TWILIO_AUTH_TOKEN", ""),
            twilio_from_number=os.getenv("TWILIO_FROM_NUMBER", ""),
            gemini_api_key=os.getenv("GEMINI_API_KEY", ""),
            elevenlabs_api_key=os.getenv("ELEVENLABS_API_KEY", ""),
            elevenlabs_voice_id=os.getenv("ELEVENLABS_VOICE_ID", ""),
            public_base_url=os.getenv("PUBLIC_BASE_URL", "").rstrip("/"),
            api_token=os.getenv("LEXI_API_TOKEN", ""),
            telegram_bot_token=os.getenv("TELEGRAM_BOT_TOKEN", ""),
            telegram_allowed_chat_ids=ids,
            require_approval=_bool("LEXI_REQUIRE_APPROVAL", True),
            daily_call_limit=int(os.getenv("LEXI_DAILY_CALL_LIMIT", "10")),
            daily_spend_limit_usd=float(os.getenv("LEXI_DAILY_SPEND_LIMIT_USD", "5.00")),
            max_call_minutes=int(os.getenv("LEXI_MAX_CALL_MINUTES", "5")),
            owner_name=os.getenv("LEXI_OWNER_NAME", "the owner"),
            timezone=os.getenv("LEXI_TIMEZONE", "America/New_York"),
            ai_provider=os.getenv("LEXI_AI_PROVIDER", "none").lower(),
            ai_model=os.getenv("LEXI_AI_MODEL", ""),
            ai_base_url=os.getenv("LEXI_AI_BASE_URL", ""),
            ai_api_key=os.getenv("LEXI_AI_API_KEY", ""),
            max_conversation_turns=int(os.getenv("LEXI_MAX_CONVERSATION_TURNS", "6")),
            daily_sms_limit=int(os.getenv("LEXI_DAILY_SMS_LIMIT", "25")),
            calendar_provider=os.getenv("LEXI_CALENDAR_PROVIDER", "none").lower(),
            calendar_json_path=Path(os.getenv("LEXI_CALENDAR_JSON_PATH", "data/calendar.json")),
            sms_auto_reply=_bool("LEXI_SMS_AUTO_REPLY", False),
            data_dir=Path(os.getenv("LEXI_DATA_DIR", "data")),
        )

    def validate(self) -> list[str]:
        required = {
            "TWILIO_ACCOUNT_SID": self.twilio_account_sid,
            "TWILIO_AUTH_TOKEN": self.twilio_auth_token,
            "TWILIO_FROM_NUMBER": self.twilio_from_number,
            "PUBLIC_BASE_URL": self.public_base_url,
            "LEXI_API_TOKEN": self.api_token,
        }
        missing = [name for name, value in required.items() if not value]
        if self.ai_provider not in {"none", "gemini", "openai_compatible"}:
            missing.append("LEXI_AI_PROVIDER(valid: none, gemini, openai_compatible)")
        if self.ai_provider == "gemini" and not self.ai_api_key:
            missing.append("LEXI_AI_API_KEY")
        if self.ai_provider == "openai_compatible":
            if not self.ai_base_url:
                missing.append("LEXI_AI_BASE_URL")
            elif not _safe_ai_url(self.ai_base_url):
                missing.append("LEXI_AI_BASE_URL(HTTPS or loopback HTTP required)")
            if not self.ai_model:
                missing.append("LEXI_AI_MODEL")
        return missing


def _safe_ai_url(value: str) -> bool:
    parsed = urlparse(value)
    if parsed.scheme == "https":
        return True
    return parsed.scheme == "http" and parsed.hostname in {"127.0.0.1", "localhost", "::1"}
