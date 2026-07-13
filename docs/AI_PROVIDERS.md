# AI providers and cost

Lexi runs without an AI provider. In `none` mode it makes the call, discloses that it is automated, records one response, and ends safely. This is the lowest-risk setup and still demonstrates Twilio, approvals, signed webhooks, Telegram, and auditing.

## Recommended order

### 1. No AI key

```dotenv
LEXI_AI_PROVIDER=none
```

Use this first. Twilio provides speech recognition and its built-in `<Say>` voice, so ElevenLabs is not required.

### 2. Existing local model through Ollama

```dotenv
LEXI_AI_PROVIDER=openai_compatible
LEXI_AI_BASE_URL=http://127.0.0.1:11434/v1
LEXI_AI_MODEL=YOUR_LOCAL_MODEL
LEXI_AI_API_KEY=
```

This has no per-token API charge but requires a computer capable of running the chosen model. Ollama officially supports the OpenAI-compatible `/v1/chat/completions` endpoint.

### 3. Gemini free tier

```dotenv
LEXI_AI_PROVIDER=gemini
LEXI_AI_MODEL=gemini-2.5-flash-lite
LEXI_AI_API_KEY=YOUR_GEMINI_KEY
```

Google documents a free tier for certain Gemini models and rate limits. Free-tier prompts and responses may be used to improve Google products; review the current terms before sending private call content.

### 4. Bring your own compatible API

```dotenv
LEXI_AI_PROVIDER=openai_compatible
LEXI_AI_BASE_URL=https://YOUR_PROVIDER.example/v1
LEXI_AI_MODEL=YOUR_MODEL
LEXI_AI_API_KEY=YOUR_KEY
```

This adapter works with services that implement the relevant OpenAI Chat Completions shape. Use HTTPS for every non-loopback endpoint.

## ChatGPT, Codex, and Claude subscriptions

A ChatGPT or Codex subscription is not an OpenAI application API credential. OpenAI documents ChatGPT and API billing as separate systems. Similarly, Anthropic documents Claude subscriptions and API Console usage as separate products. Do not automate consumer CLI sessions as a production phone backend.

If an organization already runs an authenticated model gateway, point the compatible adapter at that gateway instead of asking every user to buy another key.

## ElevenLabs

ElevenLabs is optional. The MVP uses Twilio's built-in voice, which removes one account, one key, generated-audio hosting, and one cost center. Add a dedicated TTS provider only after the call flow is reliable and the improved voice quality is worth the added complexity.

## Sources

- [Gemini API billing and free tier](https://ai.google.dev/gemini-api/docs/billing)
- [Gemini API rate limits](https://ai.google.dev/gemini-api/docs/rate-limits)
- [Ollama OpenAI compatibility](https://docs.ollama.com/api/openai-compatibility)
- [OpenAI API billing is separate from ChatGPT](https://help.openai.com/en/articles/8156019-how-can-i-move-my-chatgpt-subscription-to-the-api)
- [Anthropic API usage is separate from Claude subscriptions](https://support.anthropic.com/en/articles/9876003-i-subscribe-to-a-paid-claude-ai-plan-why-do-i-have-to-pay-separately-for-api-usage-on-console)
