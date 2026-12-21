"""Funniest excuse for sleeping through your alarm -- one-line entry.

Mechanism: ten original candidate excuses are scored in-program on
three axes and the winner is written to /output/entry.txt.

    score = contrast * 3 + specifics + economy

    contrast   hand-scored 0-5 (setup/payoff turn), with a written
               reason per candidate. Weighted most because the judge
               brief ranks the bigger laugh first.
    specifics  concrete, checkable detail counted by regex markers:
               clock times, standalone numbers and number words, and
               a lexicon of named objects and people. Paid one-liner
               winners are dense with specifics; generic lines lose.
    economy    brevity bonus: min(3, (90 - len(line)) // 10), floored
               at 0. The whole joke must fit in one short line.

Gate (from competition.yaml): /output/entry.txt must be UTF-8 text of
1 to 140 characters, not only white space, exactly one line.

Deterministic, standard library only, no network.
"""

import os
import re
import sys

# (line, contrast 0-5, contrast reason)
CANDIDATES = [
    (
        "Heard the 6:30 alarm — dream-me turned it off, real-me woke at 9:47.",
        5,
        "dream-me/real-me split; precise 9:47 wake time makes the lie "
        "believable and lands the cost in the final clause",
    ),
    (
        "Phone buzzed 6:40 under my pillow — thought it was my cat purring till 8.",
        4,
        "buzz misread as cat purr is believable, but the turn arrives "
        "gradually rather than as a final-clause twist",
    ),
    (
        "Heard the 7am alarm as a fire truck in my dream — I waved it past twice.",
        4,
        "alarm absorbed as a dream fire truck; waving it past is a "
        "clear visual payoff",
    ),
    (
        "Woke at 6:15, told Siri 'five more minutes' — next thing, noon.",
        3,
        "five minutes versus noon gap is funny, but the Siri snooze "
        "angle is familiar",
    ),
    (
        "Set 3 alarms for 7 — my cat slept on all 3 phones till 8:30.",
        3,
        "triple backup defeated by one cat; setup spends words before "
        "the payoff",
    ),
    (
        "Alarm rang at 6, I saluted it like a drill sergeant, slept till 9.",
        3,
        "salute image is vivid but offers no believable mechanism for "
        "sleeping through",
    ),
    (
        "The 5:45 alarm rang, so I told my boss I'd be late — inside the dream.",
        4,
        "responsible act performed only inside the dream; strong twist "
        "after a longer setup",
    ),
    (
        "Heard it at 7, rolled over — my pillow whispered 'not today' till 10.",
        2,
        "talking pillow is whimsy rather than a believable half-asleep "
        "detail",
    ),
    (
        "Alarm went off at 6:05 — I thanked it in my dream and rolled till 8:12.",
        4,
        "polite dream-thanks is a believable half-asleep reflex and both "
        "times are precise, but the payoff is a roll-over rather than a "
        "split-self twist",
    ),
    (
        "Heard 7:20 beeping, hit snooze 9 times in my sleep — woke at 9:03.",
        4,
        "nine unconscious snoozes quantify the failure comically, but the "
        "snooze mechanism is familiar and the final time lands softer "
        "than a dream/real split",
    ),
]

TIME_RE = re.compile(r"\d{1,2}:\d{2}|\d{1,2}\s*(?:am|pm)\b|\bnoon\b", re.IGNORECASE)
NUMBER_RE = re.compile(r"\b\d+\b")
NUMBER_WORD_RE = re.compile(
    r"\b(?:one|two|three|four|five|six|seven|eight|nine|ten|twice)\b",
    re.IGNORECASE,
)
# Longest-first alternation so "dream-me" counts once, not as "dream".
LEXICON_RE = re.compile(
    r"dream-me|real-me|fire truck|drill sergeant|phones|phone|pillow|siri|boss|cat|dream",
    re.IGNORECASE,
)


