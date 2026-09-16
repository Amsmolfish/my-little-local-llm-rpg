#!/usr/bin/env python3
"""A few turns at a counting-house. Not a game you launch.

Mock speaker by default (no model). Pass --http if you already have a runner.

  python3 examples/host.py
  python3 examples/host.py --http http://127.0.0.1:8080/v1
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from host import Session, mock_speaker
from speak import http_reply


def http_speaker(base: str):
    def get_reply(prompt: str) -> str:
        try:
            return http_reply(base, prompt)
        except RuntimeError as e:
            raise SystemExit(str(e)) from e

    return get_reply


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "--http",
        metavar="URL",
        help="OpenAI-compat base. Off by default (mock speaker).",
    )
    args = p.parse_args(argv)

    session = Session.start()
    get_reply = http_speaker(args.http) if args.http else mock_speaker(session)

    print("This is the stage. Type what you do. /help")
    print(session.status())
    while True:
        try:
            line = input("you> ")
        except (EOFError, KeyboardInterrupt):
            print()
            break
        out = session.handle(line, get_reply)
        if out is None:
            break
        if out:
            print(out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
