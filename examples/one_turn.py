#!/usr/bin/env python3
"""One canned turn. Not a game you launch.

Default: a mock reply (clerk, counting-house, cellar). No HTTP, no save files.
Pass --http URL only if you already have an OpenAI-compat runner.

  python3 examples/one_turn.py
  python3 examples/one_turn.py --http http://127.0.0.1:8080/v1
"""
from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from rooms import Rooms
from turn import apply, window

COUNTING = "a counting-house. A clerk at a desk."
PLAYER = "I walk into a cellar under the counting-house."
MOCK_REPLY = (
    "The cellar is cool. Water ticks on stone. "
    "The clerk is not here. A ledger step ends at the dark."
)


def call_http(base: str, prompt: str, timeout: float = 60.0) -> str:
    """One chat-completions POST. Stdlib only. You bring the runner."""
    url = base.rstrip("/") + "/chat/completions"
    body = json.dumps(
        {
            "model": "local",
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.8,
        }
    ).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.URLError as e:
        raise SystemExit(
            f"No runner at {url} ({e}). Start your own (Kobold, llama.cpp, "
            "Ollama) and pass --http, or omit --http to use the canned reply."
        ) from e
    try:
        return str(data["choices"][0]["message"]["content"])
    except (KeyError, IndexError, TypeError) as e:
        raise SystemExit(f"Unexpected reply from {url}: {data!r}") from e


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "--http",
        metavar="URL",
        help="OpenAI-compat base (e.g. http://127.0.0.1:8080/v1). Off by default.",
    )
    p.add_argument(
        "--player",
        default=PLAYER,
        help="Player line. Default is a walk from the counting-house.",
    )
    args = p.parse_args(argv)

    rooms = Rooms()
    rooms.note_here(COUNTING)
    rooms.note_seen(["Clerk"])
    look = (
        "The clerk traces the ledger with one finger. She has not closed it. "
        "The east door is still unbarred."
    )
    prompt = window(rooms.here, rooms.seen_here(), look, args.player)
    reply = call_http(args.http, prompt) if args.http else MOCK_REPLY
    result = apply(rooms, args.player, reply, look=look)

    print("--- window (this room only) ---")
    print(prompt)
    print("--- reply ---")
    print(reply)
    print("--- staged ---")
    print("flags:", ", ".join(result["flags"]) or "(none)")
    print("retry:", result["retry"])
    print("look saved:" if result["look"] else "look not saved (retry)")
    if result["look"]:
        print(result["look"])
    print("--- map ---")
    print(rooms.dumps(), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
