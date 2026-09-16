#!/usr/bin/env python3
"""Clerks and doors. No campaign names."""
from __future__ import annotations

import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from fortune import band_of, note, roll
from host import Session, mock_speaker, play_text
from turn import waits_for_world, window


class FortuneTests(unittest.TestCase):
    def test_bands(self):
        self.assertEqual(band_of(2), "tail-low")
        self.assertEqual(band_of(7), "typical")
        self.assertEqual(band_of(12), "tail-high")

    def test_note_has_no_faces(self):
        r = roll(random.Random(0))
        text = note(r)
        self.assertIn(r["band"], text)
        self.assertNotIn(str(r["dice"][0]) + "+" + str(r["dice"][1]), text)
        self.assertNotIn("d6", text.lower())


class WaitTests(unittest.TestCase):
    def test_wait_is_a_turn(self):
        self.assertTrue(waits_for_world("I wait."))
        self.assertFalse(waits_for_world("I look at the clerk."))
        self.assertFalse(waits_for_world('"I wait here."'))
        self.assertFalse(waits_for_world("I walk into a cellar under the counting-house."))


class SessionTests(unittest.TestCase):
    def test_walk_clerk_stays(self):
        s = Session.start()
        speak = mock_speaker(s)
        out = s.handle(
            "I walk into a cellar under the counting-house.", speak
        )
        self.assertIsNotNone(out)
        self.assertIn("cellar", s.rooms.here.lower())
        self.assertNotIn("Clerk", s.rooms.seen_here())
        self.assertIn("Clerk", s.rooms.seen_at("a counting-house. A clerk at a desk."))
        self.assertIn("Quiet", out)
        self.assertNotIn("What do you do", out)

    def test_quoted_come_does_not_move(self):
        s = Session.start()
        s.handle(
            'I walk into a cellar under the counting-house. "Come with me."',
            mock_speaker(s),
        )
        self.assertNotIn("Clerk", s.rooms.seen_here())
        self.assertIn(
            "Clerk",
            s.rooms.seen_at("a counting-house. A clerk at a desk."),
        )

    def test_note_only_does_not_walk(self):
        s = Session.start()
        here = s.rooms.here
        out = s.handle("(that was the wrong person)", mock_speaker(s))
        self.assertEqual(out, "(noted)")
        self.assertEqual(s.rooms.here, here)

    def test_play_text_strips_notes(self):
        self.assertEqual(
            play_text("(a note) I walk into a cellar under the counting-house."),
            "I walk into a cellar under the counting-house.",
        )

    def test_status_and_quit(self):
        s = Session.start()
        st = s.handle("/status", mock_speaker(s))
        self.assertIn("counting-house", st)
        self.assertIn("Clerk", st)
        self.assertIsNone(s.handle("/quit", mock_speaker(s)))

    def test_fortune_is_host_note(self):
        s = Session.start()
        s.rng = random.Random(1)
        out = s.handle("/fortune", mock_speaker(s))
        self.assertTrue(out.startswith("fortune:"))
        self.assertNotIn("What do you do", out)

    def test_help_is_human(self):
        s = Session.start()
        out = s.handle("/help", mock_speaker(s))
        self.assertIn("I walk to the door", out)
        self.assertIn("quotes", out.lower())
        self.assertNotIn("GGUF", out)

    def test_echo_retries_and_keeps_look(self):
        s = Session.start()
        look = s.look
        n = {"calls": 0}

        def bad(prompt: str) -> str:
            n["calls"] += 1
            return 'She repeats slowly. "Bring the clerk to the east door before the bell."'

        s.last_player = '"Bring the clerk to the east door before the bell."'
        out = s.play(s.last_player, bad)
        self.assertGreaterEqual(n["calls"], 2)
        self.assertEqual(s.look, look)
        self.assertIn("retry", out.lower())

    def test_wait_can_emit_a_silent_fact(self):
        s = Session.start()
        s.clocks = {"away": 5}
        out = s.handle("I wait.", mock_speaker(s))
        self.assertEqual(s.clocks["away"], 0)
        self.assertTrue(
            any(
                x in out
                for x in (
                    "Someone expected did not arrive.",
                    "A door that stood open is shut.",
                    "The stores are thinner than they were.",
                )
            )
        )

    def test_window_lists_implements(self):
        text = window(
            "a counting-house. A clerk at a desk.",
            ["Clerk"],
            "",
            "I take the clerk to the east door and wait for her look. "
            "I stack twelve ledgers on the desk for the night watch. "
            "I bar the keep of stone at the north edge. "
            "We are ready for them to arrive before night.",
        )
        self.assertIn("One scene, in order:", text)
        self.assertIn("1.", text)


if __name__ == "__main__":
    unittest.main()
