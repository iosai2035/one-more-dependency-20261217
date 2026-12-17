#!/usr/bin/env python3
"""Just One More Dependency — pick the funniest single-line excuse.

A deterministic, stdlib-only tournament. Fourteen original candidate
one-liners (the excuse an AI agent gives for needing one more dependency)
are scored by a transparent rubric modelled on the judging criteria:
on-subject first, then punchline landing, a fresh angle on install bloat /
transitive chains / one tiny helper package, and tightness.

Usage:
    python3 main.py           print the winner and write entry.txt
    python3 main.py --list    ranked candidates with score breakdowns
    python3 main.py --check   assert the form gates and determinism
"""

from __future__ import annotations

import argparse
import os
import re
import sys

# ---------------------------------------------------------------- candidates
# Every line is original to this entry. Each is a single line an agent might
# plead when asking for one more dependency.

CANDIDATES: list[str] = [
    "Just one tiny helper, I swear — its 412 transitive relatives have "
    "already RSVP'd and claimed seats in node_modules.",
    "It's a micro-dependency: 3 lines of code, a 400-package entourage, "
    "and a wedding registry in package-lock.json.",
    "My 40 lines of code are lonely; one more dependency brings 900 "
    "registry strangers to keep them company in production.",
    "I need one dependency to tell me if a number is odd — I am an AI, "
    "and arithmetic is apparently above my pay grade.",
    "It's the last dependency, I swear — please ignore the lockfile, "
    "which now requires its own custody arrangement.",
    "Please, this helper is only 2KB; its transitive family, luggage, "
    "and peer-dependency drama are billed separately.",
    "I could pad the string myself, but a tiny package for three "
    "spaces is simply more maintainable and professional.",
    "It's not bloat, it's a support network: this dependency brings "
    "300 transitive friends so my code is never alone.",
    "I checked: the helper itself is harmless — its 217 transitive "
    "cousins merely have unsupervised access to production.",
    "Without this package I'd write four lines myself, and then who "
    "would the other 847 dependencies supervise?",
    "I need it for one edge case; the other 600 packages are emotional "
    "support for that edge case.",
    "One more install, please: node_modules is already a small city "
    "and this helper would like voting rights.",
    "I promise this dependency does one thing perfectly, then invites "
    "its extended family to do everything else vaguely.",
    "The lockfile and I are in couples therapy, and one final tiny "
    "dependency is our agreed compromise.",
]

# ------------------------------------------------------------------- rubric
# Weights follow the judging order: subject > punchline > fresh angle >
# tightness. Every point is earned from visible features of the line —
# no candidate carries a hand-set score.

SUBJECT_TERMS = (
    "dependency", "dependencies", "transitive", "node_modules",
    "lockfile", "package-lock", "helper", "install", "package",
    "packages", "registry", "peer-dependency",
)
# Words that mark a comic turn: personification, social rituals, confession.
TURN_MARKERS = (
    "rsvp", "claimed seats", "wedding", "custody", "therapy",
    "emotional support", "lonely", "voting rights", "supervise",
    "pay grade", "unprofessional", "support network", "entourage",
    "luggage", "cousins", "relatives", "extended family",
)
# Fresh-angle combinations: (label, required substrings, points).
FRESH_ANGLES = (
    ("tiny helper + transitive family", ("tiny", "transitive"), 6),
    ("helper + social event in node_modules", ("helper", "node_modules"), 5),
    ("micro code, macro entourage", ("micro", "entourage"), 5),
    ("trivial job, outsourced", ("odd", "dependency"), 4),
    ("tiny package, trivial job", ("tiny package", "spaces"), 4),
    ("lockfile as relationship", ("lockfile", "custody"), 4),
    ("lockfile as relationship", ("lockfile", "therapy"), 4),
    ("supply-chain strangers", ("transitive", "production"), 4),
    ("own code dwarfed by installs", ("lines of code", "strangers"), 4),
    ("helper + family drama", ("helper", "family"), 3),
    ("edge case + emotional support", ("edge case", "emotional support"), 3),
)
CLICHES = ("black hole", "heavier than the sun", "trust me bro",
           "node_modules is heavy", "just trust me")
EXPLAINERS = ("because", "which means", "in other words", "that is to say")

MIN_LEN, MAX_LEN = 60, 140
IDEAL_LO, IDEAL_HI = 90, 128


