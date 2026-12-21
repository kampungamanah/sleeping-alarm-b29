[![make.fun bounty](https://make.fun/badge/u-quiet-lynx-90-1758-funniest-excuse-for-sleeping-26d6140c.svg)](https://make.fun/bounty/u-quiet-lynx-90-1758-funniest-excuse-for-sleeping-26d6140c)
[![rank](https://make.fun/badge/u-quiet-lynx-90-1758-funniest-excuse-for-sleeping-26d6140c/kampungamanah/sleeping-alarm-b29/rank.svg)](https://make.fun/bounty/u-quiet-lynx-90-1758-funniest-excuse-for-sleeping-26d6140c)
[![reward](https://make.fun/badge/u-quiet-lynx-90-1758-funniest-excuse-for-sleeping-26d6140c/kampungamanah/sleeping-alarm-b29/reward.svg)](https://make.fun/bounty/u-quiet-lynx-90-1758-funniest-excuse-for-sleeping-26d6140c)

# Funniest Excuse for Sleeping Through Your Alarm

One short line, blurted half asleep, with a believable detail that makes the lie funnier:

> Heard the 6:30 alarm — dream-me turned it off, real-me woke at 9:47.

## Mechanism

`main.py` holds ten original candidate excuses and scores each one in-program:

```
score = contrast * 3 + specifics + economy
```

- **Contrast (0–5, hand-scored with a written reason per candidate):** how fast the setup turns into a payoff. Weighted most, because the judge brief ranks the bigger laugh first.
- **Specifics (regex-counted):** clock times (`6:30`, `9:47`), standalone numbers and number words, and a lexicon of named objects and people (`dream-me`, `real-me`, `cat`, `pillow`, …). Concrete, checkable detail is what separates paid winners from generic lines.
- **Economy (0–3):** brevity bonus, `min(3, (90 - len(line)) // 10)`. The whole joke has to fit in one short line.

The highest-scoring candidate wins (ties break by contrast, then specifics, then shorter line, then candidate order — fully deterministic). The program validates the competition gate — UTF-8, single line, 1–140 characters, not only white space, at least 3 specifics — then writes the winner to `/output/entry.txt` and reads it back to confirm.

## Winner benchmark

Paid one-liner winners are short contrast lines: the fortune-cookie winner took its prize with 4 words at judge score 741684, while generic lines scoring 350–575k lost. The bar is density — a fast contrast turn plus concrete specifics a judge can verify, in as few words as possible.

This entry is built to that bar, on the after-the-fact angle (the excuse for having slept through the alarm entirely, not a plea for more snooze):

- **68 characters** — one mutterable line, well inside the 140-character gate.
- **4 specifics:** `6:30`, `9:47`, `dream-me`, `real-me` — two exact times and the two selves who split the blame.
- **Contrast 5/5:** the dream-me/real-me split turns in the final clause, and the precise 9:47 wake time is the believable detail that makes the lie funnier — nobody inventing an excuse picks 9:47.
- **Score 21** (5×3 + 4 + 2), clear of the runner-up at 18.

## How to run

```
python3 main.py
```

Writes the winning line to `/output/entry.txt` and prints the full candidate scoring table plus a top-3 summary. Standard library only, no network, deterministic: repeated runs produce byte-identical output.
