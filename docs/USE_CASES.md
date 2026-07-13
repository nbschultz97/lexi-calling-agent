# Use cases and examples

These examples use fictional names and reserved `555` phone numbers. Only call people who have agreed to receive the call.

## Useful classroom demos

### Confirm a study group

```text
/call +12025550142 "Confirm whether Thursday's RTIC study group still starts at 6 PM"
Lexi: Queued call a1b2c3d4e5. Approve with /approve a1b2c3d4e5
/approve a1b2c3d4e5
```

Lexi introduces itself as an automated assistant, explains the reason for calling, records the response, and leaves the final decision with its owner.

### Ask a business for basic information

```text
/call +12025550173 "Ask whether the repair desk is open Saturday and whether appointments are required"
```

This is a good bounded task: there is a clear question, no purchase authority, and no sensitive information is needed.

### Appointment confirmation

```powershell
$headers = @{ Authorization = "Bearer $env:LEXI_API_TOKEN" }
$body = @{
  to = "+12025550188"
  purpose = "Confirm the previously scheduled appointment for Tuesday at 10 AM"
} | ConvertTo-Json
Invoke-RestMethod http://127.0.0.1:3457/api/calls `
  -Method Post -Headers $headers -ContentType application/json -Body $body
```

## What the original GPD Lexi demonstrated

The personal system that inspired this teaching repository has been able to:

- place two-way calls using Twilio, Gemini, and an ElevenLabs voice;
- deliver one-way voice messages;
- look up approved contacts by name;
- answer inbound calls and route the conversation by context;
- use a custom purpose, greeting, voice, and system prompt per call;
- write call status, turn counts, and transcripts to a private local log;
- read limited calendar context for scheduling questions;
- send private Telegram summaries after calls; and
- restart its two local voice services automatically after a GPD reboot.

Those capabilities show that the architecture works; they are not an invitation to publish personal contacts or deploy unrestricted calling. The classroom repository starts with a smaller, safer workflow and lists advanced adapters in the roadmap.

## Poor use cases

Do not use this project for unsolicited bulk calls, impersonation, emergency services, harassment, collecting payment credentials, bypassing consent, or secretly recording people. Lexi should not make commitments, purchases, legal representations, or medical decisions.
