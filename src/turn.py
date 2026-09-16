#!/usr/bin/env python3
"""One turn: pack this room, score the reply, commit the player's walk.

No GPU. No campaign. The ledger believes the player, not the mouth.
"""
from __future__ import annotations

import re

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

RETRY = ("loop", "echo", "restage", "wrong-body", "host-voice")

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


def window(here: str, who: list[str], look: str, player: str) -> str:
    """What the model is allowed to see. This room, one last look, this line."""
    people = ", ".join(who) if who else "(none)"
    lines = [
        "You are the speaker of this room. Write the beat. "
        "Do not dump sheets. Do not speak as the player.",
        f"Here: {here or '(none)'}",
        f"Who: {people}",
    ]
    look = (look or "").strip()
    if look:
        lines.append("Last look: " + look)
    line = (player or "").strip()
    lines.append("Player: " + line)
    parts = split_implements(line)
    if len(parts) > 1:
        lines.append("One scene, in order:")
        for i, part in enumerate(parts, 1):
            lines.append(f"  {i}. {part}")
    return "\n".join(lines)


def score(player: str, reply: str, look: str = "") -> dict:
    """Inspect the reply in code. polish() keeps the scene; retry means do not save it."""
    flags: list[str] = []
    if looping(reply):
        flags.append("loop")
    if echo(player, reply):
        flags.append("echo")
    if restage(look, reply):
        flags.append("restage")
    if wrong_body(player, reply):
        flags.append("wrong-body")
    if host_voice(reply):
        flags.append("host-voice")
    text = polish(reply)
    return {
        "text": text,
        "flags": flags,
        "retry": any(f in RETRY for f in flags),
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
