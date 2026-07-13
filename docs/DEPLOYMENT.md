# Deployment and webhooks

## Does Lexi need an open inbound port?

Twilio needs a publicly reachable HTTPS webhook for a live, multi-turn call. Your computer does **not** need router port-forwarding or a service bound to every network interface.

Run Lexi on loopback:

```powershell
lexi serve --host 127.0.0.1 --port 3457
```

Then choose one public-webhook pattern.

For Twilio, route only the required public paths:

- `POST /twilio/voice`
- `POST /twilio/respond`
- `POST /twilio/status`
- `POST /twilio/sms`

Keep `/api/*`, `/health`, `/docs`, and `/openapi.json` private.

## Option 1: outbound tunnel

An outbound tunnel such as Tailscale Funnel, Cloudflare Tunnel, or ngrok provides a public HTTPS hostname and forwards requests to `127.0.0.1`. The local service remains loopback-only and no router port is opened.

The webhook URL is still public, so Twilio signature validation, narrow routes, rate limits, and prompt patching remain required.

## Option 2: hosted relay

Deploy a small webhook relay to a cloud service. It validates Twilio, forwards only the required event data over an authenticated outbound channel, and returns TwiML. This avoids exposing the personal computer at all and is usually the better long-running design.

## Option 3: Twilio Functions

Twilio Functions or Studio can host the public call-control edge. They can return TwiML, collect speech, and call a private backend through an authenticated outbound mechanism.

## One-way calls

Some one-way calls can use inline TwiML or hosted audio and do not require a conversational webhook on the local computer. Multi-turn conversation still needs a reachable call-control endpoint somewhere.

## Production checklist

- Bind the application to `127.0.0.1`.
- Use HTTPS at the public edge.
- Validate every Twilio signature.
- Authenticate non-Twilio control endpoints.
- Expose only webhook paths, not health, docs, logs, or approval APIs.
- Apply request-size and rate limits at the edge.
- Use a stable hostname and configure callback retries.
- Never place API keys in URLs.
- Store provider credentials in a secret manager.
- Test failure, silence, duplicate callback, and provider-timeout paths.

## Provider documentation

- [Twilio voice webhooks](https://www.twilio.com/docs/usage/webhooks/voice-webhooks)
- [Twilio webhook security](https://www.twilio.com/docs/usage/security)
- [Tailscale Funnel](https://tailscale.com/docs/reference/tailscale-cli/funnel)
