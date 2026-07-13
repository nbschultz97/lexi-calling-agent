# Roadmap

## Current core

- Standalone FastAPI service
- Twilio outbound calls and signed webhooks
- Telegram queue, approve, reject, and status flow
- REST bearer authentication
- Approval, duration, daily call, and estimated-spend limits
- Local JSON/JSONL storage

## Next milestones

1. Provider-neutral bounded conversation engine with a hard turn and runtime limit.
2. Gemini tool-calling adapter.
3. ElevenLabs low-latency TTS adapter and generated-audio cleanup.
4. Google Calendar adapter with OAuth, free/busy privacy, and confirmed writes.
5. Generic chat-adapter protocol plus a small web interface.
6. Inbound receptionist policy, disclosure, voicemail, and opt-out handling.
7. Contact allowlist and CRM adapter.
8. Actual Twilio/ElevenLabs usage reconciliation.
9. Docker, Windows Task Scheduler, and Linux systemd examples.
10. Hosted relay example that requires no inbound port on the user's computer.
