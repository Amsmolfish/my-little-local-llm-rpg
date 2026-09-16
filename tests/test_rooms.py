#!/usr/bin/env python3
"""Clerks and doors. No campaign names."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from rooms import Rooms, is_leave, travel_destination
from tick import tick


COUNTING = "a counting-house. A clerk at a desk."
CELLAR = "a cellar under the counting-house"
LAVA = "a lava-tube mouth, heat still in the rock"


class LeaveTests(unittest.TestCase):
    def test_walk_away_clerk_stays(self):
        m = Rooms()
        m.note_here(COUNTING)
        m.note_seen(["Clerk"])
        m.commit("I fly towards a lava-tube mouth, heat still in the rock.")
        self.assertIn("lava-tube", m.here.lower())
        self.assertNotIn("Clerk", m.seen_here())
        self.assertIn("Clerk", m.seen_at(COUNTING))

    def test_last_dest_wins(self):
        m = Rooms()
        m.note_here(COUNTING)
        m.note_seen(["Clerk"])
        m.commit("I walk up the stair and go into a cellar behind the counting-house.")
        self.assertIn("cellar", m.here.lower())
        self.assertNotIn("stair", m.here.lower())
        self.assertNotIn("Clerk", m.seen_here())

    def test_quoted_stay_leaves_people(self):
        m = Rooms()
        m.note_here(COUNTING)
        m.note_seen(["Clerk"])
        m.commit('"Wait here." I walk into a cellar behind the counting-house.')
        self.assertIn("cellar", m.here.lower())
        self.assertNotIn("Clerk", m.seen_here())
        self.assertIn("Clerk", m.seen_at(COUNTING))

    def test_quoted_come_does_not_move_them(self):
        m = Rooms()
        m.note_here(COUNTING)
        m.note_seen(["Clerk"])
        m.commit('I walk into a cellar under the counting-house. "Come with me."')
        self.assertNotIn("Clerk", m.seen_here())
        self.assertIn("Clerk", m.seen_at(COUNTING))

    def test_named_coming_moves(self):
        m = Rooms()
        m.note_here(COUNTING)
        m.note_seen(["Clerk"])
        m.commit("I walk with Clerk into a cellar under the counting-house.")
        self.assertIn("Clerk", m.seen_here())
        self.assertNotIn("Clerk", m.seen_at(COUNTING))

    def test_mountain_is_not_here(self):
        m = Rooms()
        m.note_here("mountain")
        self.assertEqual(m.here, "")
        dest = travel_destination("I go to mountain")
        self.assertEqual(dest, "")

    def test_quoted_walk_is_not_leave(self):
        self.assertFalse(is_leave('"I walk to the east door."'))
        self.assertTrue(is_leave("I walk to the east door."))

    def test_send_away_while_staying(self):
        m = Rooms()
        m.note_here(COUNTING)
        m.note_seen(["Clerk"])
        m.commit("Clerk, go back to the den. I look east.")
        self.assertNotIn("Clerk", m.seen_here())
        self.assertIn("counting-house", m.here.lower())

    def test_round_trip_file_shape(self):
        m = Rooms()
        m.note_here(COUNTING)
        m.note_seen(["Clerk"])
        again = Rooms.loads(m.dumps())
        self.assertEqual(again.here, m.here)
        self.assertEqual(again.seen_here(), ["Clerk"])


class TickTests(unittest.TestCase):
    def test_fill_emits_one_silent_fact(self):
        clocks = {"away": 5}
        clocks, facts = tick(clocks, n=1, fill_at=6)
        self.assertEqual(clocks["away"], 0)
        self.assertEqual(len(facts), 1)
        self.assertNotIn("6", facts[0])
        self.assertNotIn("clock", facts[0].lower())

    def test_under_fill_is_silent(self):
        clocks, facts = tick({"away": 1}, n=1, fill_at=6)
        self.assertEqual(clocks["away"], 2)
        self.assertEqual(facts, [])


if __name__ == "__main__":
    unittest.main()
