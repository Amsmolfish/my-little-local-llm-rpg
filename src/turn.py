#!/usr/bin/env python3
"""One turn: pack this room, score the reply, commit the player's walk.

No GPU. No campaign. The ledger believes the player, not the mouth.
"""
from __future__ import annotations

import re

from harden import pack_window, screen_output
from rooms import Rooms, is_leave
from stage import (
    echo,
    host_voice,
    looping,
    polish,
    restage,
    split_implements,
    wrong_body,
)
from tick import tick

RETRY = ("loop", "echo", "restage", "wrong-body", "host-voice", "inject", "blocked-action")

_WAIT = re.compile(
    r"\b(?:i|we)\b.{0,48}\b(?:wait|stay here|remain here|"
    r"watch the (?:world|sky|hour))\b",
    re.I,
)


def waits_for_world(player: str) -> bool:
    """Unmarked wait. Quoted speech is not a wait. A walk is not a wait."""
    t = re.sub(r'"[^"]*"', " ", player or "")
    t = re.sub(r"\s+", " ", t).strip()
    if not t or is_leave(t):
        return False
    return bool(_WAIT.search(t))


def window(
    here: str,
    who: list[str],
    look: str,
    player: str,
    facts: list[str] | None = None,
) -> str:
    """What the model is allowed to see. Rules in the system block; data marked."""
    line = (player or "").strip()
    parts = split_implements(line)
    return pack_window(
        here,
        who,
        look,
        line,
        facts=facts,
        implements=parts if len(parts) > 1 else None,
    )


def score(player: str, reply: str, look: str = "") -> dict:
    """Inspect the reply in code. polish() keeps the scene; retry means do not save it."""
    screened = screen_output(reply)
    body = screened.text
    flags: list[str] = []
    for flag in screened.flags:
        if flag not in flags:
            flags.append(flag)
    if looping(body):
        flags.append("loop")
    if echo(player, body):
        flags.append("echo")
    if restage(look, body):
        flags.append("restage")
    if wrong_body(player, body):
        flags.append("wrong-body")
    if host_voice(body):
        flags.append("host-voice")
    text = polish(body)
    return {
        "text": text,
        "flags": flags,
        "retry": any(f in RETRY for f in flags) or screened.blocked,
    }


def apply(
    rooms: Rooms,
    player: str,
    reply: str,
    look: str = "",
    clocks: dict[str, int] | None = None,
) -> dict:
    """Score the mouth, commit the walk, maybe tick. Returns the staged result."""
    result = score(player, reply, look)
    rooms.commit(player)
    facts: list[str] = []
    if clocks is not None:
        clocks, facts = tick(clocks)
    result["look"] = "" if result["retry"] else result["text"]
    result["facts"] = facts
    result["clocks"] = clocks
    return result
