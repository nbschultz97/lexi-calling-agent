# Chat interfaces

A chat interface is the easiest way to operate Lexi because it supports drafting, approval, status, and summaries without building a dashboard.

## Telegram

1. Create a bot through BotFather.
2. Store the bot token in `TELEGRAM_BOT_TOKEN`.
3. Determine your numeric chat ID.
4. Put allowed IDs in `TELEGRAM_ALLOWED_CHAT_IDS`.
5. Start the bot with `lexi telegram`.

Commands included in this repository:

- `/call NUMBER "purpose"`
- `/text NUMBER "message"`
- `/pending`
- `/approve REQUEST_ID`
- `/reject REQUEST_ID`

The bot ignores messages from chat IDs that are not allowlisted.

## Other chat systems

Slack, Discord, Matrix, Signal bridges, Teams, or a web chat can implement the same four operations:

```text
request_call(to, purpose)
request_message(to, message)
list_pending()
approve(request_id)
reject(request_id)
```

The simplest adapter calls Lexi's authenticated REST API and formats the result for that platform. Keep platform credentials in a secret manager, map platform identities to an allowlist, and preserve the approval step.

Post-call messages should include:

- who was called;
- whether the call connected;
- a short summary;
- confirmed dates or commitments;
- follow-up actions; and
- estimated duration or cost.
