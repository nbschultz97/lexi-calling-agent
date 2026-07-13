# Roadmap

## Current core

- Standalone FastAPI service
- Twilio outbound calls and signed webhooks
- Telegram queue, approve, reject, and status flow
- REST bearer authentication
- Approval, duration, daily call, and estimated-spend limits
- Local JSON/JSONL storage
- Bounded provider-neutral conversation engine
- No-AI, Gemini, and OpenAI-compatible reasoning modes
- Local JSON calendar context
- Approval-gated outbound SMS and signed inbound SMS handling

## Next milestones

1. Tool-calling contract for calendar and message actions.
2. ElevenLabs low-latency TTS adapter and generated-audio cleanup.
3. Google Calendar adapter with OAuth, free/busy privacy, and confirmed writes.
4. Generic chat-adapter protocol plus a small web interface.
5. Inbound receptionist policy, disclosure, voicemail, and opt-out handling.
6. Contact allowlist and CRM adapter.
7. Actual Twilio/AI usage reconciliation.
8. Persistent/expiring call-session storage for multi-worker deployments.
9. Docker, Windows Task Scheduler, and Linux systemd examples.
10. Hosted relay example that requires no inbound port on the user's computer.
