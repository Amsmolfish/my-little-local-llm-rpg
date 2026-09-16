#!/usr/bin/env python3
"""A small map on disk: here, visited, who was last seen.

The model only sees this room. Quoted speech is not who is coming.
Last destination wins on a travel chain. A window title is not a room.
People at the old room stay unless the player named them as coming.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field


HEAD = "Rooms. Map. Not packed as a census. Here = this look."

_SEND_AWAY = re.compile(
    r"\b(?:stay|wait|remain|(?:do not|don't) follow|"
    r"go back|head back|return to|"
    r"leave (?:them|you|her|him|us)|"
    r"behind (?:me|us)|without (?:them|you|her|him|us))\b",
    re.I,
)
_GROUP_STAY = re.compile(
    r"\b(?:everyone|everybody|all of you|you all|both of you|"
    r"(?:wait|stay|remain)\s+here)\b",
    re.I,
)
_TRAVEL = re.compile(
    r"\b(?:i|we)\b.{0,80}\b(?:"
    r"fly|flew|hover|leave|left|walk|go|went|enter|entered|"
    r"return|arrive|climb|ascend|descend|"
    r"run|ran|ride|rode|sail|step|swim|crawl|dash|"
    r"head (?:to|for|toward)|make for"
    r")\b",
    re.I,
)
_DEST = re.compile(
    r"\b(to|toward|towards|into|onto|through|up|down)\s+",
    re.I,
)
_CHAIN_PREP = re.compile(
    r"^(?:into|onto|to|toward|towards|through|from|up|down)\b",
    re.I,
)
_NEXT_HOP = re.compile(
    r"\s+(?:and then|then i|and i|"
    r"to|toward|towards|into|onto|through)\b",
    re.I,
)
_NP_START = re.compile(
    r"^(?:a|an|the|this|that|these|those|my|his|her|their|its|"
    r"our|some|another|more)\b",
    re.I,
)


def _ok_place(place: str) -> bool:
    t = (place or "").strip().strip(".,!?")
    if not (8 <= len(t) <= 80):
        return False
    from stage import is_place

    return is_place(t)


def is_leave(player: str) -> bool:
    """The player is travelling. Quotes are speech, not movement."""
    t = re.sub(r'"[^"]*"', " ", player or "")
    t = re.sub(r"\s+", " ", t).strip()
    return bool(_TRAVEL.search(t))


def travel_destination(player: str) -> str:
    """Place they are going. Last hop wins. A travel clause is not a room."""
    t = re.sub(r'"[^"]*"', " ", player or "")
    t = re.sub(r"\s+", " ", t).strip()
    if not is_leave(t):
        return ""
    found: list[str] = []
    for m in _DEST.finditer(t):
        prep = (m.group(1) or "").lower()
        rest = t[m.end() :]
        stop = _NEXT_HOP.search(rest)
        cand = rest[: stop.start()] if stop else rest
        cand = re.split(r"[.!?]", cand, maxsplit=1)[0].strip(" ,")
        and_m = re.search(r"\s+and\s+(\S+)", cand, re.I)
        if and_m and not _NP_START.match(and_m.group(1)):
            cand = cand[: and_m.start()].strip(" ,")
        cand = re.split(
            r"\s+(?:behind|beyond|near|above|below|under|beside|opposite)\s+"
            r"(?:the |a |an )",
            cand,
            maxsplit=1,
            flags=re.I,
        )[0].strip(" ,")
        cand = cand[:80].strip()
        if len(cand) < 8:
            continue
        if prep in {"up", "down"} and _CHAIN_PREP.match(cand):
            continue
        if not _ok_place(cand):
            continue
        found.append(cand)
    return found[-1] if found else ""


def names_sent_away(player: str, here_names: list[str] | None = None) -> list[str]:
    """People the player sent off-stage this turn."""
    t = player or ""
    quoted = " ".join(re.findall(r'"([^"]*)"', t))
    if not (_SEND_AWAY.search(t) or _SEND_AWAY.search(quoted)):
        return []
    here_n = list(here_names or [])
    hit = [
        n
        for n in here_n
        if n and re.search(r"\b" + re.escape(n) + r"\b", t, re.I)
    ]
    if hit:
        return hit
    if _GROUP_STAY.search(t) or _GROUP_STAY.search(quoted):
        return list(here_n)
    return []


def _coming(player: str, here_names: list[str]) -> list[str]:
    visible = re.sub(r'"[^"]*"', " ", player or "")
    return [
        n
        for n in here_names
        if n and re.search(r"\b" + re.escape(n) + r"\b", visible, re.I)
    ]


@dataclass
class Rooms:
    """here + visited rooms with who was last seen there."""

    here: str = ""
    visited: list[tuple[str, list[str]]] = field(default_factory=list)

    def seen_here(self) -> list[str]:
        return self.seen_at(self.here)

    def seen_at(self, place: str) -> list[str]:
        want = (place or "").strip().lower()
        if not want:
            return []
        for p, people in self.visited:
            if p.lower() == want:
                return list(people or [])
        return []

    def _set_people(self, place: str, people: list[str]) -> None:
        key = place.lower()
        out: list[tuple[str, list[str]]] = []
        hit = False
        for p, old in self.visited:
            if p.lower() == key:
                out.append((p, list(people)))
                hit = True
            else:
                out.append((p, old))
        if not hit:
            out.append((place, list(people)))
        self.visited = out

    def note_here(self, place: str) -> None:
        here = (place or "").strip()
        if not _ok_place(here):
            return
        self.here = here
        keys = {p.lower() for p, _ in self.visited}
        if here.lower() not in keys:
            self.visited.append((here, []))

    def note_seen(self, names: list[str], place: str | None = None) -> None:
        here = (place or self.here or "").strip()
        if not here:
            return
        clean: list[str] = []
        seen: set[str] = set()
        for n in names or []:
            w = (n or "").strip()
            if not w or w.lower() in seen:
                continue
            seen.add(w.lower())
            clean.append(w)
            if len(clean) >= 12:
                break
        if here.lower() not in {p.lower() for p, _ in self.visited}:
            self.visited.append((here, []))
        self.here = here
        self._set_people(here, clean)

    def commit(self, player: str) -> None:
        """The ledger believes the player, not the mouth."""
        here_n = self.seen_here()
        leaving = is_leave(player or "")
        sent = names_sent_away(player, here_n)
        if sent and not leaving:
            drop = {n.lower() for n in sent}
            self._set_people(
                self.here, [n for n in here_n if n.lower() not in drop]
            )
            here_n = self.seen_here()
        coming = [n for n in _coming(player, here_n) if n.lower() not in {s.lower() for s in sent}]
        if leaving:
            new_place = travel_destination(player or "")
            if not new_place:
                return
            old = self.here
            stay = [n for n in here_n if n.lower() not in {c.lower() for c in coming}]
            if old:
                self._set_people(old, stay)
            self.note_here(new_place)
            if coming:
                self.note_seen(coming, new_place)
            return
        add = [n for n in coming if n]
        if add:
            self.note_seen(list(dict.fromkeys(here_n + add)))

    def dumps(self) -> str:
        here = (self.here or "").strip()
        lines = [HEAD, f"here: {here or '(none)'}", "visited:"]
        seen_place: set[str] = set()
        for place, people in self.visited:
            k = place.lower()
            if not place or k in seen_place:
                continue
            seen_place.add(k)
            if people:
                lines.append("- " + place + " | " + ", ".join(people[:12]))
            else:
                lines.append("- " + place)
        if len(lines) == 3:
            lines.append("- (none yet)")
        return "\n".join(lines) + "\n"

    @classmethod
    def loads(cls, body: str) -> "Rooms":
        here = ""
        visited: list[tuple[str, list[str]]] = []
        for ln in (body or "").splitlines():
            s = ln.strip()
            if s.startswith("here:"):
                here = s.split(":", 1)[1].strip()
                if here == "(none)":
                    here = ""
                continue
            if s.startswith("-"):
                rest = s[1:].strip()
                if rest == "(none yet)":
                    continue
                if "|" in rest:
                    place, names = rest.split("|", 1)
                    people = [n.strip() for n in names.split(",") if n.strip()]
                else:
                    place, people = rest, []
                place = place.strip()
                if place:
                    visited.append((place, people))
        return cls(here=here, visited=visited)
