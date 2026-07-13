from __future__ import annotations

from dataclasses import asdict, dataclass

from twilio.rest import Client

from .config import Settings
from .store import JsonStore


@dataclass
class CallRequest:
    to: str
    purpose: str
    greeting: str = ""
    mode: str = "conversation"


@dataclass
class MessageRequest:
    to: str
    message: str


class LexiService:
    def __init__(self, settings: Settings, store: JsonStore, client: Client | None = None):
        self.settings = settings
        self.store = store
        self.client = client or Client(settings.twilio_account_sid, settings.twilio_auth_token)

    def request_call(self, request: CallRequest, approved: bool = False) -> dict:
        self._validate_request(request)
        if self.settings.require_approval and not approved:
            return self.store.queue({"type": "call", **asdict(request)})
        return self.start_call(request)

    def approve(self, action_id: str) -> dict:
        action = self.store.approve(action_id)
        if not action:
            raise ValueError("Unknown or already handled action")
        if action["type"] == "call":
            return self.start_call(
                CallRequest(
                    **{k: action[k] for k in ("to", "purpose", "greeting", "mode")}
                )
            )
        if action["type"] == "sms":
            return self.send_message(
                MessageRequest(to=action["to"], message=action["message"])
            )
        raise ValueError("Unsupported action type")

    def request_message(self, request: MessageRequest, approved: bool = False) -> dict:
        self._validate_phone(request.to)
        if not request.message.strip() or len(request.message) > 1600:
            raise ValueError("Message must contain 1-1600 characters")
        if self.settings.require_approval and not approved:
            return self.store.queue({"type": "sms", **asdict(request)})
        return self.send_message(request)

    def send_message(self, request: MessageRequest) -> dict:
        if self.store.today_count("sms_sent") >= self.settings.daily_sms_limit:
            raise RuntimeError("Daily SMS limit reached")
        message = self.client.messages.create(
            to=request.to,
            from_=self.settings.twilio_from_number,
            body=request.message,
        )
        result = {"sid": message.sid, "status": message.status, **asdict(request)}
        self.store.event("sms_sent", result)
        return result

    def start_call(self, request: CallRequest) -> dict:
        self._check_limits()
        call = self.client.calls.create(
            to=request.to,
            from_=self.settings.twilio_from_number,
            url=f"{self.settings.public_base_url}/twilio/voice?purpose={request.purpose}",
            status_callback=f"{self.settings.public_base_url}/twilio/status",
            status_callback_event=["completed"],
            time_limit=self.settings.max_call_minutes * 60,
        )
        result = {"sid": call.sid, "status": call.status, **asdict(request)}
        self.store.event("call_started", result)
        return result

    def _validate_request(self, request: CallRequest) -> None:
        self._validate_phone(request.to)
        if not request.purpose.strip():
            raise ValueError("A clear call purpose is required")

    @staticmethod
    def _validate_phone(phone: str) -> None:
        if not phone.startswith("+") or not phone[1:].isdigit():
            raise ValueError("Phone number must use E.164 format, such as +15555550100")

    def _check_limits(self) -> None:
        calls = self.store.today_calls()
        if calls >= self.settings.daily_call_limit:
            raise RuntimeError("Daily call limit reached")
        estimated = (calls + 1) * self.settings.max_call_minutes * 0.03
        if estimated > self.settings.daily_spend_limit_usd:
            raise RuntimeError("Estimated daily spend limit reached")