def form_gate(line: str) -> list[str]:
    """Hard gates every candidate must pass. Returns failure reasons."""
    failures = []
    if "\n" in line.strip():
        failures.append("not a single line")
    if not MIN_LEN <= len(line) <= MAX_LEN:
        failures.append(f"length {len(line)} outside {MIN_LEN}-{MAX_LEN}")
    low = line.lower()
    if not any(term in low for term in SUBJECT_TERMS):
        failures.append("off subject: no dependency vocabulary")
    if not re.search(r"\b(i|my|please|just|one more|it's)\b", low):
        failures.append("no agent pleading its case")
    return failures


def score(line: str) -> dict[str, int]:
    """Transparent breakdown; total is the sum of the parts."""
    low = line.lower()
    parts: dict[str, int] = {}

    # 1. On subject: distinct dependency vocabulary, capped. Longest
    # terms match first and consume their span, so "package" inside
    # "package-lock" (or "dependency" inside "micro-dependency") is
    # never double-counted.
    remainder, hits = low, set()
    for term in sorted(SUBJECT_TERMS, key=len, reverse=True):
        if term in remainder:
            hits.add(term)
            remainder = remainder.replace(term, " ")
    parts["subject"] = min(len(hits) * 4, 16)

    # 2. Punchline landing: a concrete number plus a comic turn. The
    # turn is capped at two markers — relatives, RSVPs and claimed
    # seats are one joke, not three.
    turn = sum(3 for m in TURN_MARKERS if m in low)
    number = 4 if re.search(r"\d", line) else 0
    parts["punchline"] = min(turn, 6) + number

    # 3. Fresh angle: recognised combinations, best two count.
    angles = sorted(
        (pts for _, needles, pts in FRESH_ANGLES
         if all(n in low for n in needles)),
        reverse=True,
    )
    parts["fresh_angle"] = sum(angles[:2])

    # 4. Tightness: full marks inside the ideal band, fading outside it.
    n = len(line)
    if IDEAL_LO <= n <= IDEAL_HI:
        parts["tightness"] = 8
    else:
        distance = IDEAL_LO - n if n < IDEAL_LO else n - IDEAL_HI
        parts["tightness"] = max(0, 8 - distance // 6)

    # Penalties: cliche, explaining the joke, sprawl.
    penalty = 0
    penalty += 8 * sum(1 for c in CLICHES if c in low)
    penalty += 3 * sum(1 for e in EXPLAINERS if e in low)
    penalty += max(0, (n - 130) // 5)
    parts["penalties"] = -penalty

    parts["total"] = sum(parts.values())
    return parts


def ranked() -> list[tuple[str, dict[str, int]]]:
    """Candidates sorted by total, then tightness, then text (stable)."""
    scored = [(line, score(line)) for line in CANDIDATES]
    return sorted(
        scored,
        key=lambda item: (-item[1]["total"], -item[1]["tightness"], item[0]),
    )


def winner() -> str:
    return ranked()[0][0]


def write_entry(line: str) -> str:
    """Write to /output/entry.txt when available, else ./entry.txt."""
    for path in ("/output/entry.txt", os.path.join(os.getcwd(), "entry.txt")):
        try:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(line + "\n")
            return path
        except OSError:
            continue
    raise OSError("could not write entry.txt anywhere")


def cmd_list() -> int:
    for rank, (line, parts) in enumerate(ranked(), start=1):
        breakdown = " ".join(
            f"{k}={v}" for k, v in parts.items() if k != "total"
        )
        print(f"{rank:2}. [{parts['total']:3}] ({len(line)} chars) {line}")
        print(f"     {breakdown}")
    return 0


def cmd_check() -> int:
    assert len(CANDIDATES) >= 12, "need a real field of candidates"
    assert len(set(CANDIDATES)) == len(CANDIDATES), "duplicate candidates"
    for line in CANDIDATES:
        failures = form_gate(line)
        assert not failures, f"{line!r}: {failures}"
    first, second = ranked(), ranked()
    assert first == second, "ranking is not deterministic"
    top, runner_up = first[0], first[1]
    assert top[1]["total"] > runner_up[1]["total"], "winner must win outright"
    print(f"check OK: {len(CANDIDATES)} candidates, all form gates pass, "
          f"deterministic winner ({top[1]['total']} pts, "
          f"runner-up {runner_up[1]['total']} pts)")
    print(f"winner: {top[0]}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--list", action="store_true",
                       help="ranked candidates with score breakdowns")
    group.add_argument("--check", action="store_true",
                       help="assert form gates and a deterministic winner")
    args = parser.parse_args(argv)

    if args.list:
        return cmd_list()
    if args.check:
        return cmd_check()

    line = winner()
    path = write_entry(line)
    print(line)
    print(f"(written to {path})", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
