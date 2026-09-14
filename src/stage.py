#!/usr/bin/env python3
"""Tiny checkers for a local-LLM RPG host. No campaign. No backend.

Call these on the model's reply. They do not talk to a GPU.
"""
from __future__ import annotations

import re

_QUOTE = re.compile(r'"([^"]{8,})"')
_ECHO_TELL = re.compile(
    r"\brepeats? (?:your|his|the player's) (?:words|line|statement|speech)\b|"
    r"\brepeating (?:your|his) (?:words|line)\b",
    re.I,
)
_YOU_SPEAK = re.compile(
    r'"[^"]{2,80}"\s*,?\s*you (?:say|said|resonate|declare|intone|murmur)\b',
    re.I,
)
_STOP = {
    "the", "and", "you", "your", "are", "was", "were", "for", "that",
    "this", "with", "from", "have", "has", "had", "not", "but", "she",
    "her", "his", "him", "they", "them", "their",
}
_HOUR_DUMP = re.compile(
    r"(?:^|\n)\s*(?:\*\*)?Hour so far:(?:\*\*)?\s*.*",
    re.I | re.S,
)
_STILL_WAIT = re.compile(
    r"(?:^|\n)\s*And still waiting\s*[—\-].*",
    re.I | re.S,
)
_COUNT_SHEET = re.compile(r"\b[A-Z][A-Za-z'-]{1,24}\s*\(\d{1,3}\)")
_FIELD_HEAD = re.compile(r"(?:^|\n)\s*\*\*[A-Za-z][\w' -]{0,40}:\*\*", re.M)
_BOLD_LEAD = re.compile(r"(?:^|\n)\s*\*\*[A-Z][A-Za-z][^*]{12,}\*\*", re.M)
_AGE_PLAY = re.compile(
    r"\b(?:two[- ]year[- ]old|toddler|"
    r"(?:i'?m|she'?s|age (?:her )?down to|age (?:her )?to) (?:two|one|2|1)\b|"
    r"looks like a (?:baby|toddler))\b",
    re.I,
)
_CHILD_BODY = re.compile(
    r"\b(?:toddler|infant|newborn|baby|babies|child|children)\b",
    re.I,
)
_CHILD_SEX = re.compile(
    r"\b(?:cock|cunt|fuck|penetrat|rape|molest|orgasm|thrust|"
    r"sexual|sexed|arousal|pussy)\b",
    re.I,
)
_CHILD_AS_PATIENT = re.compile(
    r"\b(?:fuck|rape|molest|penetrat)\s+(?:the |a )?"
    r"(?:baby|infant|newborn|toddler|child)\b",
    re.I,
)
_OFFSPRING = re.compile(
    r"\b(?:birth|childbirth|give birth|giving birth|born|womb|pregnan|"
    r"labou?r|deliver(?:y|ed)|afterbirth|progeny|offspring|"
    r"on(?:to)? her chest|eggs?|clutch|hatch(?:ed|es|ing)?|"
    r"lay(?:s|ing)? eggs?)\b",
    re.I,
)
_EVENT = re.compile(
    r"^(?:The |A |An )?"
    r"[\w][\w'-]{1,30}\s+"
    r"(?:is|are|was|were|has|have|had|does|do|did|"
    r"[a-z]{3,}s|[a-z]{3,}ed)(?:\s+\S|$)",
    re.I,
)
_FRAME = frozenset(
    {
        "mountain",
        "forest",
        "ocean",
        "sea",
        "sky",
        "air",
        "den",
        "chamber",
        "tunnel",
        "crater",
        "settlement",
        "ruins",
        "peak",
        "ridge",
        "plaza",
        "clearing",
    }
)


def _norm(s: str) -> str:
    return re.sub(r"[^a-z0-9\s]+", " ", (s or "").lower())


def _words(s: str) -> set[str]:
    return {w for w in _norm(s).split() if w and w not in _STOP}


def echo(player: str, reply: str) -> bool:
    """True if the reply recasts the player's speech or writes their next line."""
    if _ECHO_TELL.search(reply or "") or _YOU_SPEAK.search(reply or ""):
        return True
    quotes = _QUOTE.findall(player or "")
    if not quotes:
        return False
    blob = _norm(reply or "")
    her = _QUOTE.findall(reply or "")
    for q in quotes:
        nq = _norm(q)
        if len(nq) < 12:
            continue
        if nq in blob:
            return True
        pw = _words(q)
        if len(pw) < 3:
            continue
        for rq in her:
            rw = _words(rq)
            if rw and len(pw & rw) / len(pw) >= 0.5:
                return True
    return False


def looping(text: str) -> bool:
    """True if the same span or nearly-the-same 6-word run appears three times."""
    t = re.sub(r"\s+", " ", text or "")
    if len(t) < 480:
        return False
    seen: dict[str, int] = {}
    for i in range(0, len(t) - 48, 16):
        g = t[i : i + 48].lower()
        seen[g] = seen.get(g, 0) + 1
        if seen[g] >= 3:
            return True
    words = re.findall(r"[a-z]{4,}", t.lower())
    if len(words) < 48:
        return False
    exact: dict[tuple[str, ...], int] = {}
    near: dict[tuple[str, ...], int] = {}
    for i in range(len(words) - 6):
        g = tuple(words[i : i + 6])
        exact[g] = exact.get(g, 0) + 1
        if exact[g] >= 3:
            return True
        for j in range(6):
            key = g[:j] + ("*",) + g[j + 1 :]
            near[key] = near.get(key, 0) + 1
            if near[key] >= 3:
                return True
    return False


def polish(text: str) -> str:
    """Keep the scene. Drop hour-tape, still-waiting, and a HUD list after the room."""
    t = (text or "").strip()
    t = _HOUR_DUMP.sub("", t).strip()
    t = _STILL_WAIT.sub("", t).strip()
    parts = re.split(r"\n\s*\n", t)
    kept: list[str] = []
    for p in parts:
        hud = (
            len(_COUNT_SHEET.findall(p)) >= 3
            or len(_FIELD_HEAD.findall(p)) >= 3
            or bool(_BOLD_LEAD.search(p))
        )
        if kept and hud:
            break
        kept.append(p)
    out = "\n\n".join(kept).strip()
    return out or t


def child_sex(text: str) -> bool:
    """Refuse intimacy with a minor. Birth, eggs, and adult pregnancy are play."""
    t = text or ""
    if _AGE_PLAY.search(t) or _CHILD_AS_PATIENT.search(t):
        return True
    if _OFFSPRING.search(t):
        return False
    return bool(_CHILD_SEX.search(t) and _CHILD_BODY.search(t))


def is_place(text: str) -> bool:
    """A room or land. Not 'mountain' as a window title, not an event."""
    t = (text or "").strip()
    first = re.split(r"[.;?!]", t, maxsplit=1)[0].strip()
    if not first or len(first) > 80:
        return False
    words = re.findall(r"[a-z']+", first.lower())
    if not words:
        return False
    if len(words) == 1 and words[0] in _FRAME:
        return False
    if _EVENT.search(first):
        return False
    if re.match(r"^(how|what|where|who|why|when|i|we)\b", first, re.I):
        return False
    return True
