from __future__ import annotations

from urllib.parse import quote

from fastapi import Depends, FastAPI, Form, HTTPException, Query, Request
from fastapi.responses import Response
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, ConfigDict, Field
from twilio.request_validator import RequestValidator
from twilio.twiml.voice_response import Gather, VoiceResponse

from .config import Settings
from .service import CallRequest, LexiService
from .store import JsonStore


settings = Settings.from_env()
store = JsonStore(settings.data_dir)
service = LexiService(settings, store)
app = FastAPI(title="Lexi Calling Agent", version="0.1.0")
bearer = HTTPBearer(auto_error=False)


class CallBody(BaseModel):
    model_config = ConfigDict(extra="forbid")

    to: str = Field(min_length=8, max_length=20)
    purpose: str = Field(min_length=3, max_length=500)
    greeting: str = Field(default="", max_length=500)
    mode: str = Field(default="conversation", pattern="^(conversation|message)$")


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


@app.post("/twilio/voice")
async def voice(request: Request, purpose: str = Query("a general call")) -> Response:
    await _validate_twilio(request)
    response = VoiceResponse()
    response.say(f"Hello. This is Lexi, calling on behalf of {settings.owner_name} about {purpose}.")
    gather = Gather(input="speech", action=f"/twilio/respond?purpose={quote(purpose)}", speech_timeout="auto")
    gather.say("How can I help?")
    response.append(gather)
    response.say("I did not hear a response. Goodbye.")
    return Response(str(response), media_type="application/xml")


@app.post("/twilio/respond")
async def respond(
    request: Request,
    SpeechResult: str = Form(""),
    purpose: str = Query("a general call"),
) -> Response:
    await _validate_twilio(request)
    # Deliberately conservative MVP: record what was said and promise a human follow-up.
    # The provider-neutral LLM conversation loop is the next milestone in docs/ROADMAP.md.
    store.event("speech_received", {"purpose": purpose, "transcript": SpeechResult})
    response = VoiceResponse()
    response.say(f"Thank you. I have recorded that for {settings.owner_name}, who can follow up soon. Goodbye.")
    return Response(str(response), media_type="application/xml")


@app.post("/twilio/status")
async def status(request: Request) -> dict:
    await _validate_twilio(request)
    form = dict(await request.form())
    store.event("call_completed", form)
    return {"ok": True}


async def _validate_twilio(request: Request) -> None:
    signature = request.headers.get("X-Twilio-Signature", "")
    form = dict(await request.form())
    validator = RequestValidator(settings.twilio_auth_token)
    if not validator.validate(str(request.url), form, signature):
        raise HTTPException(status_code=403, detail="Invalid Twilio signature")
