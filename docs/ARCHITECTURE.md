# Architecture

Lexi is independent of OpenClaw. The HTTP service owns Twilio webhooks and action approval; Telegram and future interfaces call the same `LexiService`.

```text
Telegram / REST / future CLI
           |
     approval queue
           |
      LexiService ---- JSONL audit log
           |
         Twilio <---- HTTPS webhook ---- FastAPI
```

The original GPD version mixed OpenClaw tool registration, hard-coded provider credentials, machine-specific paths, and the phone runtime. This repository keeps adapters thin and configuration in environment variables. Personal contacts, transcripts, call logs, API keys, and phone numbers are never committed.

## Safety boundary

- Outbound calls require explicit approval by default.
- Telegram commands are ignored unless the numeric chat ID is allowlisted.
- Twilio webhooks require a valid signature.
- Calls have daily count, estimated-spend, and duration caps.
- Every request, approval, transcript, and completion is locally audited.

