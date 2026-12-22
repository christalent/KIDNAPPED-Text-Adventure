# Floor 9 — Source-Verified Clock / Taping Mechanics

**Date:** 2026-12-06
**Authority:** Native 300-DPI raster pages (`work3000/native/pg1.jpeg`–`pg5.jpeg`), read directly.
Every line below was transcribed by me from a magnified native crop, NOT from the OCR text layer.

---

## Why this document exists

Two earlier review rounds fed the delegated agents the OCR-derived `KIDNAPPED.BAS`
and `KIDNAPPED_OCR.txt`. Those files are **corrupt** in specific, systematic ways:

| Corruption | Example |
|---|---|
| digit `4` renders as `1` | `A=14` → `A=l1`, `A=41` → `A=l71` |
| letter `M` renders as `TH` | `TM<23` → `TH<23` |
| `TM` mis-read as `TI` | `TI=INT(TM/2)` → `TI=IHT(TI/2)` |
| `TAPE` mis-read as `TIE` | `E$="APE"` → `E$="TIE"` |

A review round run on that basis produced **false findings**, including a
"hallucinated piranha" claim that the pixels disprove.

Also: the OCR text layer's **printed line numbers are not reliable**. The PDF's
embedded layer renders a printed `4` as `1`, so line `166` in the text layer may
be printed line `146`. Line identification must come from the raster.

---

## Verified source lines

### Line 390 — page 3 right, y ≈ 296 pt
```
ON ERROR GOTO 3000:C=0:TM=TM+1:PRINT:PRINT"WHAT DO YOU WANT TO DO";:INPUT A$:IF DT=2 THEN 720
ELSE IF A$="LOOK" THEN 300 ELSE IF A$=" JUMP" THEN 800 ELSE IF A$="SWIM" THEN 975
ELSE IF A$="WAIT" THEN 1050 ELSE PRINT:FOR B=1 TO 12:IF A$=B$(B) THEN 392 ELSE NEXT:GOTO394
```
**`TM` is the turn counter.** It increments on *every* command.

