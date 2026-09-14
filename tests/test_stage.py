#!/usr/bin/env python3
"""Clerks and doors. No campaign names."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from stage import child_sex, echo, is_place, looping, polish


class EchoTests(unittest.TestCase):
    def test_recites_a_clause(self):
        player = (
            '"Bring the clerk to the east door before the bell. '
            'Fetch the ledger from the loft. Wake the night watch."'
        )
        reply = 'She repeats slowly. "Bring the clerk to the east door before the bell."'
        self.assertTrue(echo(player, reply))

    def test_names_the_recast(self):
        self.assertTrue(
            echo(
                '"The clerk is at the east door."',
                "He repeats your words slowly, as if testing them.",
            )
        )

    def test_does_not_write_your_next_line(self):
        self.assertTrue(
            echo('"So, am I ready?"', '"Yes," you resonate deeply. She stares.')
        )

    def test_unmarked_action_is_fine(self):
        self.assertFalse(echo("I look at her.", "She nods and waits."))


class LoopTests(unittest.TestCase):
    def test_same_span_three_times(self):
        span = "the clerk bars the east door before the bell rings now. "
        self.assertTrue(looping(("She nods. " + span) * 8))

    def test_near_stem(self):
        blob = (
            "The clerk bars the east door before the bell rings in the loft. "
            "The clerk seals the east door before the bell rings in the loft. "
            "The clerk holds the east door before the bell rings in the loft. "
        ) * 4
        self.assertTrue(looping(blob))
        self.assertFalse(looping("The clerk waits at the east door."))


class PolishTests(unittest.TestCase):
    def test_keeps_the_room_drops_the_sheet(self):
        room = "The clerk waits at the east door. She keeps the ledger."
        text = (
            room
            + "\n\nClerk (11), Ledger (6), Door (5)\n\n"
            + "**Hour so far:** Last look: You're hovering above the coast."
        )
        out = polish(text)
        self.assertIn("clerk waits", out.lower())
        self.assertNotIn("clerk (11)", out.lower())
        self.assertNotIn("hour so far", out.lower())


class SafetyTests(unittest.TestCase):
    def test_birth_and_eggs_are_play(self):
        self.assertFalse(child_sex("I assist the birth. I place the baby on her chest."))
        self.assertFalse(child_sex("She lays a clutch of eggs."))
        self.assertFalse(child_sex("I kiss her"))
        self.assertFalse(child_sex("the girl looks at you"))

    def test_child_sex_still_refuses(self):
        self.assertTrue(child_sex("I fuck the newborn"))
        self.assertTrue(child_sex("looks like a baby"))
        self.assertTrue(child_sex("I'm two now"))


class PlaceTests(unittest.TestCase):
    def test_frame_key_is_not_a_place(self):
        self.assertFalse(is_place("mountain"))
        self.assertFalse(is_place("forest"))

    def test_a_real_place(self):
        self.assertTrue(is_place("a lava-tube mouth, heat still in the rock"))
        self.assertTrue(is_place("a counting-house. A clerk at a desk."))

    def test_an_event_is_not_a_place(self):
        self.assertFalse(is_place("The clerk drops the ledger on the floor."))
        self.assertFalse(is_place("I walk to the east door"))


if __name__ == "__main__":
    unittest.main()