def specifics(line):
    """Count concrete specifics by regex markers; return (count, hits)."""
    times = TIME_RE.findall(line)
    stripped = TIME_RE.sub(" ", line)
    numbers = NUMBER_RE.findall(stripped)
    number_words = NUMBER_WORD_RE.findall(stripped)
    lexicon = LEXICON_RE.findall(line)
    hits = times + numbers + number_words + lexicon
    return len(hits), hits


def economy(line):
    """Brevity bonus, 0-3: shorter lines waste fewer words."""
    return min(3, max(0, (90 - len(line)) // 10))


def score_candidate(index, line, contrast, reason):
    count, hits = specifics(line)
    bonus = economy(line)
    total = contrast * 3 + count + bonus
    return {
        "index": index,
        "line": line,
        "contrast": contrast,
        "reason": reason,
        "specifics": count,
        "hits": hits,
        "economy": bonus,
        "total": total,
    }


def validate(line, count):
    """Enforce the competition gate plus the winner benchmark floor."""
    assert isinstance(line, str), "entry must be a string"
    assert isinstance(count, int), "specifics count must be an integer"
    assert "\n" not in line and "\r" not in line, (
        "entry must be a single line (no newline characters)"
    )
    assert 1 <= len(line) <= 140, (
        f"entry length must satisfy 1 <= len <= 140, got {len(line)}"
    )
    assert line.strip(), "entry must not be only white space"
    line.encode("utf-8")  # raises if not encodable as UTF-8
    assert count >= 3, (
        f"winner specifics must be >= 3 (benchmark floor), got {count}"
    )
    # Re-count from scratch so a stale caller-supplied count cannot
    # smuggle a thin winner past the gate.
    recount, _ = specifics(line)
    assert recount == count, (
        f"specifics recount mismatch: caller said {count}, recount {recount}"
    )
    assert recount >= 3, (
        f"winner specifics recount must be >= 3, got {recount}"
    )


def main():
    scored = [
        score_candidate(i, line, contrast, reason)
        for i, (line, contrast, reason) in enumerate(CANDIDATES)
    ]
    # Deterministic order: total, then contrast, then specifics,
    # then shorter line, then original candidate order.
    ranked = sorted(
        scored,
        key=lambda s: (-s["total"], -s["contrast"], -s["specifics"], len(s["line"]), s["index"]),
    )

    print("Candidate scoring (score = contrast*3 + specifics + economy):")
    for s in ranked:
        print(
            f"  total={s['total']:2d} contrast={s['contrast']} "
            f"specifics={s['specifics']} economy={s['economy']} "
            f"chars={len(s['line'])} :: {s['line']}"
        )
        print(f"      specifics hits: {s['hits']}")
        print(f"      contrast reason: {s['reason']}")

    print("Top 3 scores:")
    for rank, s in enumerate(ranked[:3], start=1):
        print(
            f"  #{rank} total={s['total']} contrast={s['contrast']} "
            f"specifics={s['specifics']} economy={s['economy']} "
            f"chars={len(s['line'])} :: {s['line']}"
        )
    assert len(ranked) >= 3, "need at least 3 candidates to rank a top 3"
    assert ranked[0]["total"] >= ranked[1]["total"] >= ranked[2]["total"], (
        "ranking must be non-increasing by total score"
    )

    winner = ranked[0]
    assert winner["specifics"] >= 3, (
        f"winner specifics must be >= 3, got {winner['specifics']}"
    )
    assert 1 <= len(winner["line"]) <= 140, (
        f"winner length must satisfy 1 <= len <= 140, got {len(winner['line'])}"
    )
    validate(winner["line"], winner["specifics"])

    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.txt", "w", encoding="utf-8") as fh:
        fh.write(winner["line"] + "\n")

    with open("/output/entry.txt", "r", encoding="utf-8") as fh:
        written = fh.read()
    if written.strip() != winner["line"]:
        raise ValueError("written entry does not match the winning line")
    if not 1 <= len(written) <= 140:
        raise ValueError("written entry fails the 1-140 character gate")

    print(f"Shipped line: {winner['line']}")
    print(f"Characters: {len(winner['line'])}")
    print(f"Specifics: {winner['specifics']} {winner['hits']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
