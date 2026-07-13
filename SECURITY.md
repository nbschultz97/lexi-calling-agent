# Security

Never commit provider credentials, phone numbers, contacts, call recordings, or transcripts. Copy `.env.example` to `.env` locally.

The REST control endpoints require `Authorization: Bearer <LEXI_API_TOKEN>`. Telegram chat IDs are allowlisted, and Twilio webhook requests are signature-checked. Keep the HTTP service behind HTTPS and do not expose it with the example token unchanged.

If you derived this project from an older Lexi installation, rotate all Twilio, ElevenLabs, Gemini, Telegram, and calendar credentials first. The historical implementation stored several credentials directly in source code.

Before calling anyone, obtain consent where required, identify the automated agent clearly, honor opt-outs, and follow local recording, telemarketing, robocall, and do-not-call rules. This repository is a classroom reference, not legal advice.
