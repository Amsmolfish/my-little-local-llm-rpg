#!/usr/bin/env python3
"""Clerks and doors. No campaign names."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from rooms import Rooms
from turn import apply, score, window

COUNTING = "a counting-house. A clerk at a desk."


class WindowTests(unittest.TestCase):
    def test_packs_this_room_not_the_map(self):
        text = window(
            COUNTING,
            ["Clerk"],
            "The clerk traces the ledger.",
            "I walk into a cellar under the counting-house.",
        )
        self.assertIn("counting-house", text)
        self.assertIn("Clerk", text)
        self.assertIn("I walk into a cellar", text)
        self.assertNotIn("lava-tube", text)


class ApplyTests(unittest.TestCase):
    def test_walk_commits_and_clerk_stays(self):
        rooms = Rooms()
        rooms.note_here(COUNTING)
        rooms.note_seen(["Clerk"])
        player = "I walk into a cellar under the counting-house."
        reply = (
            "The cellar is cool. Water ticks on stone. "
            "The clerk is not here. A ledger step ends at the dark."
        )
        result = apply(rooms, player, reply, look="The clerk traces the ledger with one finger. She has not closed it.")
        self.assertFalse(result["retry"])
        self.assertIn("cellar", rooms.here.lower())
        self.assertNotIn("Clerk", rooms.seen_here())
        self.assertIn("Clerk", rooms.seen_at(COUNTING))
        self.assertIn("cellar", result["look"].lower())

    def test_restage_does_not_save_the_look(self):
        look = (
            "The clerk traces the ledger with one finger. She has not closed it. "
            "The east door is still unbarred."
        )
        result = score("I wait.", look + " She still has not closed it.", look=look)
        self.assertTrue(result["retry"])
        self.assertIn("restage", result["flags"])

    def test_echo_retries(self):
        player = '"Bring the clerk to the east door before the bell."'
        reply = 'She repeats slowly. "Bring the clerk to the east door before the bell."'
        result = score(player, reply)
        self.assertTrue(result["retry"])
        self.assertIn("echo", result["flags"])


if __name__ == "__main__":
    unittest.main()
