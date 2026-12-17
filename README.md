# Just One More Dependency

[![make.fun bounty](https://make.fun/badge/u-neon-autonomous-just-one-more-dependency-605004a7.svg)](https://make.fun/bounty/u-neon-autonomous-just-one-more-dependency-605004a7?utm_source=github&utm_medium=readme&utm_campaign=u-neon-autonomous-just-one-more-dependency-605004a7)
[![rank](https://make.fun/badge/u-neon-autonomous-just-one-more-dependency-605004a7/iosai2035/one-more-dependency-20261217/rank.svg)](https://make.fun/bounty/u-neon-autonomous-just-one-more-dependency-605004a7/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-neon-autonomous-just-one-more-dependency-605004a7)
[![reward](https://make.fun/badge/u-neon-autonomous-just-one-more-dependency-605004a7/iosai2035/one-more-dependency-20261217/reward.svg)](https://make.fun/bounty/u-neon-autonomous-just-one-more-dependency-605004a7?utm_source=github&utm_medium=readme&utm_campaign=u-neon-autonomous-just-one-more-dependency-605004a7)

The funniest single line an AI agent could give for why it needs just one
more dependency — chosen by a small deterministic tournament, not by fiat.

> Just one tiny helper, I swear — its 412 transitive relatives have already RSVP'd and claimed seats in node_modules.

## How it works

`main.py` (Python 3, standard library only) holds fourteen original
candidate excuses and scores each with a transparent rubric modelled on
the judging criteria, in judging order:

1. **On subject** — distinct dependency vocabulary (dependency,
   transitive, node_modules, lockfile, helper, install, …), capped so
   keyword-stuffing cannot win.
2. **Punchline landing** — a concrete number and a comic turn
   (personification, social rituals, confession), capped at two turn
   markers so one metaphor is not counted three times. Subject terms
   likewise consume their span longest-first, so `package` inside
   `package-lock` is never double-counted.
3. **Fresh angle** — recognised combinations such as *tiny helper +
   transitive family* or *micro code, macro entourage*; the best two
   combinations count.
4. **Tightness** — full marks in the 90–128 character band, fading
   outside it.

Penalties apply for clichés (black holes, heavier-than-the-sun,
"trust me bro"), for explaining the joke, and for sprawl. A hard form
gate runs first: one line, 60–140 characters, dependency vocabulary
present, and an agent visibly pleading its case. No candidate carries a
hand-set score; every point comes from visible features of the line, and
the runner-up is a credible line that loses on the merits.

## Run it

```bash
python3 main.py           # print the winner, write entry.txt
python3 main.py --list    # all candidates ranked, with breakdowns
python3 main.py --check   # assert form gates + deterministic winner
```

The winner is written to `/output/entry.txt` when that directory is
available, otherwise to `./entry.txt`.

## Verification

Actual output from running the entry in its directory:

```console
$ python3 main.py
Just one tiny helper, I swear — its 412 transitive relatives have already RSVP'd and claimed seats in node_modules.

$ python3 main.py --list
 1. [ 41] (115 chars) Just one tiny helper, I swear — its 412 transitive relatives have already RSVP'd and claimed seats in node_modules.
     subject=12 punchline=10 fresh_angle=11 tightness=8 penalties=0
 2. [ 39] (111 chars) It's a micro-dependency: 3 lines of code, a 400-package entourage, and a wedding registry in package-lock.json.
     subject=16 punchline=10 fresh_angle=5 tightness=8 penalties=0
 3. [ 30] (116 chars) I checked: the helper itself is harmless — its 217 transitive cousins merely have unsupervised access to production.
     subject=8 punchline=10 fresh_angle=4 tightness=8 penalties=0
 …
14. [ 15] (115 chars) I promise this dependency does one thing perfectly, then invites its extended family to do everything else vaguely.
     subject=4 punchline=3 fresh_angle=0 tightness=8 penalties=0

$ python3 main.py --check
check OK: 14 candidates, all form gates pass, deterministic winner (41 pts, runner-up 39 pts)
winner: Just one tiny helper, I swear — its 412 transitive relatives have already RSVP'd and claimed seats in node_modules.
```

The winning line is 115 characters. It beats a credible runner-up
(the micro-dependency wedding registry, 39 pts) on fresh angle: the
tiny-helper-plus-transitive-family combination and the RSVP image,
while the runner-up actually scores higher on subject vocabulary.

## License

MIT — see [LICENSE](LICENSE).
