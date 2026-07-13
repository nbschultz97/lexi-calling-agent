# Roadmap

## Current reproducible MVP

- Standalone FastAPI service
- Twilio outbound calls and signed webhooks
- Telegram queue/approve/reject flow
- Approval, duration, daily call, and estimated-spend limits
- Local JSON/JSONL storage with no external database

The current conversation handler is intentionally conservative: it records the callee's first response and promises a human follow-up. This makes the repository safe to demonstrate before adding an unconstrained conversational model.

## Next milestones

1. Provider-neutral conversation engine with bounded turns and a hard timeout.
2. ElevenLabs TTS adapter with generated-audio cleanup.
3. Inbound-call policy, disclosure, consent, voicemail, and opt-out handling.
4. Contacts import with an explicit allowlist; never publish real contacts.
5. Calendar adapter using OAuth rather than a shared URL token.
6. Actual Twilio usage reconciliation instead of conservative cost estimates.
7. Docker, Windows Task Scheduler, and Linux systemd deployment examples.

