from __future__ import annotations

import argparse
import os

import uvicorn

from .telegram import run_bot


def main() -> None:
    parser = argparse.ArgumentParser(prog="lexi")
    sub = parser.add_subparsers(dest="command", required=True)
    serve = sub.add_parser("serve", help="Run the HTTP/Twilio webhook server")
    serve.add_argument("--host", default=os.getenv("LEXI_BIND_HOST", "127.0.0.1"))
    serve.add_argument("--port", type=int, default=3457)
    sub.add_parser("telegram", help="Run the Telegram command bot")
    args = parser.parse_args()
    if args.command == "serve":
        uvicorn.run("lexi.app:app", host=args.host, port=args.port)
    else:
        run_bot()


if __name__ == "__main__":
    main()
