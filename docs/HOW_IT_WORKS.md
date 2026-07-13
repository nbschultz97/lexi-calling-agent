# How the full conversational system works

## Provider roles

- **Twilio** places and receives telephone calls, captures speech, and requests TwiML instructions from Lexi.
- **Gemini Flash** is the reasoning engine. It receives the conversation history, a short system prompt, allowed tool definitions, and limited context such as calendar availability.
- **ElevenLabs Turbo** converts each short model response into natural speech.
- **Calendar adapters** read availability and, when policy allows, create confirmed events.
- **A chat adapter** queues calls, asks for approval, and delivers summaries or urgent messages.

## Conversation loop

1. Twilio connects the call and requests instructions from Lexi.
2. Lexi plays a short disclosure and greeting.
3. Twilio captures the other person's speech.
4. Lexi appends the transcript to a bounded conversation history.
5. Gemini chooses either a short spoken response or an allowed tool call.
6. Lexi executes the tool, returns its structured result to Gemini, and asks for the final spoken response.
7. ElevenLabs generates audio for that response.
8. Twilio plays the audio and listens for the next turn.
9. The loop stops on completion, opt-out, silence, a turn cap, or a runtime cap.
10. Lexi writes an audit record and sends a concise chat summary.

The same service can receive SMS webhooks, audit the message, and either queue a human-approved response or produce a bounded automatic reply when that policy is explicitly enabled.

## Why it can sound natural

- Spoken responses are kept to one to three sentences.
- The prompt tells the model that people are listening, not reading.
- Conversation history is preserved between turns.
- Tool results are converted into natural language before being spoken.
- A low-latency model and low-latency TTS format reduce pauses.
- The greeting and purpose are prepared before the call.
- Silence, retries, and failure paths are explicit.
- The system repeats dates, times, names, and commitments for confirmation.

Natural speech does not come from hiding that the caller is automated. Lexi should disclose that clearly while still speaking concisely and professionally.

## Tool calling

The original design exposed four bounded tools:

- `check_calendar`
- `schedule_event`
- `send_chat_message`
- `take_message`

Additional tools such as CRM lookup or reservation submission should have narrow schemas and separate approval rules. The model should never receive arbitrary shell or unrestricted network access.

## Reliability controls

- Hard maximum turns and total runtime
- Twilio request-signature verification
- Idempotency for repeated callbacks
- Per-call state keyed by Twilio Call SID
- Generated-audio expiry and cleanup
- Provider timeouts and fallback speech
- Contact policy for known versus unknown callers
- Daily call and cost caps
- Post-call transcript and summary
