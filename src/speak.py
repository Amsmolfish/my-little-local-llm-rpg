#!/usr/bin/env python3
"""Speakers. Mock is the program. HTTP is a runner you already have."""
from __future__ import annotations

import json
import urllib.error
import urllib.request

from harden import split_packed
from rooms import Rooms, travel_destination


def mock_reply(
    rooms: Rooms,
    player: str,
    facts: list[str] | None = None,
) -> str:
    """A dummy beat so the host can be tried without a model.

    It writes this room. It does not recast quoted speech.
    People who stayed behind are not in the new room.
    """
    dest = travel_destination(player or "")
    if dest:
        text = dest[0].upper() + dest[1:]
        return f"{text}. Quiet. Nobody from the last room followed."
    here = rooms.here or "this room"
    who = rooms.seen_here()
    beat = (
        f"{who[0]} is still in {here}."
        if who
        else f"{here[0].upper() + here[1:]}. Empty of the last company."
    )
    # Silent clock facts are printed by the host, not recast here.
    if '"' in (player or ""):
        if who:
            return f'{beat} "I heard you," she says.'
        return beat
    return beat + " The work is unfinished."


def http_reply(base: str, prompt: str, timeout: float = 60.0) -> str:
    """One chat-completions POST. Stdlib only. You bring the runner.

    Standing rules go in the system role. The packed window body is the user role.
    """
    url = base.rstrip("/") + "/chat/completions"
    system, user = split_packed(prompt)
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": user})
    body = json.dumps(
        {
            "model": "local",
            "messages": messages,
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
        raise RuntimeError(
            f"No runner at {url} ({e}). Start your own (Kobold, llama.cpp, "
            "Ollama) and pass --http, or omit --http to use the mock speaker."
        ) from e
    try:
        return str(data["choices"][0]["message"]["content"])
    except (KeyError, IndexError, TypeError) as e:
        raise RuntimeError(f"Unexpected reply from {url}: {data!r}") from e
