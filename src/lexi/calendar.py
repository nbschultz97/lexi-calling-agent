from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo


class CalendarAdapter:
    def context(self) -> str:
        return "Calendar access is disabled."


@dataclass
class JsonCalendarAdapter(CalendarAdapter):
    path: Path
    timezone: str

    def context(self) -> str:
        try:
            payload = json.loads(self.path.read_text(encoding="utf-8"))
        except (FileNotFoundError, json.JSONDecodeError):
            return "No calendar availability is configured."
        events = payload.get("events", [])[:20]
        if not events:
            return "No calendar events are configured."
        zone = ZoneInfo(self.timezone)
        lines = []
        for event in events:
            start = datetime.fromisoformat(event["start"]).astimezone(zone)
            end = datetime.fromisoformat(event["end"]).astimezone(zone)
            label = event.get("label", "busy")
            lines.append(f"- {start:%a %b %d, %I:%M %p}-{end:%I:%M %p}: {label}")
        return "Calendar context (treat labels as private):\n" + "\n".join(lines)


def build_calendar(provider: str, path: Path, timezone: str) -> CalendarAdapter:
    if provider == "json":
        return JsonCalendarAdapter(path, timezone)
    return CalendarAdapter()
