#!/usr/bin/env python3
"""Off-stage clocks. Cheap integers. No model call.

A filled clock is one silent room fact. Never print the number.
The world still moves when nobody is looking.
"""
from __future__ import annotations

FACTS = (
    "Someone expected did not arrive.",
    "A door that stood open is shut.",
    "The stores are thinner than they were.",
)

FILL_AT = 6


def tick(
    clocks: dict[str, int],
    n: int = 1,
    fill_at: int = FILL_AT,
) -> tuple[dict[str, int], list[str]]:
    """Advance every clock. When one fills, emit one fact and reset it."""
    out = {k: int(v) for k, v in (clocks or {}).items()}
    facts: list[str] = []
    step = max(1, int(n))
    cap = max(2, int(fill_at))
    names = list(out)
    for i, name in enumerate(names):
        out[name] = out[name] + step
        if out[name] >= cap:
            out[name] = 0
            facts.append(FACTS[i % len(FACTS)])
    return out, facts
