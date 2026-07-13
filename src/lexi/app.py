from __future__ import annotations

from urllib.parse import quote

import httpx
from fastapi import Depends, FastAPI, Form, HTTPException, Query, Request
from fastapi.responses import Response
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, ConfigDict, Field
from twilio.request_validator import RequestValidator
from twilio.twiml.messaging_response import MessagingResponse
from twilio.twiml.voice_response import Gather, VoiceResponse

from .config import Settings
from .calendar import build_calendar
from .reasoning import build_reasoner
from .service import CallRequest, LexiService, MessageRequest
from .store import JsonStore


settings = Settings.from_env()
store = JsonStore(settings.data_dir)
service = LexiService(settings, store)
app = FastAPI(title="Lexi Calling Agent", version="0.1.0")
bearer = HTTPBearer(auto_error=False)
reasoner = build_reasoner(
    settings.ai_provider, settings.ai_api_key, settings.ai_model, settings.ai_base_url
)
calendar = build_calendar(
    settings.calendar_provider, settings.calendar_json_path, settings.timezone
)
call_sessions: dict[str, list[dict[str, str]]] = {}
MAX_ACTIVE_CALL_SESSIONS = 100


class CallBody(BaseModel):
    model_config = ConfigDict(extra="forbid")

    to: str = Field(min_length=8, max_length=20)
    purpose: str = Field(min_length=3, max_length=500)
    greeting: str = Field(default="", max_length=500)
    mode: str = Field(default="conversation", pattern="^(conversation|message)$")


class MessageBody(BaseModel):
    model_config = ConfigDict(extra="forbid")

    to: str = Field(min_length=8, max_length=20)
    message: str = Field(min_length=1, max_length=1600)


def require_api_token(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
) -> None:
    import secrets

    if (
        not settings.api_token
        or credentials is None
        or not secrets.compare_digest(credentials.credentials, settings.api_token)
    ):
        raise HTTPException(status_code=401, detail="Invalid or missing bearer token")


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "missing_config": settings.validate(), "pending": len(store.list_pending())}


@app.post("/api/calls", dependencies=[Depends(require_api_token)])
def request_call(body: CallBody) -> dict:
    try:
        return service.request_call(CallRequest(**body.model_dump()))
    except (ValueError, RuntimeError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/approvals/{action_id}", dependencies=[Depends(require_api_token)])
def approve(action_id: str) -> dict:
    try:
        return service.approve(action_id)
    except (ValueError, RuntimeError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/messages", dependencies=[Depends(require_api_token)])
def request_message(body: MessageBody) -> dict:
    try:
        return service.request_message(MessageRequest(**body.model_dump()))
    except (ValueError, RuntimeError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/twilio/voice")
async def voice(
    request: Request,
    purpose: str = Query("a general call", min_length=3, max_length=500),
) -> Response:
    await _validate_twilio(request)
    form = dict(await request.form())
    call_sid = str(form.get("CallSid", "unknown"))
    if len(call_sessions) >= MAX_ACTIVE_CALL_SESSIONS:
        call_sessions.pop(next(iter(call_sessions)))
    call_sessions[call_sid] = []
    response = VoiceResponse()
    response.say(
        f"Hello. This is Lexi, an automated assistant calling on behalf of "
        f"{settings.owner_name} about {purpose}."
    )
    gather = Gather(
        input="speech",
        action=f"/twilio/respond?purpose={quote(purpose)}",
        method="POST",
        speech_timeout="auto",
    )
    gather.say("How can I help?")
    response.append(gather)
    response.say("I did not hear a response. Goodbye.")
    return Response(str(response), media_type="application/xml")


@app.post("/twilio/respond")
async def respond(
    request: Request,
    SpeechResult: str = Form(""),
    purpose: str = Query("a general call", min_length=3, max_length=500),
) -> Response:
    await _validate_twilio(request)
    form = dict(await request.form())
    call_sid = str(form.get("CallSid", "unknown"))
    if not SpeechResult.strip():
        response = VoiceResponse()
        response.say("I did not hear a response. Goodbye.")
        call_sessions.pop(call_sid, None)
        return Response(str(response), media_type="application/xml")
    history = call_sessions.setdefault(call_sid, [])
    history.append({"role": "user", "content": SpeechResult[:1000]})
    store.event(
        "speech_received",
        {"call_sid": call_sid, "purpose": purpose, "transcript": SpeechResult[:1000]},
    )
    turn = sum(1 for item in history if item["role"] == "user")
    try:
        result = await reasoner.respond(purpose, history, calendar.context())
    except (httpx.HTTPError, ValueError, KeyError):
        result = await build_reasoner("none", "", "", "").respond(
            purpose, history, calendar.context()
        )
    history.append({"role": "assistant", "content": result.reply})
    response = VoiceResponse()
    if result.done or turn >= settings.max_conversation_turns:
        response.say(result.reply)
        response.say("Thank you. Goodbye.")
        call_sessions.pop(call_sid, None)
    else:
        gather = Gather(
            input="speech",
            action=f"/twilio/respond?purpose={quote(purpose)}",
            method="POST",
            speech_timeout="auto",
        )
        gather.say(result.reply)
        response.append(gather)
        response.say("I did not hear a response. Goodbye.")
    return Response(str(response), media_type="application/xml")


@app.post("/twilio/status")
async def status(request: Request) -> dict:
    await _validate_twilio(request)
    form = dict(await request.form())
    store.event("call_completed", form)
    call_sessions.pop(str(form.get("CallSid", "")), None)
    return {"ok": True}


@app.post("/twilio/sms")
async def inbound_sms(request: Request) -> Response:
    await _validate_twilio(request)
    form = dict(await request.form())
    sender = str(form.get("From", ""))[:20]
    body = str(form.get("Body", ""))[:1600]
    message_sid = str(form.get("MessageSid", ""))
    store.event("sms_received", {"sid": message_sid, "from": sender, "message": body})
    response = MessagingResponse()
    if (
        settings.sms_auto_reply
        and store.today_count("sms_auto_reply") < settings.daily_sms_limit
    ):
        result = await reasoner.respond(
            "Respond to an inbound text message and take a concise message for the owner.",
            [{"role": "user", "content": body}],
            calendar.context(),
        )
        response.message(result.reply)
        store.event(
            "sms_auto_reply",
            {"in_reply_to": message_sid, "to": sender, "message": result.reply},
        )
    return Response(str(response), media_type="application/xml")


async def _validate_twilio(request: Request) -> None:
    signature = request.headers.get("X-Twilio-Signature", "")
    form = dict(await request.form())
    validator = RequestValidator(settings.twilio_auth_token)
    if not validator.validate(str(request.url), form, signature):
        raise HTTPException(status_code=403, detail="Invalid Twilio signature")
