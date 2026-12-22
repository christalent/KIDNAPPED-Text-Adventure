# KIDNAPPED! — Text Adventure

A Python port of the classic **KIDNAPPED!** text adventure game by Peter Kirsch (1980), published in SoftSide Magazine.

## Original Game
- **Platform:** TRS-80 / S-80 (16K machines)
- **Author:** Peter Kirsch, 1980
- **Rooms:** 65 rooms across 9 floors (source numbering 1-65)
- **Objective:** Escape a 9-story building as a kidnapping victim, floor by floor

## This Port
- **Language:** Python 3
- **Author:** Lemmy (AI assistant)
- **Based on:** Clean PDF source + parsed BASIC data
- **Architecture:** Modular — one Python file per floor in `floors/`, driven by a central `kidnapped.py` engine

## How to Play

```bash
# Start at floor 9 (the default — start of the game)
python3 kidnapped.py

# Enable extra verbs and descriptions
python3 kidnapped.py --fixed

# Start at a specific floor (1-9) for testing
python3 kidnapped.py --floor 5
```

The default room screens follow the 1980 listing. Use `LOOK` to check exits,
visible objects and clues as puzzles change. The `--fixed` option also works
with `--floor N`.

Use short commands like `LOOK`, `GET KEY`, `OPEN DOOR`, `N`, `S`, `E`, `W`, `U`, `D`, `INVENTORY` (or `I`), `HELP`, `QUIT`.

## Floor Status

All 9 floors are playable, and both published walkthroughs escape from floor 9 to the
street. Every floor has been rebuilt from the scanned source listing. A few handler
lines are still not fully transcribed; the notes at the top of each floor module say
which behaviour is an interpretation.

| Floor | Theme | Rooms | Status |
|-------|-------|-------|--------|
| 9 | The Elevator and the Power Cut | 1-11 (+12) | ✅ Pixel-audited 2026-11-03; room 12 is a verb-only special, not a map room |
| 8 | The Aquarium | 13-17 | ✅ Pixel-audited 2026-11-03 |
| 7 | The Tool Crib and the Narrow Stairway | 18-25 | ✅ Rewritten from source audit — the old bank vault was fabricated |
| 6 | The Ledges and the Vault | 26-36 | ✅ Pixel-audited 2026-11-04 |
| 5 | The Fire and the Knitting | 37-44 | ✅ Rewritten from pixel-verified source |
| 4 | The Pool and the Umbrella | 45-51 | ✅ Rewritten from pixel-verified source |
| 3 | The Laboratory (Mr. Hyde) | 52-57 | ✅ Rewritten from pixel-verified source |
| 2 | The Plant and the Flute | 58-62 | ✅ Rewritten from pixel-verified source |
| 1 | Ground Floor — ESCAPE! | 63-65 | ✅ Rewritten from pixel-verified source |

**Source: 65 rooms** (global room numbers 1-65). All nine floors now carry the source's
own room numbering: floor 9 = 1-11, floor 8 = 13-17, floor 7 = 18-25, floor 6 = 26-36,
floor 5 = 37-44, floor 4 = 45-51, floor 3 = 52-57, floor 2 = 58-62, floor 1 = 63-65.
That is 64 map rooms. The 65th, room 12 ("ON A VERY NARROW LEDGE."), is a verb-only
special room that appears on no map and in neither published walkthrough, so it has no
floor entry.

## Which source should I use?

Use [KIDNAPPED_OCR_REVIEWED.txt](KIDNAPPED_OCR_REVIEWED.txt) to look up BASIC
lines and compare the port with the December 1980 listing. It covers all five
pages and joins wrapped statements. Check [the original scan](KIDNAPPED_Original.pdf)
for exact spacing, punctuation and disputed readings. The earlier
[KIDNAPPED_OCR.txt](KIDNAPPED_OCR.txt) includes the magazine prose and has
recognition errors in the code. Keep [the correction notes](KIDNAPPED_SOURCE_CORRECTED.txt)
for the reasoning behind individual readings.

## Project Structure

```
kidnapped-text-adventure/
├── kidnapped.py              # Main launcher (engine + REPL) — supports --floor N
├── KIDNAPPED_SOURCE_CORRECTED.txt  # Source-corrected DATA rows (2026-11-04)
├── OCR_CORRECTIONS_2026-11-04.md  # OCR-vs-pixels correction log
├── floors/                   # One module per floor
│   ├── floor_1.py            # Ground floor
│   ├── floor_2.py            # Plant & flute
│   ├── floor_3.py            # Laboratory (Mr. Hyde)
│   ├── floor_4.py            # Pool & umbrella
│   ├── floor_5.py            # Fire & knitting
│   ├── floor_6.py            # Ledges & vault
│   ├── floor_7.py            # Tool Crib / Storage / Narrow Stairway
│   ├── floor_8.py            # Aquarium
│   ├── floor_9.py            # Elevator & power cut
│   ├── carry.py              # Shared: the seven carry slots
│   └── traps.py              # Shared: fatal nouns and death messages
├── tests/                    # Test suite — run_all.py runs every file
├── audit/                    # Notes on reading the scanned listing
├── SPEC.md                   # Architecture & design notes
├── PARSED_BASIC_SOURCE.txt   # Clean parsed room/item data (from PDF)
├── KIDNAPPED.BAS             # Reconstructed BASIC source
├── KIDNAPPED_OCR.txt         # OCR text from original PDF
├── KIDNAPPED_Original.pdf    # Original game PDF (SoftSide Dec 1980)
├── GAME_ANALYSIS.txt         # Review + player notes
├── README.md                 # This file
└── archive/
    ├── attempt-2026-06-04/   # Old/broken attempts — see archive README
    └── solutions/            # Published walkthroughs and a map
```

## Tests

```bash
# Run everything
python3 tests/run_all.py

# Or one file
python3 tests/test_full_game_escape.py   # both published walkthroughs, floor 9 to the street
```

Use `run_all.py` rather than plain `pytest`: the test files are scripts, and `pytest`
also picks up the archived, superseded tests.

## Build Notes

- **No external dependencies** — pure Python 3 stdlib
- Python 3.8+ recommended (uses `argparse`, `importlib`)
- Each floor module is importable on its own (the test suite relies on this)

## Archive

Older work and superseded files are in [`archive/attempt-2026-06-04/`](archive/attempt-2026-06-04/). See its README for details on what was archived and why.

## License
Original game © Peter Kirsch, 1980. This port is for personal/historical preservation purposes.
