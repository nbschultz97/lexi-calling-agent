# Architecture

Lexi separates interfaces, policy, telephony, conversation, tools, and storage.

```text
Interfaces: Telegram | REST | web UI | Slack | Discord | another agent
                              |
Policy: identity allowlist | approval | limits | audit | opt-out
                              |
Telephony: Twilio calls, speech capture, status callbacks, signed webhooks
                              |
Conversation: reasoning model -> tool calls -> short response -> TTS
                              |
Tools: calendar | contacts | messages | CRM | reservations
                              |
Storage: pending actions | transcripts | summaries | cost events
```

The interface never calls Twilio directly. Every interface submits the same structured request to the service layer, which applies approval and spending policy first.

Provider adapters should remain replaceable:

- Twilio can be replaced by another telephony provider.
- Gemini can be replaced by another model with tool calling.
- ElevenLabs can be replaced by another TTS provider.
- Telegram can be replaced by any chat or web interface.
- Google Calendar can be replaced by Microsoft Graph, CalDAV, or another calendar API.

## Safety boundary

- Outbound calls require approval by default.
- Chat identities are allowlisted.
- REST control endpoints require a bearer token.
- Twilio webhooks require signature validation.
- Servers bind to loopback by default.
- Calls have count, estimated-spend, duration, turn, and runtime limits.
- Calendar writes and other external commitments require explicit policy.
- Every request, approval, transcript, tool call, and completion is auditable.
