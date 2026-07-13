# Calendar integrations

Calendar awareness turns a calling bot into a scheduling assistant, but it also creates a privacy and commitment boundary.

## Read flow

A calendar adapter should return normalized events or free/busy blocks for a limited date range. Lexi can cache that result briefly, merge multiple calendars, and provide the reasoning model only what is required for the call.

Prefer:

- free/busy windows instead of private event titles;
- explicit timezone information;
- a seven-day or smaller query window;
- a short cache to reduce latency and API usage; and
- separate rules for known and unknown callers.

## Write flow

When the other party selects a time:

1. Check availability again.
2. Repeat the date, time, timezone, duration, and purpose.
3. Obtain confirmation.
4. Create the event through the calendar API.
5. Refresh the cached schedule.
6. Send the owner a chat confirmation.

If event creation fails, Lexi should say it recorded the request and send a follow-up task rather than claiming the event exists.

## Adapter options

- Google Calendar API using OAuth
- Microsoft Graph Calendar
- CalDAV
- A small organization-owned calendar relay

The original system combined a Google Apps Script relay for one calendar and a Google Workspace CLI for another. A reusable implementation should use standard OAuth, configurable account IDs, configurable timezone, and a provider-neutral `CalendarAdapter` interface.

## Suggested interface

```python
class CalendarAdapter:
    async def availability(self, start, end, timezone): ...
    async def create_event(self, title, start, end, notes): ...
```

Calendar credentials belong in a secret manager, not source code.
