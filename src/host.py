#!/usr/bin/env python3
"""A small interactive host. Not a campaign. Not a backend.

Type what you do. Slash commands talk to the host, not the room.
The mock speaker is the program. Pass a real speaker if you have a runner.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from fortune import note as fortune_note
from fortune import roll as fortune_roll
from rooms import Rooms
from speak import mock_reply
from tick import tick
from turn import score, waits_for_world, window

COUNTING = "a counting-house. A clerk at a desk."
OPEN_LOOK = (
    "The clerk traces the ledger with one finger. She has not closed it. "
    "The east door is still unbarred."
)
HELP = """
  Type what you do. Slash commands talk to the host.

    I walk to the door.
        You act. Nobody hears the sentence. They see you walk.
    "Where am I?"
        You speak. They hear the words in the quotes.
    (that was the wrong person)
        A note to the host. The room does not hear it.

    /status    here and who
    /map       the disk map
    /retry     last line again
    /fortune   the host rolls (the room does not see the die)
    /help
    /quit
""".strip(
    "\n"
)
NUDGE = (
    "Write the scene only. Do not recap. Do not speak as the player. "
    "Do not ask what happens next."
)
_NOTE_ONLY = re.compile(r"^\([^)]*\)$")


def play_text(line: str) -> str:
    """Strip host notes in parentheses. Quotes stay."""
    return re.sub(r"\([^)]*\)", " ", line or "").strip()


@dataclass
class Session:
    rooms: Rooms
    look: str = ""
    clocks: dict[str, int] = field(default_factory=lambda: {"away": 0})
    last_player: str = ""
    rng: object | None = None

    @classmethod
    def start(cls) -> "Session":
        rooms = Rooms()
        rooms.note_here(COUNTING)
        rooms.note_seen(["Clerk"])
        return cls(rooms=rooms, look=OPEN_LOOK)

    def status(self) -> str:
        who = ", ".join(self.rooms.seen_here()) or "(none)"
        return f"here: {self.rooms.here or '(none)'}\nwho:  {who}"

    def slash(self, raw: str) -> str | None:
        cmd = raw.strip()
        if cmd.startswith("/"):
            cmd = cmd[1:]
        name, _, _rest = cmd.partition(" ")
        name = name.lower()
        if name in {"quit", "q"}:
            return None
        if name in {"help", "h", "?"}:
            return HELP
        if name == "status":
            return self.status()
        if name == "map":
            return self.rooms.dumps().rstrip()
        if name == "fortune":
            return fortune_note(fortune_roll(self.rng))
        if name == "retry":
            if not self.last_player:
                return "nothing to retry"
            return "retry"
        return f"unknown command: /{name}. /help"

    def play(self, player: str, get_reply) -> str:
        """One action. get_reply(prompt) -> model or mock text."""
        self.last_player = player
        facts: list[str] = []
        if waits_for_world(player):
            self.clocks, facts = tick(self.clocks)
        prompt = window(
            self.rooms.here,
            self.rooms.seen_here(),
            self.look,
            player,
            facts=facts or None,
        )
        reply = get_reply(prompt)
        result = score(player, reply, self.look)
        if result["retry"]:
            prompt = prompt + "\n" + NUDGE
            reply = get_reply(prompt)
            result = score(player, reply, self.look)
        self.rooms.commit(player)
        lines: list[str] = []
        if facts:
            lines.append(facts[0])
        if result["retry"]:
            lines.append("(retry: " + ", ".join(result["flags"]) + "; last look kept)")
            if result["text"] and result["text"] != reply:
                lines.append(result["text"])
        else:
            self.look = result["text"]
            lines.append(result["text"])
        return "\n".join(lines)

    def handle(self, line: str, get_reply) -> str | None:
        raw = (line or "").strip()
        if not raw:
            return ""
        low = raw.lower()
        if raw.startswith("/") or low in {"quit", "help", "status", "q", "map"}:
            out = self.slash(raw)
            if out == "retry":
                return self.play(self.last_player, get_reply)
            return out
        if _NOTE_ONLY.match(raw):
            return "(noted)"
        player = play_text(raw)
        if not player:
            return "(noted)"
        return self.play(player, get_reply)


def mock_speaker(session: Session):
    """Closure: dummy beat from the current map and the pending player line."""

    def get_reply(_prompt: str) -> str:
        return mock_reply(session.rooms, session.last_player)

    return get_reply
