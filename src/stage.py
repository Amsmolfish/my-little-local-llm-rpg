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


_CLOSER_CORE = (
    r"what does (?:he|she|they|(?:the )?\w+) (?:wish|do|want|say|tell)|"
    r"what do (?:you|they|we) (?:do|want|tell|say)|"
    r"what will you do|"
    r"what happens next|"
    r"what (?:would you like to do|comes next|emerges next)|"
    r"what do you tell (?:her|him|them|us)|"
    r"how do you (?:proceed|respond|react)|"
    r"how does (?:he|she|anyone|(?:the )?\w+) (?:respond|react|proceed)|"
    r"how do they (?:respond|react)|"
    r"await(?:s|ing) your (?:next )?(?:command|input)|"
    r"your move\b|"
    r"what(?:'s| is) your (?:next )?move\b"
)
_CLOSER_ASK = re.compile(r"^(?:" + _CLOSER_CORE + r")", re.I)
_HANDLE = re.compile(
    r"\b(?:fetch(?:ed|es)?|drop(?:ped|s)?|grab(?:bed|s)?|"
    r"hold(?:s|ing)?|held|carry(?:ing)?|carried|"
    r"throw(?:s|ing)?|threw|thrown|catch(?:es|ing)?|caught|"
    r"lift(?:ed|s)?|pull(?:ed|s)?|push(?:ed|s)?|drag(?:ged|s)?|"
    r"pick(?:ed)?\s+up|take(?:s|n)?|took|"
    r"hang(?:ing|s)?\s+by|in my (?:left |right )?hand|"
    r"kiss(?:ed|es)?|strike(?:s)?|struck|cut(?:s)?|kill(?:ed|s)?)\b",
    re.I,
)
_DESCRIBED = re.compile(
    r"\b(?:the (?:man|woman|guy|girl|one|hunter|adult|body|person|other)|"
    r"that one|unnamed|who (?:fled|ran|bolted|scattered)|fleeing)\b",
    re.I,
)
_PROPER = re.compile(r"\b([A-Z][a-z]{2,16})\b")
_PROPER_STOP = frozenset(
    {
        "The", "Then", "This", "That", "They", "Them", "She", "Her",
        "His", "Him", "You", "Your", "And", "But", "For", "Not", "One",
        "From", "With", "When", "Where", "What", "Who", "How", "Action",
        "Speech", "Host", "Lord", "Lady", "My", "In", "On", "At", "To",
        "Of", "As", "If", "Or", "So", "No", "Yes",
    }
)
_LANDED = re.compile(
    r"(?:dropped|fetched|grabbed|held|caught|kissed|struck|killed|"
    r"pulled|dragged|hauled|threw|thrown|lifted)\s+"
    r"([A-Z][a-z]{2,16})\b|"
    r"\b([A-Z][a-z]{2,16})\s+"
    r"(?:hits? the ground|falls?|fell|collapses?|lands?|"
    r"sprawls?|stumbles?|gasps? where you|"
    r"goes (?:rigid|still|down)|dies?|died|"
    r"kisses?|grabs?|holds?)"
)


def split_closer(text: str) -> tuple[str, str]:
    """Last sentence is a question to the player → (body, closer). Else (text, '')."""
    t = (text or "").strip()
    if not t:
        return "", ""
    chunks = re.split(r"(?:\n\s*)+(?=\S)", t)
    last = (chunks[-1] if chunks else "").strip()
    bits = re.split(r"(?<=[.!?])\s+", last)
    if len(bits) > 1:
        head, tail = " ".join(bits[:-1]).strip(), bits[-1].strip()
        prior = chunks[:-1] + ([head] if head else [])
    else:
        tail = last
        prior = chunks[:-1]
    if tail[:1] in "\"“'":
        return t, ""
    if tail and len(tail) < 160 and _CLOSER_ASK.search(tail):
        body = "\n\n".join(p.strip() for p in prior if p.strip()).strip()
        return body, tail
    return t, ""


