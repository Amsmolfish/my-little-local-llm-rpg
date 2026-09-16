#!/usr/bin/env python3
"""Clerks and doors. No campaign names."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from stage import (
    child_sex,
    described_body,
    echo,
    host_voice,
    is_place,
    looping,
    polish,
    restage,
    split_implements,
    strip_trailing_closer,
    wrong_body,
)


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


class CloserTests(unittest.TestCase):
    def test_strips_trailing_quiz(self):
        room = "The clerk waits at the east door. She keeps the ledger."
        out = strip_trailing_closer(room + "\n\nWhat do you do next?")
        self.assertIn("clerk waits", out.lower())
        self.assertNotIn("what do you do", out.lower())

    def test_quoted_npc_ask_stays(self):
        text = 'The clerk waits.\n\n"What do you want?" she says.'
        self.assertEqual(strip_trailing_closer(text), text)

    def test_polish_drops_policy_then_keeps_room(self):
        room = "The clerk waits at the east door. She keeps the ledger on the desk."
        out = polish("Understood. Playing the scene.\n\n" + room)
        self.assertIn("clerk waits", out.lower())
        self.assertNotIn("understood", out.lower())

    def test_host_voice_meta_only(self):
        self.assertTrue(host_voice("Understood. Playing the scene."))
        self.assertFalse(
            host_voice(
                "Understood.\n\n"
                "The clerk waits at the east door. She keeps the ledger."
            )
        )


class RestageTests(unittest.TestCase):
    def test_reprint_is_restage(self):
        look = (
            "The clerk traces the ledger with one finger. She has not closed it. "
            "The east door is still unbarred."
        )
        reprint = look + " She still has not closed it."
        nxt = "She bars the east door. The ledger stays on the desk."
        self.assertTrue(restage(look, reprint))
        self.assertFalse(restage(look, nxt))


class BodyTests(unittest.TestCase):
    def test_described_drop_is_the_shape(self):
        fetch = (
            "the man who fled hanging by their shirt collar in my left hand. "
            "I drop them."
        )
        self.assertTrue(described_body(fetch))
        self.assertTrue(described_body("I kiss the one who fled."))
        self.assertFalse(described_body("I drop Clerk."))
        self.assertFalse(described_body("I look at her."))

    def test_name_not_in_the_line_must_not_receive_the_act(self):
        fetch = (
            "the man who fled hanging by their shirt collar in my left hand. "
            "I drop them."
        )
        jam = "Clerk hits the ground hard where you dropped her, gasping."
        ok = "He hits the ground hard where you dropped him, gasping."
        self.assertTrue(wrong_body(fetch, jam))
        self.assertFalse(wrong_body(fetch, ok))
        self.assertFalse(wrong_body("I drop Clerk.", jam))
        self.assertFalse(wrong_body("I look at the man who fled.", jam))


class CompoundTests(unittest.TestCase):
    def test_three_i_clauses_are_implements(self):
        bits = split_implements(
            "I take the clerk to the east door and wait for her look. "
            "I stack twelve ledgers on the desk for the night watch. "
            "I bar the keep of stone at the north edge. "
            "We are ready for them to arrive before night."
        )
        self.assertGreaterEqual(len(bits), 3)
        self.assertTrue(bits[1].lower().startswith("i stack"))

    def test_short_clauses_stay_one_beat(self):
        tiny = (
            "I kiss her. I build twelve houses. I raise a keep. We are ready."
        )
        self.assertEqual(split_implements(tiny), [tiny])

    def test_long_description_is_one_beat(self):
        geo = (
            "From this distance, I use my immense power to shatter the tops of each "
            "mountain to the north. I make them all tabletops. Each has a tiled plaza "
            "surrounded by white arches. Each plaza has a stone path that leads down "
            "their slopes and all the way back to me."
        )
        self.assertEqual(split_implements(geo), [geo])


if __name__ == "__main__":
    unittest.main()
