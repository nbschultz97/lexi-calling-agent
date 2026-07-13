from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path
from threading import Lock
from uuid import uuid4


class JsonStore:
    def __init__(self, data_dir: Path):
        self.data_dir = data_dir
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.pending_path = data_dir / "pending.json"
        self.events_path = data_dir / "events.jsonl"
        self._lock = Lock()

    def _pending(self) -> dict:
        try:
            return json.loads(self.pending_path.read_text(encoding="utf-8"))
        except (FileNotFoundError, json.JSONDecodeError):
            return {}

    def queue(self, action: dict) -> dict:
        with self._lock:
            actions = self._pending()
            action = {**action, "id": uuid4().hex[:10], "status": "pending", "created_at": _now()}
            actions[action["id"]] = action
            self.pending_path.write_text(json.dumps(actions, indent=2), encoding="utf-8")
            self.event("queued", action)
            return action

    def approve(self, action_id: str) -> dict | None:
        with self._lock:
            actions = self._pending()
            action = actions.get(action_id)
            if not action or action["status"] != "pending":
                return None
            action["status"] = "approved"
            action["approved_at"] = _now()
            self.pending_path.write_text(json.dumps(actions, indent=2), encoding="utf-8")
            self.event("approved", action)
            return action

    def reject(self, action_id: str) -> dict | None:
        with self._lock:
            actions = self._pending()
            action = actions.get(action_id)
            if not action or action["status"] != "pending":
                return None
            action["status"] = "rejected"
            self.pending_path.write_text(json.dumps(actions, indent=2), encoding="utf-8")
            self.event("rejected", action)
            return action

    def list_pending(self) -> list[dict]:
        return [a for a in self._pending().values() if a["status"] == "pending"]

    def event(self, kind: str, payload: dict) -> None:
        record = {"timestamp": _now(), "kind": kind, "payload": payload}
        with self.events_path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(record) + "\n")

    def today_calls(self) -> int:
        return self.today_count("call_started")

    def today_count(self, kind: str) -> int:
        today = datetime.now(UTC).date().isoformat()
        try:
            lines = self.events_path.read_text(encoding="utf-8").splitlines()
        except FileNotFoundError:
            return 0
        return sum(
            1 for line in lines
            if (record := json.loads(line))["timestamp"].startswith(today)
            and record["kind"] == kind
        )


def _now() -> str:
    return datetime.now(UTC).isoformat()
