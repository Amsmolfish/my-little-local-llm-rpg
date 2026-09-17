#!/usr/bin/env python3
"""Chronostasis early-access local host (toy).

Talks to an OpenAI-compatible local runner (KoboldCpp / llama.cpp server)
at http://127.0.0.1:8080/v1 by default. No weights ship with this repo.
"""
from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEMO = HERE / "demo_play"
DEFAULT_BASE = "http://127.0.0.1:8080/v1"


def load_demo() -> str:
    parts: list[str] = []
    for name in ("00-START.md", "01-LAW.md"):
        p = DEMO / name
        if p.is_file():
            parts.append(p.read_text(encoding="utf-8").strip())
    if not parts:
        return "You are the speaker for a small text RPG. Stay in the scene."
    return "\n\n".join(parts)


def chat_completion(base: str, messages: list[dict], max_tokens: int = 512) -> str:
    url = base.rstrip("/") + "/chat/completions"
    body = json.dumps(
        {
            "messages": messages,
            "max_tokens": max_tokens,
            "temperature": 0.8,
            "stream": False,
        }
    ).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=600) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.URLError as e:
        raise SystemExit(
            f"Cannot reach local runner at {url}\n"
            f"  ({e})\n"
            f"Start KoboldCpp or llama.cpp first — see README.md and scripts/serve_kobold.sh"
        ) from e
    choices = data.get("choices") or []
    if not choices:
        raise SystemExit(f"Empty response from runner: {data!r}")
    msg = choices[0].get("message") or {}
    return (msg.get("content") or "").strip()


def print_help() -> None:
    print(
        """
Commands
  /help     this text
  /quit     leave
  /new      reset the demo hour (keeps the runner)
  /system   show the packed demo prompt

Type what you do. "Quoted speech" is heard. Unquoted action is seen.
""".strip()
    )


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Chronostasis early-access local host toy")
    ap.add_argument(
        "--http",
        default=DEFAULT_BASE,
        help=f"OpenAI-compatible base URL (default {DEFAULT_BASE})",
    )
    ap.add_argument("--max-tokens", type=int, default=512)
    args = ap.parse_args(argv)

    system = load_demo()
    messages: list[dict] = [{"role": "system", "content": system}]

    print("Chronostasis early-access local host (toy)")
    print(f"Runner: {args.http}")
    print("Demo: counting-house threshold. Type /help. 18+ fiction only.\n")

    # Opening beat
    messages.append(
        {
            "role": "user",
            "content": "I push the wet door and stamp my boots. What do I see?",
        }
    )
    try:
        opening = chat_completion(args.http, messages, args.max_tokens)
    except SystemExit as e:
        print(e, file=sys.stderr)
        return 2
    messages.append({"role": "assistant", "content": opening})
    print(opening)
    print()

    while True:
        try:
            line = input("> ").rstrip("\n")
        except (EOFError, KeyboardInterrupt):
            print("\nbye")
            return 0
        raw = line.strip()
        if not raw:
            continue
        low = raw.lower()
        if low in {"/q", "/quit", "/exit"}:
            print("bye")
            return 0
        if low in {"/h", "/help"}:
            print_help()
            continue
        if low == "/new":
            messages = [{"role": "system", "content": load_demo()}]
            print("(demo hour reset)")
            continue
        if low == "/system":
            print(messages[0]["content"])
            continue

        messages.append({"role": "user", "content": raw})
        # keep context bounded for the toy
        if len(messages) > 24:
            messages = [messages[0]] + messages[-22:]
        reply = chat_completion(args.http, messages, args.max_tokens)
        messages.append({"role": "assistant", "content": reply})
        print()
        print(reply)
        print()


if __name__ == "__main__":
    raise SystemExit(main())
