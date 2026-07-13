# Use cases

Use fictional or consented numbers when testing.

## Reservations

Lexi can call a restaurant, hotel, salon, repair shop, or similar business with a bounded request:

```text
/call +12025550142 "Ask whether a table for four is available Friday at 7 PM. If not, ask for the closest available time between 6 and 8 PM."
```

A production version can return the available options in chat and require approval before accepting one.

## Appointment confirmation

```text
/call +12025550173 "Confirm the existing appointment for Tuesday at 10 AM and ask whether any documents are required."
```

## Business information

```text
/call +12025550188 "Ask whether walk-ins are accepted on Saturday, what hours the service desk is open, and whether there is a diagnostic fee."
```

This works well because the questions and acceptable outcomes are explicit.

## Calendar-aware scheduling

With a calendar adapter enabled, Lexi can:

1. Read a limited availability window.
2. Discuss compatible times with the other party.
3. Repeat the chosen date, time, timezone, and duration.
4. Create the event only after confirmation.
5. Send the owner a chat summary.

Calendar access should expose only the minimum information required. Unknown callers should hear availability, not private event titles or locations.

## Inbound receptionist

An inbound Twilio number can route a call to Lexi. Based on contact policy, Lexi can answer a basic question, take a message, mark urgency, offer a callback window, and send the result to the owner.

## Lead or inquiry qualification

Lexi can collect structured details such as name, organization, requested service, approximate timeline, budget range, and preferred callback method. It should not make pricing commitments or represent that a deal is accepted.

## One-way voice message

For a simple notification, Lexi can generate speech once, place the call, play the message, and hang up. This avoids the complexity and cost of a full conversational loop.

## Text messages

Lexi can use the same Twilio number for calls and SMS:

- queue an outbound text and require approval before sending;
- receive and audit inbound messages;
- show pending texts in the same chat interface as calls;
- optionally use the configured reasoning provider for a concise reply; and
- continue a conversation by text when calling is inconvenient.

Automatic SMS replies are disabled by default. A safer workflow is to deliver the inbound message to the owner, draft a response, and require approval.

## Poor use cases

Do not use Lexi for unsolicited bulk calling, impersonation, emergency services, harassment, secret recording, payment-card collection, legal or medical decisions, or commitments that require human authority.
