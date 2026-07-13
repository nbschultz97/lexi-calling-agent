# Lexi Calling Agent

Lexi is a standalone reference architecture for an AI phone assistant. It combines telephony, conversational reasoning, natural-sounding speech, calendar context, and an optional chat control interface. It does **not** require OpenClaw or any other agent runtime.

The repository contains a small, safe core that can queue and approve calls, accept signed Twilio webhooks, record a response, and report status through Telegram or REST. The documentation also explains the full conversational design: Gemini reasoning, ElevenLabs speech, Twilio calling, calendar tools, contact context, call logs, and chat summaries.

## What Lexi can be used for

- Requesting or confirming restaurant, hotel, salon, and service reservations
- Confirming appointments, delivery windows, operating hours, or availability
- Calling a business to gather structured information
- Acting as an inbound receptionist and taking messages
- Qualifying an inquiry before handing it to a person
- Coordinating a meeting using calendar availability
- Creating a calendar event after the other party confirms the details
- Sending the owner a call summary and follow-up actions in chat
- Delivering a one-way voice message when a conversation is unnecessary

Always identify the automated assistant, call only when appropriate, and follow consent, recording, robocall, telemarketing, and do-not-call rules.

## Architecture

```text
Chat UI / REST / another agent
             |
       approval queue
             |
          Twilio  <---- signed HTTPS webhooks ---->  Lexi
                                                        |
                    +-----------------------------------+------------------+
                    |                                   |                  |
              Gemini reasoning                  ElevenLabs TTS       Calendar tools
                    |                                   |                  |
              short response  -----------------> natural audio       availability/events
                    |
              call log + chat summary
```

Telegram is the included chat adapter because it is easy to run as a bot. Discord, Slack, Signal, Matrix, a web UI, or another agent can use the same REST service and approval model.

## Included today

- Standalone Python/FastAPI service
- Twilio outbound call creation and signed webhook handling
- Human approval before calls by default
- Telegram queue, approve, reject, and pending commands
- REST bearer-token authentication
- Duration, daily call-count, and estimated-spend limits
- Local JSON/JSONL audit storage excluded from Git
- A conservative response-capture flow suitable for initial deployment
- Bounded multi-turn conversation with a provider-neutral reasoning interface
- No-AI, Gemini, and OpenAI-compatible/Ollama reasoning modes
- Twilio's built-in speech recognition and voice as the zero-extra-key default
- Optional local JSON calendar context

ElevenLabs and live Google/Microsoft calendar adapters remain optional upgrades. See [AI providers and cost](docs/AI_PROVIDERS.md), [How the full system works](docs/HOW_IT_WORKS.md), and the [roadmap](docs/ROADMAP.md).

## Quick start

Requirements:

- Python 3.11+
- A Twilio account and voice-capable number
- A public HTTPS webhook URL for live Twilio callbacks
- Telegram only if you want the included chat interface

```powershell
git clone https://github.com/nbschultz97/lexi-calling-agent.git
cd lexi-calling-agent
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
Copy-Item .env.example .env
```

Fill in the required values in `.env`, then run Lexi on loopback:

```powershell
lexi serve --host 127.0.0.1 --port 3457
Invoke-RestMethod http://127.0.0.1:3457/health
```

Do not bind Lexi directly to a public interface. For live calls, use a tunnel or hosted relay described in [Deployment and webhooks](docs/DEPLOYMENT.md).

## Queue a call over REST

```powershell
$headers = @{ Authorization = "Bearer $env:LEXI_API_TOKEN" }
$body = @{
  to = "+12025550142"
  purpose = "Ask whether a table for four is available Friday at 7 PM"
} | ConvertTo-Json

Invoke-RestMethod http://127.0.0.1:3457/api/calls `
  -Method Post -Headers $headers -ContentType application/json -Body $body
```

## Use Telegram

Create a bot with BotFather, put its token and your numeric chat ID in `.env`, then run:

```powershell
lexi telegram
```

Example:

```text
/call +12025550142 "Ask whether a table for four is available Friday at 7 PM"
/pending
/approve REQUEST_ID
```

See [Chat interfaces](docs/CHAT_INTERFACES.md) for Telegram setup and other adapter options.

## Documentation

- [Use cases](docs/USE_CASES.md)
- [AI providers and cost](docs/AI_PROVIDERS.md)
- [How the full conversational system works](docs/HOW_IT_WORKS.md)
- [Calendar integrations](docs/CALENDAR_INTEGRATIONS.md)
- [Chat interfaces](docs/CHAT_INTERFACES.md)
- [Deployment and webhook security](docs/DEPLOYMENT.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Roadmap](docs/ROADMAP.md)
- [Security](SECURITY.md)
