from __future__ import annotations

import asyncio
import shlex

import httpx

from .config import Settings
from .service import CallRequest, LexiService, MessageRequest
from .store import JsonStore


class TelegramBot:
    def __init__(self, settings: Settings, service: LexiService):
        self.settings = settings
        self.service = service
        self.base = f"https://api.telegram.org/bot{settings.telegram_bot_token}"

    async def run(self) -> None:
        offset = 0
        async with httpx.AsyncClient(timeout=35) as client:
            while True:
                response = await client.get(f"{self.base}/getUpdates", params={"timeout": 30, "offset": offset})
                response.raise_for_status()
                for update in response.json().get("result", []):
                    offset = update["update_id"] + 1
                    await self.handle(client, update)

    async def handle(self, client: httpx.AsyncClient, update: dict) -> None:
        message = update.get("message", {})
        chat_id = message.get("chat", {}).get("id")
        if chat_id not in self.settings.telegram_allowed_chat_ids:
            return
        text = message.get("text", "")
        try:
            parts = shlex.split(text)
            if parts[:1] == ["/call"] and len(parts) >= 3:
                result = self.service.request_call(CallRequest(parts[1], " ".join(parts[2:])))
                reply = f"Queued call {result['id']}. Approve with /approve {result['id']}"
            elif parts[:1] == ["/text"] and len(parts) >= 3:
                result = self.service.request_message(
                    MessageRequest(parts[1], " ".join(parts[2:]))
                )
                reply = f"Queued text {result['id']}. Approve with /approve {result['id']}"
            elif parts[:1] == ["/approve"] and len(parts) == 2:
                result = self.service.approve(parts[1])
                reply = f"Call started: {result['sid']}"
            elif parts[:1] == ["/reject"] and len(parts) == 2:
                result = self.service.store.reject(parts[1])
                reply = "Rejected." if result else "Unknown or already handled request."
            elif parts[:1] == ["/pending"]:
                pending = self.service.store.list_pending()
                reply = (
                    "\n".join(
                        f"{a['id']}: {a['type']} to {a['to']} - "
                        f"{a.get('purpose') or a.get('message')}"
                        for a in pending
                    )
                    or "Nothing pending."
                )
            else:
                reply = (
                    "Commands: /call NUMBER purpose, /text NUMBER message, "
                    "/approve ID, /reject ID, /pending"
                )
        except Exception as exc:
            reply = f"Lexi error: {exc}"
        await client.post(f"{self.base}/sendMessage", json={"chat_id": chat_id, "text": reply})


def run_bot() -> None:
    settings = Settings.from_env()
    store = JsonStore(settings.data_dir)
    asyncio.run(TelegramBot(settings, LexiService(settings, store)).run())
