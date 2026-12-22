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

# Start at a specific floor (1-9) for testing
python3 kidnapped.py --floor 5
```

Use 1-2 word commands like `LOOK`, `GET KEY`, `OPEN DOOR`, `N`, `S`, `E`, `W`, `U`, `D`, `INVENTORY` (or `I`), `HELP`, `QUIT`.

## Floor Status (2026-11-17)

All 9 floors are playable and pass bidirectional navigation tests, but only floors 9,
8 and 6 have been audited against the scanned source. Floors 7 and 1-5 still carry
stale room numbering and are being rewritten floor-by-floor (floor 7 is next).

| Floor | Theme | Rooms | Status |
|-------|-------|-------|--------|
| 9 | Roof — elevator & midnight blackout | 1-11 (+12) | ✅ Pixel-audited 2026-11-03; room 12 is a verb-only special, not a map room |
| 8 | Visitors' Lounge & Aquarium | 13-17 | ✅ Pixel-audited 2026-11-03 |
| 7 | Tool Crib, Storage Room & Narrow Stairway | 18-25 | ✅ Rewritten from source audit — the old bank vault was fabricated |
| 6 | Office complex — ledges & the vault | 26-36 | ✅ Pixel-audited 2026-11-04 |
| 5 | Weird (Mary Poppins) — knitting, umbrellas | 37-44 | ✅ Rewritten from pixel-verified source |
| 4 | Jekyll/Hyde Lab — transformation | 45-51 | ✅ Rewritten from pixel-verified source |
| 3 | Greenhouse — plants and traps | 52-57 | ✅ Rewritten from pixel-verified source |
| 2 | Quicksand — piano puzzle | 58-62 | ✅ Rewritten from pixel-verified source |
| 1 | Ground — escape! | 63-65 | ✅ Rewritten from pixel-verified source |

**Source: 65 rooms** (global room numbers 1-65). All nine floors now carry the source's
own room numbering: floor 9 = 1-11, floor 8 = 13-17, floor 7 = 18-25, floor 6 = 26-36,
floor 5 = 37-44, floor 4 = 45-51, floor 3 = 52-57, floor 2 = 58-62, floor 1 = 63-65.
That is 64 map rooms. The 65th, room 12 ("ON A VERY NARROW LEDGE."), is a verb-only
special room that appears on no map and in neither published walkthrough, so it has no
floor entry.

## Project Structure

```
kidnapped-text-adventure/
├── kidnapped.py              # Main launcher (engine + REPL) — supports --floor N
├── KIDNAPPED_SOURCE_CORRECTED.txt  # Source-corrected DATA rows (2026-11-04)
├── OCR_CORRECTIONS_2026-11-04.md  # OCR-vs-pixels correction log
├── floors/                   # One module per floor
│   ├── floor_1.py            # Ground floor
│   ├── floor_2.py            # Quicksand
│   ├── floor_3.py            # Greenhouse
│   ├── floor_4.py            # Jekyll/Hyde
│   ├── floor_5.py            # Mary Poppins
│   ├── floor_6.py            # Office
│   ├── floor_7.py            # Tool Crib / Storage / Narrow Stairway
│   ├── floor_8.py            # Aquarium
│   └── floor_9.py            # Roof
├── tests/                    # Test suite
│   ├── test_navigation.py    # Bidirectional exit verification (all floors)
│   ├── test_floor5.py        # Per-floor regression tests
│   ├── test_floor7_floor6.py
│   └── test_floor9_fixes.py
├── SPEC.md                   # Architecture & design notes
├── PARSED_BASIC_SOURCE.txt   # Clean parsed room/item data (from PDF)
├── KIDNAPPED.BAS             # Reconstructed BASIC source
├── KIDNAPPED_OCR.txt         # OCR text from original PDF
├── KIDNAPPED_Original.pdf    # Original game PDF (SoftSide Dec 1980)
├── GAME_ANALYSIS.txt         # Review + player notes
├── README.md                 # This file
└── archive/
    └── attempt-2026-06-04/   # Old/broken attempts — see archive README
```

## Tests

```bash
# Verify all floors have correct bidirectional exits
python3 tests/test_navigation.py

# Per-floor regression tests
python3 tests/test_floor5.py
python3 tests/test_floor7_floor6.py
python3 tests/test_floor9_fixes.py

# Map consistency (new — catches what test_navigation.py misses)
python3 tests/test_floor9_map.py        # floor 9 deep map check
python3 tests/test_all_floors_map.py    # all 9 floors + ASCII render
python3 tests/test_floor9_playthrough.py # end-to-end puzzle solve
```

Current test results: **9/9 floors pass map consistency** (bidirectional,
reachable from start, no orphan rooms, matches source where the source
is authoritative), and Floor 9 is verified end-to-end solvable.

## Build Notes

- **No external dependencies** — pure Python 3 stdlib
- Python 3.8+ recommended (uses `argparse`, `importlib`)
- Each floor module is self-contained and importable on its own (the test suite relies on this)

## Archive

Older work and superseded files are in [`archive/attempt-2026-06-04/`](archive/attempt-2026-06-04/). See its README for details on what was archived and why.

## License
Original game © Peter Kirsch, 1980. This port is for personal/historical preservation purposes.
