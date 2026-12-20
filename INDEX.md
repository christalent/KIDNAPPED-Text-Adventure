# kidnapped-text-adventure

**Purpose:** Python text adventure game (kidnap-themed).
**Status:** active — full-game escape test green, floor-by-floor source audit in progress
**Last touched:** 2026-12-20

## Structure
- Python source for a terminal text adventure
- `tests/run_all.py` — the test runner (use this; `unittest discover` silently collects ZERO tests)
- `tests/test_full_game_escape.py` — replays both published solutions from floor 9 to the street
- README.md — how to play

## Notes
- Source of truth is `KIDNAPPED_Original.pdf` (SoftSide, Dec 1980), read from native pixels.
  `KIDNAPPED.BAS` is an OCR reconstruction and is evidence, not truth.
- Pixel-read tooling lives in `~/projects/kidnap-decoder/`, NOT in scratch.


## Floors 1-5: rewritten and verified (2026-11-11)

`audit/FLOORS_1_5_GROUND_TRUTH.md` carries the pixel-verified room-to-floor
mapping for floors 1-5 (rooms 37-65), the per-floor item placement, and a
command-by-command replay of both published walkthroughs.

`floors/floor_1.py` .. `floors/floor_5.py` have been rewritten against that
file (commit 7a525d6): the old room set (66-75, ALLIGATOR, INDIAN ROPE) is
gone. Each floor declares `VERB_LINK_PAIRS` for the room pairs that a verb
action links rather than a compass exit, and `_here()` sees fixed scenery as
well as takeable items.

`tests/authoritative_tables.py` loads floors 1-5 straight out of
`audit/floors_1_5_verified.json`, so all 9 floors are source-validated
against an audit table. `tests/run_all.py`: 14/14 test files pass.

Still open on floors 1-5: the listing's handler code (pages 2-4) has not been
transcribed, so the puzzle state machines are reconstructed from the two
published walkthroughs and marked INFERRED in each module docstring.


## Full-game escape test (2026-11-11)

`tests/test_full_game_escape.py` replays BOTH published solutions - Francis
(`archive/solutions/sol_atari.txt`) and Gunness (`archive/solutions/
sol_gunness.txt`) - command for command, floor 9 down to the street.

It drives `kidnapped.GameRunner`, a REPL-free wrapper around the real
dispatcher that `main()` also uses, so the test and the game share one
transition path. Every room is checked against the pixel-verified tables in
`tests/authoritative_tables.py`, every floor transition against that floor's
audited arrival room.

The test found three real defects, all fixed:
- floor 9 did not accept `LIGHT FLASHLIGHT` (both walkthroughs use it)
- floor 1 matched a carried floor-8 `ROPE` before the room's own
  `LONG ROPE`, so `GET ROPE` grabbed the wrong rope
- the REPL and a test had no shared entry point

`tests/run_all.py`: 15/15 test files pass.


## Verb table aliases + Gunness replay (2026-12-04)

### GIVE and ENTER are alias groups, not missing mechanics

DATA 2100/2110 (pixel-exact) dispatches on the verb INDEX, and the index
codes are shared by groups of verbs:

    code 2 -> DROP, PUT, GIVE, PAY
    code 3 -> CLIMB, GO, ENTER

The remake already implemented both code groups under the other names in
each group, so `GIVE` and `ENTER` were reachable in the original with no
new mechanic.  `kidnapped.py` now carries a global `VERB_ALIASES` map
applied in `GameRunner.send`, so both verbs work on all nine floors.

`PAY` is deliberately NOT aliased to DROP - on floor 6 the source uses
`PUT DOLLAR` to buy string, so PAY keeps its own meaning.

Covered by `tests/test_verb_table_aliases.py`.

### The Gunness parser had never run

`~/projects/kidnap-decoder/stage9_gunness.py` had two bugs:

1. A `re.sub` replacement referenced a capture group that did not exist
   (the pattern used a lookahead) - it raised `re.PatternError` on the
   first line of real input.
2. Parenthesised comments were stripped per line, but Gunness's comments
   wrap across line breaks. The comment tail leaked out as a bogus
   command and truncated the real one.

Fixed by stripping comments across the whole document, then splitting on
the "Floor N:" markers.  Result: 164 commands, replayed through the real
dispatcher, **ESCAPED at #163 with 0 refusals and 0 unknown verbs.**

Covered by `tests/test_gunness_replay.py`.  Gunness and Francis/Atari
are now BOTH independent witnesses that the remake matches the published
game.

`tests/run_all.py`: 17/17 test files pass.


## 2026-12-20 audit round (branch work/floor9-audit-2026-11-03, merged)
- Floor 9 ground truth reconciled (all open questions resolved); OPEN_REGION_QUEUE closed (6/6).
- test_all_floors_map.py rebuilt against pixel-verified floors 1-5 data; floors 6-9 marked UNVERIFIED.
- Verbatim coverage honest baseline: 53% (audit/VERBATIM_COVERAGE_2026-12-20.md). Fuzz: 0 crashes, no invented deaths (audit/FUZZ_2026-12-20.md).
- Port fixes: VISCOUS typo, floor 3 gate 616, floor 6 non-ledge JUMP death.
- Missing-message fixes merged (700/805/720/970/465/474/469/617/390); transition text carried on runner.last_transition_note, marker unchanged.
- NOT DONE: 400, 473, room 12 narrow ledge.
- RESOLVED 2026-12-20 (work/punct-2026-12-20): 7300 terminator is a period, 474 book-title terminator is a colon, 480 prints `OK!` with no trailing space. All three match the existing port; evidence in audit/PUNCT_RESOLUTION_2026-12-20.md.
- OPEN: floor 1 key-less rope dead end is source-faithful.