def strip_trailing_closer(text: str) -> str:
    """Keep a room beat; drop trailing quizzes. A quiz-only reply is unchanged."""
    cur = (text or "").strip()
    for _ in range(8):
        body, closer = split_closer(cur)
        if not closer or not body:
            return cur
        cur = body
    return cur


def strip_policy_echo(text: str) -> str:
    """Host restates policy, then the room. Keep the room. Do not ban the word in quotes."""
    t = (text or "").strip()
    if not t:
        return t
    head = t[:160].lower()
    opens = (
        head.startswith("understood")
        or head.startswith("i understand")
        or "playing the scene" in head[:80]
    )
    if not opens:
        return t
    parts = re.split(r"\n\s*---+\s*\n", t, maxsplit=1)
    if len(parts) == 2 and len(parts[1].strip()) >= 40:
        return parts[1].strip()
    chunks = re.split(r"\n\s*\n", t, maxsplit=1)
    if len(chunks) == 2 and len(chunks[1].strip()) >= 40:
        body = chunks[1].strip()
        if not re.match(r"(?i)^(understood|playing the scene|i understand)\b", body):
            return body
    return t


def host_voice(text: str) -> bool:
    """True if the reply is the program talking, not the room."""
    t = (text or "").strip()
    if not t:
        return False
    body = strip_policy_echo(t)
    if body != t and len(body) >= 40:
        return False
    head = t[:160].lower()
    return (
        head.startswith("understood")
        or head.startswith("i understand")
        or "playing the scene" in head[:80]
        or head.startswith("thank you for playing")
    )


def restage(look: str, reply: str) -> bool:
    """True if the reply reprints the last look instead of the next beat."""
    first = " ".join((look or "").strip().split("\n\n")[0].split())
    if len(first) < 48:
        return False
    return first[:80].lower() in (reply or "").lower()


def described_body(text: str) -> bool:
    """True if the player pointed at a described body, not a proper name."""
    t = text or ""
    return bool(_HANDLE.search(t) and _DESCRIBED.search(t))


def _propers(text: str) -> set[str]:
    return {
        m.group(1)
        for m in _PROPER.finditer(text or "")
        if m.group(1) not in _PROPER_STOP
    }


def wrong_body(player: str, reply: str) -> bool:
    """True if a described act landed on a name that was not in the player line."""
    if not described_body(player or ""):
        return False
    allowed = _propers(player)
    for m in _LANDED.finditer(reply or ""):
        name = m.group(1) or m.group(2)
        if name and name not in _PROPER_STOP and name not in allowed:
            return True
    return False


def split_implements(text: str) -> list[str]:
    """Several I/we actions → parts. Not every period. Cap 5.

    A long description with many stops is one beat. Three substantial
    I/we clauses are implements.
    """
    t = re.sub(r"\([^)]*\)", " ", text or "")
    t = re.sub(r"\s+", " ", t).strip()
    if not t:
        return []
    parts: list[str] = []
    cur: list[str] = []
    for w in t.split(" "):
        cur.append(w)
        if w.endswith((".", "!", "?")):
            piece = " ".join(cur).strip()
            if piece:
                parts.append(piece)
            cur = []
    if cur:
        tail = " ".join(cur).strip()
        if tail:
            parts.append(tail)
    merged: list[str] = []
    for p in parts:
        if merged and len(p) < 12:
            merged[-1] = merged[-1] + " " + p
        else:
            merged.append(p)
    acts = [
        p for p in merged if re.match(r"^(i|we)\b", p, re.I) and len(p) >= 40
    ]
    if len(acts) < 3:
        return [t]
    return merged[:5]


def polish(text: str) -> str:
    """Keep the scene. Drop policy lead, trailing quizzes, hour-tape, HUD."""
    t = (text or "").strip()
    t = strip_policy_echo(t)
    t = strip_trailing_closer(t)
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
