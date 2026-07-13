# Cost guide

This guide uses United States pricing visible in July 2026. Telecom prices vary by country, destination, number type, carrier fees, taxes, and optional features.

## Required base cost

For live phone calls, Twilio is the only required paid provider in the default configuration.

- US local number: approximately $1.15 per month
- Outbound US/Canada calls: approximately $0.014 per minute
- Inbound calls to a US local number: approximately $0.0085 per minute
- Default Gather speech recognition: approximately $0.02 each time Lexi listens for a response

A multi-turn call can have several Gather requests, so estimate both minutes and turns:

```text
monthly estimate =
  phone number
  + call minutes
  + speech-recognition requests
  + optional AI
  + optional premium TTS
```

## Example estimates

Assumptions:

- One US local number
- Outbound calls only
- Two minutes per call
- Two speech-recognition turns per call
- No paid AI or premium TTS

| Calls/month | Voice minutes | Gather requests | Approximate total |
|---:|---:|---:|---:|
| 10 | 20 | 20 | $1.83 |
| 50 | 100 | 100 | $4.55 |
| 100 | 200 | 200 | $7.95 |

Longer conversations and more turns increase costs. Recording, transcription, answering-machine detection, SMS, toll-free numbers, and other Twilio features are separate charges.

US long-code SMS currently starts around $0.0083 per inbound or outbound segment, before carrier fees and registration costs. Long messages may be split into multiple billable segments. Telegram avoids SMS charges for owner controls and summaries.

## AI reasoning

- No-AI mode: no model cost.
- Local Ollama: no per-request API charge, but the computer provides the hardware and electricity.
- Gemini: Google provides a free tier for selected models and regions, subject to current rate limits and data-use terms.
- OpenAI, Anthropic, or another hosted provider: usage-based API billing. Consumer ChatGPT/Codex and Claude subscriptions do not include application API usage.

## Voice quality

The default configuration uses Twilio's built-in `<Say>` voice, avoiding another provider.

ElevenLabs is optional. Its public API pricing currently lists Flash/Turbo text-to-speech around $0.05 per 1,000 characters, with a free allowance. A short conversational response is usually far below 1,000 characters, but many turns and calls accumulate.

## Chat and calendar

- Telegram's Bot API is free.
- The local JSON calendar adapter is free.
- Google or Microsoft calendar APIs may be available within existing account quotas, but hosting, organizational policies, and OAuth administration can introduce indirect costs.
- Outbound tunnels may have free development tiers; stable domains, production bandwidth, or hosted relays may cost extra.

## Official pricing pages

- [Twilio US Voice pricing](https://www.twilio.com/en-us/voice/pricing/us)
- [Twilio US SMS pricing](https://www.twilio.com/en-us/sms/pricing/us)
- [Gemini API billing](https://ai.google.dev/gemini-api/docs/billing)
- [Gemini API rate limits](https://ai.google.dev/gemini-api/docs/rate-limits)
- [ElevenLabs API pricing](https://elevenlabs.io/pricing/api)
- [Telegram APIs](https://core.telegram.org/api)
