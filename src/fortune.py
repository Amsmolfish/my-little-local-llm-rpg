#!/usr/bin/env python3
"""Host rolls. The model does not write the die.

2d6, typical in the middle. Faces stay out of living mouths
unless a gambling scene paid that they saw them.
"""
from __future__ import annotations

import random

BANDS = (
    (2, 3, "tail-low"),
    (4, 5, "hitch"),
    (6, 8, "typical"),
    (9, 10, "fair"),
    (11, 12, "tail-high"),
)


def band_of(total: int) -> str:
    n = int(total)
    for lo, hi, name in BANDS:
        if lo <= n <= hi:
            return name
    return "typical"


def roll(rng: random.Random | None = None) -> dict:
    r = rng or random.Random()
    a, b = r.randint(1, 6), r.randint(1, 6)
    total = a + b
    return {"dice": (a, b), "total": total, "band": band_of(total)}


def note(result: dict) -> str:
    """Host note. Do not pack the faces into the room."""
    return f"fortune: {result['band']}"
