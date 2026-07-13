# Lexi Calling Agent

Lexi is a small, standalone phone calling agent built with Python, FastAPI, Twilio, and an optional Telegram control surface. It does **not** require OpenClaw.

This repository is a sanitized, reproducible teaching version of a personal GPD-based calling agent. It contains no real contacts, transcripts, phone numbers, or credentials.

## How it works

```text
You -> Telegram or REST -> approval queue -> Twilio -> phone call
                                                    -> signed webhook -> Lexi
```

## What works in this classroom version

- Queue an outbound call through REST or Telegram
- Require a human `/approve` before Twilio places the call
- Handle signed Twilio voice and status webhooks
- Capture a short response for human follow-up
- Enforce call-count, estimated-cost, and call-duration limits
- Keep a local JSONL audit trail ignored by Git

## Quick start

Requirements: Python 3.11+, a Twilio number, and a public HTTPS URL that forwards to Lexi.

```powershell
git clone https://github.com/YOUR_NAME/lexi-calling-agent.git
cd lexi-calling-agent
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
Copy-Item .env.example .env
# Fill in the required Twilio, URL, and API-token settings, then:
lexi serve --host 0.0.0.0 --port 3457
```

Use a tunnel or reverse proxy for local development, then set `PUBLIC_BASE_URL` to its HTTPS origin. Configure the Twilio number's voice webhook to `POST https://YOUR_HOST/twilio/voice`.

Health check:

```powershell
Invoke-RestMethod http://127.0.0.1:3457/health
```

Queue a call (use only a number you are authorized to call):

```powershell
$headers = @{ Authorization = "Bearer $env:LEXI_API_TOKEN" }
$body = @{ to = "+12025550142"; purpose = "confirm tomorrow's study group" } | ConvertTo-Json
Invoke-RestMethod http://127.0.0.1:3457/api/calls -Method Post -Headers $headers -ContentType application/json -Body $body
```

## Telegram

Create a bot with BotFather, put its token in `.env`, and add your numeric chat ID to `TELEGRAM_ALLOWED_CHAT_IDS`. In a second terminal run:

```powershell
lexi telegram
```

Commands:

- `/call +15555550100 "confirm tomorrow's study group"`
- `/pending`
- `/approve REQUEST_ID`
- `/reject REQUEST_ID`

## Design notes

Start with the [use cases and examples](docs/USE_CASES.md), then see the [architecture](docs/ARCHITECTURE.md), [roadmap](docs/ROADMAP.md), and [security guidance](SECURITY.md). The original working system used two Node servers on a GPD plus an OpenClaw extension. This version pulls the phone runtime behind one reusable service so Telegram, REST, a CLI, or another agent can control it independently.

## Important

Automated calling and recording rules vary by location and purpose. Clearly disclose that Lexi is an automated agent, call only with appropriate permission, honor opt-outs, and do not use this example for unsolicited bulk outreach.
