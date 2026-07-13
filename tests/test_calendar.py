import json

from lexi.calendar import JsonCalendarAdapter


def test_json_calendar_exposes_limited_context(tmp_path):
    path = tmp_path / "calendar.json"
    path.write_text(
        json.dumps(
            {
                "events": [
                    {
                        "start": "2026-08-14T13:00:00+00:00",
                        "end": "2026-08-14T14:00:00+00:00",
                        "label": "busy",
                    }
                ]
            }
        ),
        encoding="utf-8",
    )
    context = JsonCalendarAdapter(path, "UTC").context()
    assert "busy" in context
    assert "2026-" not in context