### Line 690 — page 3 right, y 67.1 pt (pixel crop `b690/p3R_y0058_00.png`)
```
690 IF E$="OCK" IF A=5 PRINT"TIME: ";:TI=INT(TM/2):IF TI>12 THEN PRINT"
PAST MIDNIGHT":GOTO5000 ELSE PRINT TI" P.M.":GOTO5000
```
Read from pixels at 6× upscale. The glyph after `INT(` is unambiguously **M**, not I and not H
(M's four-stroke shape is distinct in this typewriter face).

- `E$="OCK"` = last 3 chars of `CLOCK`.
- Room **5** only.
- **`TI=INT(TM/2)`** — `TI` is set to half the *turn counter*.
- Threshold is **`TI>12`**, printing `"PAST MIDNIGHT"`.

### Line 830 — page 3 right, y 337.6 pt (pixel crop `b830/p3R_y0334_00.png`)
```
830 IF D(B)<>9 THEN 850 ELSE IF A=11 IF E$="RES" IF TM<23 THEN PRINT"YOU'RE
ELECTROCUTED!":GOTO7200 ELSE IF I(57)=1 THEN EF=1:A$(12)="TAPED WIRES":H$(12)=A$(12):GOTO4900
ELSE PRINT"WIRES FALL APART AGAIN":GOTO5000
```
Read from pixels at 8× upscale. The variable is **`TM`**, not `M`, not `TH`.

- `E$="RES"` = last 3 chars of `WIRES`.
- Room **11** only.
- **Taping the wires while `TM<23` is fatal.**
- Otherwise requires **`I(57)=1`** — object 57 must already be held (the ELECTRIC TAPE from the room-10 cabinet, line 461).
- On success: `EF=1` (taped-wires flag) and object slot **12** becomes `"TAPED WIRES"`.

### Line 700 — page 3 right
```
700 IF D(B)<>6 THEN 830 ELSE IF E$<>"TON" THEN 1000 ELSE IF A=9 IF EF=1 THEN
PRINT"ELEVATOR GOES DOWN!":A=13:GOTO8000 ELSE PRINT"THE ELEVATOR ISN'T WORKING!":GOTO390
```
`EF` is the taped-wires flag; the elevator (room 9) only works if `EF=1`.

### Line 2100 — verb table
```
DATA ... GET,TAKE,DROP,PUT,GIVE,PAY,CLIMB,GO,ENTER,OPEN,READ,CHECK,WATCH,PRESS,PUSH,TAPE,TIE,
LIGHT,MAKE,GLUE,INFLATE,SHOOT,KNIT,DRINK,POUR,PLAY,THROW
```
**`TAPE` and `TIE` are two distinct source verbs.** `TIE` = tie rope (line 840, `E$="OPE"`,
room 64 → `I(54)`; line 845, room 17, sets `RS=1`).

---

## The intended floor-9 puzzle (source semantics)

1. `TM` counts commands.
2. The wires in room 11 are lethal to tape while `TM < 23`.
3. `EXAMINE CLOCK` in room 5 sets `TI = INT(TM/2)`. At `TM >= 26`, `TI >= 13 > 12` → **"PAST MIDNIGHT"**.
4. Once the power is off, taping the wires is safe (`TM>=23` already satisfied).
5. `TAPE WIRES` with the ELECTRIC TAPE (`I(57)=1`) → `EF=1`, slot 12 = `"TAPED WIRES"`.
6. Elevator in room 9 now works → floor 8.

**The solution is: WAIT ~24+ times, then examine the clock, then tape.**
Waiting is not flavour; it is the puzzle's core mechanism.

---

## Defects in `floors/floor_9.py`

### MAJOR-1 — The clock is a fabricated wall clock; `TM` is never implemented
`floor_9.py:203-209` declares `TIME_START_HOUR = 22`, `TIME_START_MIN = 0`,
`MINUTES_PER_TURN = 10`, `MIDNIGHT_TOTAL_MIN = 24*60`.
`floor_9.py:300-314` (`_current_time_str`, `_is_past_midnight`) compute a 12-hour
wall clock from `22:00 + 10 min/turn`.
`floor_9.py:316-322` (`_advance_time`) increments a turn counter that feeds *only* the display.

- There is **no `TM`** and no `TI` in the module. `TI` appears only in comments
  (`floor_9.py:196`, `floor_9.py:328`) where it is described as "the in-game hour" —
  which is wrong; the source's `TI` is `INT(TM/2)`, a *derived* quantity that is not
  even an hour.
- `_is_past_midnight()` returns `total >= 24*60`, i.e. it requires the clock to reach
  midnight (1440 min from 22:00 = 22 turns). The source's condition is `INT(TM/2) > 12`,
  i.e. `TM >= 26`.
- `EXAMINE CLOCK` (`floor_9.py:732-734`) returns `"Frozen at midnight. The in-game clock
  says ..."` — pure flavour. In the source, examining the clock is the **action that
  changes the world state** (`TI` is set, and the `"PAST MIDNIGHT"` branch fires).
- `floor_9.py:118` describes the clock as "stopped at midnight" in room 5 — the source
  has no such description.

### MAJOR-2 — The electrocution condition is inverted in difficulty
`floor_9.py:324-337` (`wires_live`):
```python
total = (self.TIME_START_HOUR * 60 + self.TIME_START_MIN
         + self._turn * self.MINUTES_PER_TURN)
return total < 23 * 60
```
- `TIME_START_MIN = 0`, `TIME_START_HOUR = 22` → `total` starts at **1320**.
- `23*60 = 1380`. So `wires_live` is `1320 + 10*turn < 1380` → `turn < 6`.
- Consequence: **the wires are live for the first 6 turns and safe forever after.**
- Source: wires are lethal to tape while `TM < 23`, i.e. **live for the first 23 commands**
  and safe after — and the player has no in-fiction reason to know that, which is
  exactly what the clock examine (line 690) is for.

The two implementations are not merely differently scaled; they are **inverted in
difficulty**. Source: the player must survive ~24 turns of not tapping. Python:
the player is in danger for only 6 turns and the safe window opens almost immediately.
Under the Python model, waiting is *never* required and the clock examine is *never*
required. The puzzle's core loop is absent.

### MAJOR-3 — `TM` is the wrong variable in the wiring check
Source line 830 tests `TM<23`. floor_9.py never has `TM`; it substitutes a
minute-of-day total. There is no code path in floor_9.py that corresponds to the
source's `IF TM<23` test, so the guard is not merely mis-scaled — it is a
different predicate on a different quantity.

### MAJOR-4 — The success branch requires the ELECTRIC TAPE; check the implementation
Source line 830 requires `I(57)=1` before taping succeeds, and on success sets
`EF=1` and `A$(12)="TAPED WIRES"`. Object 57 is the ELECTRIC TAPE from the room-10
cabinet (line 461: `ELSEIF$="APE"ANDCT=0THENJ=57:A$(J)="ELECTRIC TAPE"...:CT=1`).
Verify floor_9.py:
- requires the player to have obtained the electric tape from the room-10 cabinet;
- sets an `EF`-equivalent flag consumed by the room-9 elevator (source line 700);
- places `"TAPED WIRES"` into slot **12**;
- and that the failure branch prints `"WIRES FALL APART AGAIN"` rather than a death.

### MAJOR-5 — `TIE` is hijacked
`floor_9.py:417-418`:
```python
if verb in ("TIE", "TAPE"):
    return self._use("TAPE"), False
```
The source's verb table (line 2100) lists `TAPE` and `TIE` as **separate verbs**.
`TIE` belongs to rope-tying (line 840 `E$="OPE"` room 64; line 845 room 17 `RS=1`).
Binding `TIE` to the wires action on floor 9 means **`TIE WIRES` works** — a command
the source does not have — and if the floors share a dispatcher, it collides with
floor 6 (`TIE BALLOON`/`TIE STRING`) and floor 8 (`TIE ROPE`).
Note floor_9.py's own comment at `floor_9.py:415-416` cites the published walkthroughs
("LIGHT FLASHLIGHT"), so walkthrough fidelity was a goal here; the walkthroughs use
`TAPE`, so `TIE` need not be aliased at all.

### MINOR-6 — Object index space
Source uses 1-based `FOR J=1 TO 58` (line 470) and `FOR K=1 TO 7` inventory slots
(line 394). floor_9.py must be checked for off-by-one in the J=57 (electric tape) and
K=12 (taped wires) usages.

---

## Unresolved / needs verification

- Whether floor_9.py implements `WAIT` (source line 390 routes `WAIT` to 1050) and
  whether the wait is the only turn-consuming verb. If `WAIT` is missing, the source's
  solution path is unreachable in the Python version.
- The source's line 1050 (`WAIT` handler) — **RESOLVED 2026-12-06, see below.**
- Whether the source's `"PAST MIDNIGHT"` state persists across commands, and what
  `TI` gates besides the printed message (the OCR showed a `6000 IF TI<>-2` test at a
  *different* location that turned out to be the game's win block; the real `TI` gate
  is at line 690).

---

## Method notes (reusable)

To crop a printed listing line from the native raster:
```python
import sys; sys.path.insert(0,'/home/chris/projects/kidnap-decoder')
import nativecrop as nc
nc.number_map(page, 'L'|'R')      # printed number -> row geometry, numbers OCR'd from pixels
nc.bands(page, 'L'|'R', outdir, y0=..., y1=..., height_pt=..., scale=6)
```
`nc.bands` crops a **rectangle** of the column, so a guessed `y0` can land on the wrong
lines (it did once: a guess of y=430 hit line 840 instead of 690). Always take `y0` from
`number_map` geometry, or from the PDF text layer's word coordinates (which are reliable
for *position* even when the *characters* are corrupt).


