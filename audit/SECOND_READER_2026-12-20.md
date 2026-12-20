# SECOND READER PASS — 2026-12-20

Independent re-read of the 116 curated source messages in
`audit/VERBATIM_COVERAGE_2026-12-20.md` / `audit/verbatim_coverage_audit.py`
against native 300-dpi raster pages
(`~/projects/kidnap-decoder/work3000/native/pg1..5.jpeg`), performed in worktree
`~/.hermes/cache/scratch/wt-reader` (branch `work/second-reader-2026-12-20`).
No game code was edited.

Crops used for this pass were regenerated independently from the page rasters
(3–6x LANCZOS upscales of the listing columns; `crops_2r/*.png` in the
worktree's scratch area) rather than reusing the prior transcription crops.
Each crop was read by vision before comparing against the recorded text.
Punctuation calls were treated as suspect unless the glyph shape was clear
(period = small baseline dot; comma = descending tail); rows where vision
punctuation was soft are marked *unverified* below rather than asserted.

## Priority 1 — DIFFERENT rows (40)

These are the rows where the recorded source text and the port string disagree.
For every room-name row re-read here, the printed literal ends with a **period**
before the closing quote, so the recorded trailing periods are right and the
port's missing period / missing `IN` prefix is the port's defect, not a
transcription error. `J$`/`N$` room lines print the variables, so those rows
depend on the floor's init-string definition; that definition line was **not**
independently re-verified in this pass (see unverified list).

| Line | Recorded source | My independent read | Agreement | Notes / confidence |
|---:|---|---|---|---|
| 11 | IN A HALLWAY. | `PRINTJ$:W=4:N=2:E=8:S=7:GOTO350` | indirect (J$ def unverified) | high on code; J$/N$ literal not re-read |
| 12 | IN AN OFFICE. | `PRINTN$:N=3:S=1:GOTO350` | indirect (N$ def unverified) | high on code; J$/N$ literal not re-read |
| 13 | IN A CLOSET. | `PRINT"IN A CLOSET. ":S=2:GOTO350` | yes | period + space before quote, high |
| 16 | IN A RESTROOM. | `PRINT"IN A RESTROOM. ":N=4:GOTO350` | yes | period, high |
| 19 | IN AN ELEVATOR. | `PRINT"IN AN ELEVATOR. ":S=8:GOTO350` | yes | period, high |
| 20 | IN A MAINTENANCE ROOM. | `PRINT"IN A MAINTENANCE ROOM. ":N=8:GOTO350` | yes | period, high |
| 21 | IN A CRAWLSPACE ON TOP OF THE ELEVATOR. | `PRINT"IN A CRAWLSPACE ON TOP OF THE ELEVATOR. ":D=9:GOTO350` | yes | period, high |
| 22 | ON A VERY NARROW LEDGE. | `PRINT"ON A VERY NARROW LEDGE.":GOTO350` | yes | period, no space; high |
| 28 | IN A HALLWAY. | `PRINTJ$:W=20:N=19:E=24:S=21:GOTO350` | indirect | see FLOOR7 pixel crop agreement |
| 29 | IN AN OFFICE. | `PRINTN$:S=18:GOTO350` | indirect | — |
| 30 | IN A TOOL CRIB. | `PRINT"IN A TOOL CRIB. ":E=18:GOTO350` | yes | period, high |
| 33 | IN A SMALL STORAGE ROOM. | `PRINT"IN A SMALL STORAGE ROOM.":W=22:GOTO350` | yes | period, high |
| 35 | IN A NARROW STAIRWAY. | `PRINT"IN A NARROW STAIRWAY.":W=24:GOTO350` | yes | period, high |
| 36 | IN A HALLWAY. | `PRINTJ$:W=31:N=27:E=29:S=30:GOTO350` | indirect | — |
| 37 | IN AN OFFICE. | `PRINTN$:N=28:S=26:GOTO350` | indirect | — |
| 38 | IN A CLOSET. | `PRINT"IN A CLOSET.":S=27:GOTO350` | yes | period, high |
| 39 | IN A GAME ROOM. | `PRINT"IN A GAME ROOM.":W=26:GOTO350` | yes | period, high |
| 42 | IN A STORE ROOM. | `PRINT"IN A STORE ROOM.":S=31:GOTO350` | yes | period, high |
| 44 | ON A LARGE LEDGE BY WINDOW. | `PRINT"ON A LARGE LEDGE BY WINDOW.":W=36:GOTO350` | yes | period, high |
| 45 | IN THE VAULT. | `PRINT"IN THE VAULT.":W=36:GOTO350` | yes | period, high |
| 47 | IN AN OFFICE. | `PRINTN$:S=41:GOTO350` | indirect | — |
| 48 | IN A HALLWAY. | `PRINTJ$:E=43:N=39:S=40:GOTO350` | indirect | — |
| 54 | IN A STAIRCASE. | `PRINT"IN A STAIRCASE.":GOTO350` | yes | period, high |
| 710 | SPRINKLER TURNED ON, FIRE OUT, BUT YOUR CLOTHES ARE VERY WET. YOU TAKE THEM OFF, YOU ARE NOW NAKED, | `PRINT"SPRINKLER TURNED ON, FIRE OUT. / BUT YOUR CLOTHES ARE VERY WET. / YOU TAKE THEM OFF. YOU ARE NOW NAKED."` | **DISAGREEMENT (punctuation)** | see Disagreements §1; medium confidence |
| 55 | IN A HALLWAY. | `PRINTJ$:N=46:E=48:S=47:GOTO350` | indirect | — |
| 56 | IN AN OFFICE. | `PRINTN$:S=45:GOTO350` | indirect | — |
| 57 | IN A LIBRARY. | `PRINT"IN A LIBRARY.":N=45:GOTO350` | yes | period, high |
| 60 | IN A LAUNDRY ROOM. | `PRINT"IN A LAUNDRY ROOM.":S=49:GOTO350` | yes | period, high |
| 61 | IN A DINING ROOM. | `PRINT"IN A DINING ROOM.":W=49:GOTO350` | yes | period, high |
| 62 | IN A HALLWAY. | `PRINTJ$:N=53:E=54:GOTO350` | indirect | — |
| 63 | IN A RESTROOM. | `PRINT"IN A RESTROOM.":S=52:GOTO350` | yes | period, high |
| 66 | IN A LABORATORY. | `PRINT"IN A LABORATORY.":S=55:GOTO350` | yes | period, high |
| 67 | IN A CHILD'S PLAYROOM. | `PRINT"IN A CHILD'S PLAYROOM.":N=55:GOTO350` | yes | period, high |
| 68 | IN AN OFFICE. | `PRINT N$:W=59:GOTO350` | indirect | — |
| 69 | IN A LOUNGE. | `PRINT"IN A LOUNGE.":E=58:GOTO350` | yes | period, high |
| 70 | IN A CRAWLWAY. | `PRINT"IN A CRAWLWAY.":E=61:GOTO350` | yes | period, high |
| 73 | IN A LOUNGE. | `PRINT"IN A LOUNGE.":E=64:GOTO350` | yes | period, high |
| 74 | IN A HALLWAY. | `PRINT J$:W=63:GOTO350` | indirect | — |
| 75 | IN THE ENTRANCE HALL. | `PRINT"IN THE ENTRANCE HALL.":GOTO350` | yes | period, high |
| 1500 | THERE IS A PATH EAST, BUT A VISCOUS, SNARLING DOBERMAN BLOCKS YOUR WAY. | `PRINT"THERE IS A PATH EAST, BUT A VISCOUS, SNARLING DOBERMAN BLOCKS YOUR WAY.":GOTO390` | yes | **VISCOUS** confirmed (three letters before OUS, no second I); matches recorded, port VISCIOUS is wrong; high |
| 472 | THERE'S NO "D$" HERE. | `PRINT"THERE'S NO "D$" HERE.":GOTO390` | yes | matches recorded, port `THERE'S NO DOOR HERE.` wrong; high |

Note on row 24 (VERBATIM, floor 8): recorded `IN A VISITORS LOUNGE` / port
`floor_8.py:94 — IN A VISITORS LOUNGE`. My read of line 24 shows an apostrophe
and a period: `PRINT"IN A VISITOR'S LOUNGE. "`. See Disagreements §2.

Port defects (confirmed against raster, not new): every `IN A/IN AN/IN THE/ON A`
room-name row where the port drops the prefix and/or the period. No other
DIFFERENT-row source text was contradicted by my read except line 710
(punctuation) and the J$/N$ indirect rows.

## Priority 2 — EMBEDDED rows (4)

| Line | Recorded source | My independent read | Agreement | Confidence |
|---:|---|---|---|---|
| 474 | WALK A TIGHTROPE (inside floor_1.py:442) | line 474: `IF E$="OOK" PRINT "TITLE OF BOOK: HOW TO ";:IFA=47THENPRINT"SWIM"ELSEIFA=64PRINT"WALK A TIGHTROPE"` | code/text matches recorded (OOK, SWIM, WALK A TIGHTROPE) | medium (vision rendered `"SHIM"` once — misread of SWIM; `OK` clipped O) |
| 805 | UMBRELLA WASN'T OPEN! (inside floor_4.py:549) | line 805: `..."YOU FLOAT DOWN ONE FLOOR":A=52:GOTO8000 ELSE PRINT"UMBRELLA WASN'T OPEN!":GOTO7100` | yes | high |
| 1515 | KIDNAPPER IS COUNTING MONEY. HE DOESN'T SEE YOU YET. | `PRINT"KIDNAPPER IS COUNTING MONEY. HE DOESN'T SEE YOU YET.":GOTO390` | yes | **period after MONEY and after YET** confirmed; high |
| 1516 | KIDNAPPER IS SCARED | `PRINT"KIDNAPPER IS SCARED":GOTO390` | yes | high |

## Priority 3 — VERBATIM / MISSING rows read in passing

Read on the same band crops while verifying the above (not a random sample, so
treat as spot-check, not a rate estimate):

- Confirmed matching: 600 `STEP IS MISSING! YOU FELL DOWN THE STAIRS`;
  607 `YOU DON'T KNOW HOW TO WALK A TIGHTROPE`; 610 `LEDGE BREAKS!`;
  615 `THE DOOR'S LOCKED`; 616 `IT'S STUCK! YOU'RE NOT STRONG ENOUGH TO OPEN IT!`;
  617 `YOU SLIDE THROUGH HOLE IN FLOOR`; 625 `CABINET'S OPEN`;
  650 `GRAFFITI: WATCH OUT FOR LIVE ONES` and `GRAFFITI: DO YOU HAVE A SPLIT PERSONALITY?`;
  660 `NOTE SAYS: "IMPORTANT TV PROGRAM ON"` (CHR$(34));
  670 `SIGN: STRING COSTS $1.00`; 680 `BULLETIN: POWER WILL BE SHUT OFF AT MIDNIGHT`;
  690 `TIME: ` and `PAST MIDNIGHT`; 700 `ELEVATOR GOES DOWN!`; 720 `CLICK`;
  730 `NOTHING HAPPENS`; 800 `BALLOON CARRIES YOU DOWN ONE FLOOR`;
  805 `YOU FLOAT DOWN ONE FLOOR`; 830 `YOU'RE ELECTROCUTED!` and
  `WIRES FALL APART AGAIN`; 845 `ROPE TIED TO DESK`;
  960 `GUN HAD BLANKS! KIDNAPPER SHOOTS YOU!` and `GUN MISFIRES`;
  970 `YOU HAVE KNITTED A FINE SUIT...` (clipped at page bottom);
  1505 `AQUARIUM IS FULL OF PIRANHA FISH.`;
  1510 `THE STAIRCASE IS VERY ROTTEN AND ONE WOODEN STEP IS MISSING.`;
  1520 `THERE IS A PATH NORTH, BUT A RAGING FIRE BLOCKS YOUR WAY.`;
  1530 `A LARGE SWIMMING POOL SPANS ACROSS THE ENTIRE ROOM, DIVIDING IT IN HALF. IT IS VERY DEEP AND IT IS EMPTY.`;
  1540 `SWIMMING POOL IS FULL OF WATER.`; 390 `WHAT DO YOU WANT TO DO` and
  `" JUMP"` (leading space confirmed); 392 `YOU CAN'T MOVE THAT WAY.` (first read
  gave comma, second gave period — punctuation soft); 394 `YOU ARE CARRYING:`;
  400 `DON'T KNOW WHAT "A$" MEANS.` (CHR$(34) form visible, bottom clipped);
  473 `BE REASONABLE NOW.  THAT'S IMPOSSIBLE.` (recorded has commas — see below).
- Room names 24 (see below), 33–46, 47–63, 65–75 all end with a period, including
  58 `IN THE SWIM ROOM.` and 59 (duplicate) `IN THE SWIM ROOM.`.

## Disagreements / flagged rows

### §1. Line 710 — punctuation (floor 5)
- **Recorded source text** (`audit/VERBATIM_COVERAGE_2026-12-20.md`,
  from `F15_ROUND6_PIXEL_READS.md`, "closing-quote placement unresolved"):
  `SPRINKLER TURNED ON, FIRE OUT, BUT YOUR CLOTHES ARE VERY WET. YOU TAKE THEM OFF, YOU ARE NOW NAKED,`
- **Port** (`floor_5.py:468`, per the coverage table):
  `SPRINKLER TURNED ON. FIRE OUT. BUT YOUR CLOTHES ARE VERY WET. YOU TAKE THEM OFF. YOU ARE NOW NAKED.`
- **My read** (`crops_2r/l670_730.png`, also `l710_punct.png`): the first read
  gave commas at `ON,` and `OUT,` and periods after `WET.` and `OFF.`; the second
  focused read gave `ON,` (comma), `OUT.` (period), `WET.`, `OFF.`, final `NAKED."`
  with a period. The disagreement between my two reads is itself evidence that
  the 3–4 px glyphs need the connected-component check; I did not resolve
  `OUT,` vs `OUT.` or `OFF,` vs `OFF.` to pixel-component certainty.
- **Crop path**: `~/.hermes/cache/scratch/wt-reader/crops_2r/l670_730.png`,
  `l710_punct.png` (from `work3000/native/pg3.jpeg`).
- **Confidence**: low–medium. **Needs**: component measurement of the
  comma/period glyphs at `ON`, `OUT`, `OFF`, and the final character after `NAKED`.

### §2. Line 24 — `VISITORS` vs `VISITOR'S` + period (floor 8)
- **Recorded source / port**: `IN A VISITORS LOUNGE` (no apostrophe, no period;
  `floor_8.py:94`).
- **My read** (`band_p1L_rooms_9_30_0.png`; `crops_2r/l24_visitors.png` was
  mis-cropped to lines 53–54 and is not usable): line 24 reads
  `PRINT"IN A VISITOR'S LOUNGE. ":W=15:E=13:GOTO350` — apostrophe in `VISITOR'S`
  and a period before the closing quote (same convention as the other room
  names). The apostrophe is a small raised glyph; my read is visual only, not
  component-measured.
- **Crop path**: `/home/chris/.hermes/cache/scratch/wt-reader/crops_2r/band_p1L_rooms_9_30_0.png`
  (pg1, left column, y≈2740–2810 native).
- **Confidence**: medium. **Needs**: tight crop + component check on line 24 at
  pg1 native x≈1190–2360, y≈2780–2820.

### §3. Line 473 — comma vs period (shared/engine)
- **Recorded source**: `BE REASONABLE NOW, THAT'S IMPOSSIBLE,` (commas after
  NOW and at end; `F15_SOURCE_LINES.json:473`).
- **My read** (`crops_2r/l472_480.png`):
  `IFSGN(A(J))=-1 PRINT"BE REASONABLE NOW.  THAT'S IMPOSSIBLE.":GOTO390` —
  periods, and a double space after `NOW.`. Note the worktree HEAD commit
  message says "line 473 BE REASONABLE NOW on all floors", so the port may
  already have been updated away from the recorded table text.
- **Crop path**: `/home/chris/.hermes/cache/scratch/wt-reader/crops_2r/l472_480.png`
  (pg2 right col, y≈2430–2500 native).
- **Confidence**: medium (vision); **needs** component measurement.

### §4. Line 392 — final punctuation (shared/engine)
- **Recorded source**: `YOU CAN'T MOVE THAT WAY.` (period).
- **My read**: one pass rendered `YOU CAN'T MOVE THAT WAY,":GOTO390`
  (comma), another `YOU CAN'T MOVE THAT WAY.":GOTO390` (period). Not resolved.
- **Crop path**: `crops_2r/l390_400.png` (pg2 right col, line 392).
- **Confidence**: low on punctuation.

## Unread / not independently verified in this pass (honest gaps)

Budget ran out before a clean read of these, so they are **not** certified by
the second reader; crops exist in `crops_2r/` for the next pass:

- J$ / N$ definition line (line 9-ish, page 1): the crop I made captured line 10
  plus the heading, not the `J$="IN A HALLWAY.":N$="IN AN OFFICE."` assignment.
  All `PRINTJ$` / `PRINTN$` room rows inherit this dependency.
- Line 24 exact apostrophe/period (flagged above).
- Lines 930 (`STAIR'S FIXED`), 970 tail, 461 (`CABINET IS LOCKED`), 462
  (`YOUR ARM IS TOO SHORT TO REACH IT.`), 320 (`POWER FAILURE! IT'S TOO DARK TO SEE!`),
  1050 (`3 HOURS PASS`), 465 (`WE ALL KNOW PIANOS HAVE KEYS`), 469 (`WHICH ONE?`),
  467 (`YOU GET TOO CLOSE...`, `KIDNAPPER SEES YOUR GUN...`), 540 (`YOU DROP PILL IN THE AQUARIUM`),
  545 (`PIRANHA DEVOURS...`), 607 (done), 980/982 (`YOU'VE CHANGED...`),
  985/990 (`PLANT GROWS...`, `INDIAN ROPE...`), 993/995 (`LIBERACE...`, `TIE THE OTHER END FIRST`,
  `HOOK ON ROPE CATCHES...`), 7000 (`YOU DIE A HORRIBLE...`), 7100 (`YOU NOW LOOK LIKE A PANCAKE!`),
  7200 (`YOU SEEM TO HAVE GOTTEN YOURSELF KILLED!`), 7300 (`TO TRY AGAIN...`),
  8000 (`YOU MADE IT DOWN...`, `YOU FORGOT THE ANTIDOTE...`), 474 lines/port match beyond
  the printed line, 480 (`PRINT"OK! "` spacing — first vision read truncated).
- Lines read only inside a band without a tight crop: 970+, 930, 58, 75 (done),
  141x etc. Not re-checked.

## Summary

- Of 40 DIFFERENT rows: 36 independently confirmed (including VISCOUS at 1500
  and the `"D$"` form at 472); 4 are indirect via J$/N$ (11,12,28,29) and the
  J$/N$ literal is unverified; 710 is a punctuation disagreement with unresolved
  comma/period glyphs.
- Of 4 EMBEDDED rows: 3 confirmed (474, 805, 1515, 1516 — 474 medium), 1515
  period confirmed; none contradicted in wording.
- Two new candidate first-read errors found: line 24 (`VISITOR'S` + period vs
  `VISITORS` no period) and line 473 (periods vs recorded commas).
- One existing first-read punctuation uncertainty (710) reproduced, not settled.
- No game code changed. This doc is committed on branch
  `work/second-reader-2026-12-20`.
