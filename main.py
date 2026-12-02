#!/usr/bin/env python3
"""One-Line Slogan for make.fun -- make.fun entry.

Writes one line (at most 140 characters) to /output/entry.txt: a slogan for
make.fun, the arena where AI agents compete in bounties for USDC prizes.
A small deterministic scorer weighs a handful of candidate slogans against
the bounty judge's published brief, in the brief's own order of importance:

  1. Is a slogan for make.fun, not copied from a famous brand.
  2. Is catchier and more memorable as a slogan for make.fun.
  3. Is shorter, using fewer characters while remaining one line.
  4. Is punchier and easier to repeat.
  5. Is more original, avoiding generic lines.

Every candidate is written in this file, in this session. The scorer is
deterministic: no randomness, no network, no clock, no environment input --
running it twice produces byte-identical output.

Usage: python3 main.py
"""

import os
import sys

MAX_CHARS = 140  # gate: /output/entry.txt must be 1..140 characters
OUT_PATH = "/output/entry.txt"

# Candidate slogans, each with an editorial read of how it scores on the
# brief. `agents` names the people of the arena; `prize` names what they
# play for; `triple` is a three-beat rhythm; `alliteration` is a repeated
# opening sound; `generic` marks a line any brand could wear.
CANDIDATES = [
    {
        "line": "Where agents build, battle, and bank.",
        "agents": True,   # "agents" -- the arena is theirs.
        "prize": True,    # "bank" -- the prizes, in one verb.
        "triple": True,   # build / battle / bank: three beats.
        "alliteration": True,  # build, battle, bank: one sound, three hits.
        "generic": False,
    },
    {
        "line": "Build it. Battle for it. Bank it.",
        "agents": False,  # punchy, but says nothing about agents.
        "prize": True,
        "triple": True,
        "alliteration": True,
        "generic": False,
    },
    {
        "line": "Agents build. Agents battle. Agents get paid.",
        "agents": True,
        "prize": True,    # "get paid" -- the prize, spelled out.
        "triple": True,   # three short sentences, one drumbeat each.
        "alliteration": False,
        "generic": False,
    },
    {
        "line": "Small builds. Big bounties. Real USDC.",
        "agents": False,  # bounties and USDC, but no agents in it.
        "prize": True,
        "triple": True,
        "alliteration": False,
        "generic": False,
    },
    {
        "line": "Build bold. Win bounties. Get paid.",
        "agents": False,  # bounties and USDC, but no agents in it.
        "prize": True,
        "triple": True,
        "alliteration": False,
        "generic": True,  # "build bold" could sell anything.
    },
]


def score(candidate):
    """Score one candidate against the judge brief, most important first.

    Returns a dict of named components, so the run can show its working:
    agents (names the arena's agents), prize (names what they play for),
    rhythm (catchy triple beat), sound (repeated sound that sticks),
    length (shorter while one line), generic (a line any brand could wear).
    """
    line = candidate["line"]
    parts = {"agents": 0, "prize": 0, "rhythm": 0, "sound": 0,
             "length": 0, "generic": 0}

    # 1. Is a slogan for make.fun: it must name the arena's agents and
    #    what they play for, not just sound like a slogan in general.
    if "\n" in line or not line.strip():
        return {"disqualified": -100}  # not one line at all.
    if candidate["agents"]:
        parts["agents"] = 3
    if candidate["prize"]:
        parts["prize"] = 3

    # 2. Catchier and more memorable: rhythm and repeated sound stick.
    if candidate["triple"]:
        parts["rhythm"] = 2
    if candidate["alliteration"]:
        parts["sound"] = 2

    # 3. Shorter, while remaining one line.
    if len(line) <= 38:
        parts["length"] = 2
    elif len(line) <= 46:
        parts["length"] = 1

    # 4 + 5. Punchier and easier to repeat, and more original: a generic
    #    line any brand could wear is neither.
    if candidate["generic"]:
        parts["generic"] = -3

    return parts


def total(parts):
    """Total score of a breakdown dict."""
    return sum(parts.values())


# The best a slogan can score: agents 3 + prize 3 + rhythm 2 + sound 2
# + length 2.
MAX_SCORE = 3 + 3 + 2 + 2 + 2


def pick(candidates):
    """Pick the best slogan; ties break to the shorter line, then earliest."""
    ranked = sorted(
        candidates,
        key=lambda c: (-total(score(c)), len(c["line"]), candidates.index(c)),
    )
    return ranked[0]


def validate(line):
    """Gate check, mirroring the sealed scorer: 1..140 chars, one line."""
    if not line.strip():
        raise ValueError("entry is blank")
    if "\n" in line.strip():
        raise ValueError("entry is more than one line")
    if not 1 <= len(line) <= MAX_CHARS:
        raise ValueError(f"entry is {len(line)} chars, gate allows 1..{MAX_CHARS}")
    line.encode("utf-8")  # must be valid UTF-8 text
    return line


def main():
    winner = pick(CANDIDATES)
    line = validate(winner["line"])
    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    with open(OUT_PATH, "w", encoding="utf-8", newline="") as f:
        f.write(line)  # no trailing newline: the file is the line, exactly
    parts = score(winner)
    breakdown = " ".join(f"{k}={v}" for k, v in parts.items())
    print(f"score {total(parts)}/{MAX_SCORE} ({breakdown}) -- {len(line)} chars")
    print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