---

## RESOLUTION 2026-12-06: source line 1050 read from native pixels

The outstanding gap has been closed. Line 1050 is **not** in
`audit/F15_SOURCE_LINES.json`; it was transcribed from the 300-DPI
native raster (page 4, left column, y 372.4699–380.8813 pt, native
pixel row `(242, 791, 1548, 1590)`), cropped at 8x to
`/home/chris/.hermes/cache/scratch/b1050/line1050.png`.

**Line 1050, verbatim:**

```
1050 PRINT"3 HOURS PASS":TM=TM+5:GOTO390
```

### What this establishes

1. **A WAIT advances TM by 6, not 1.** Line 390 (`TM=TM+1`) runs first
   for every command; the WAIT handler at 1050 then adds 5 more. The
   source announces `"3 HOURS PASS"` — 5 TM units, and TI = INT(TM/2),
   so 5 half-hours rounds to the 3 hours the source prints.

2. **TM is never explicitly initialised anywhere in the listing.** A
   full-raster OCR sweep of every listing row on pages 2–5, both
   columns, for the pattern `TM\s*=` returns **exactly one hit**:
   line 1050. There is no `TM=0`, no `TM=1`, no init block. BASIC
   therefore starts TM at **0**.

3. **TM is a half-hour counter, not a raw turn counter.** With
   TI = INT(TM/2) (line 690) and TM starting at 0, TI is the hour of
   day, and `IF TI>12 THEN PRINT"PAST MIDNIGHT"` fires from TM=26.

### This reconciles both published solutions

The live-wire test is `IF TM<23` (line 830, native pixels read
`IFTM<23`). Under the source's own arithmetic:

| Route | TAPE WIRES at | TM at that point | Wires live? |
|---|---|---|---|
| Francis | command 21, preceded by one WAIT | 20 + 1 + 5 = **26** | no — safe |
| Francis without the WAIT | command 21 | 21 | **yes — electrocuted** |
| Gunness | command 29, no WAIT | **29** | no — safe |

The WAIT in Francis's published route is **not flavour** — it is the
mechanical step that pushes TM past 23. The previous contradiction
("both published solutions electrocute themselves") was an artefact of
modelling TM as a raw command counter with WAIT advancing it by 1.

### Implementation

`floors/floor_9.py`:

- `WAIT_TM_BONUS = 5` — source n=1050.
- `WAIT_MESSAGE = "3 HOURS PASS"` — source n=1050.
- `_advance_time(bonus=0)` does `self._turn += 1 + bonus`.
- The WAIT handler calls `self._advance_time(bonus=self.WAIT_TM_BONUS)`.

### Tests

- `tests/test_floor9_playthrough.py::test_wait_advances_tm_by_six`
  asserts TM=0 at start, TM=1 after one command, TM=7 after a WAIT,
  and that the WAIT message contains "3 HOURS PASS".
- `tests/test_full_game_escape.py` — Francis and Gunness both escape
  the building; previously Francis failed with
  `PRESS BUTTON: no transition.` because he was electrocuted first.
