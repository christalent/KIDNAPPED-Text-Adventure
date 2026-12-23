# OCR vs PIXELS -- source-correction log (2026-11-04)

Subject: the SoftSide Dec-1980 *KIDNAPPED!* listing (Vol.3 No.03), scanned as
`KIDNAPPED_Original.pdf` in this repo.

## Method
1. Native 300 ppi render of each PDF page (`pdftoppm -r 300 -gray`).
2. Focused crops of the disputed tokens, read at magnification.
3. Cross-read against two independent OCR passes of the same listing:
   - the PDF's embedded text layer (`KIDNAPPED_OCR.txt`)
   - Archive.org `SoftSide_27_Vol_3-03_1980-12_Kidnapped_djvu.txt` (same magazine scan)
   - Archive.org SoftSide issue 34 (Jul-1981 Apple/Atari re-listing of the program)
4. Where the audit re-lists a token in a room whose module is already audited in this
   repo, the module was used as an independent third witness.

## The systematic corruption
The print is degraded and both OCR passes read the digit **4 as 1**.
`FLOOR9_GROUND_TRUTH.md` already proved it on the map lines
(line 23: OCR `W=11` vs pixels `W=14`; line 25: `E=11` vs `E=14`; line 28: `E=21` vs `E=24`).
The same repair is required in the DATA rows, where it changes e.g.
`KNITTING NEEDLES,10` -> `,40`, `LOCKED DOOR,-13` -> `,-43`, `STAIRS,-11` -> `,-44`,
`SMALL BOOK,61` -> `,64`, `AQUARIUM,-11` -> `,-14`, `PUSH BUTTON ON WALL,-16` -> `,-46`.

## Token-by-token

| # | passage | OCR reading | pixel / 2nd-listing reading | verdict |
|---|---|---|---|---|
| 1 | floor 9 room 6 graffiti (listing line 650) | `MATCH WT FOR LIVE INMATES` (BAS), `MATCH WIT FOR LIVE WIRES.` (repo) | `WATCH OUT FOR LIVE ONES` | **FIXED** in `floors/floor_9.py` + `KIDNAPPED.BAS` |
| 2 | second graffiti literal (line 650, A=53) | `DO YOU HAVE A SPLIT PERSONALITY?` | same, plus Jul-1981 re-listing `GRAFFITI; Do you have a split personality` | confirmed, unchanged |
| 3 | DATA 2000, broom | `BROOM`,4 (BAS) | `LONG BROOM`,3 | **confirmed 3**; broom stays on floor 9 room 3 (user verified in play) |
| 4 | DATA 2000, aquarium | `ADMISSION`,-11 (BAS) | `AQUARIUM`,-14 | **FIXED** to -14 (matches audited floor 8 room 14) |
| 5 | DATA 2000, elevator button | `PUSH BUTTON`,-9 (BAS) | `DOWN BUTTON`,-9 | **FIXED** (audited floor 9 room 9) |
| 6 | DATA 2000, live wires | `TWO 'LIVE' WIRES`,-11 (BAS) | `ENDS OF 2 'LIVE' WIRES`,-11 | **FIXED** (audited floor 9 room 11) |
| 7 | DATA 2020 row | `LOCKED ~,-13 ... NEEDLES,10 ... -12 ... STAIRS,-11` | `LOCKED DOOR,-43 ... NEEDLES,40 ... -42 ... STAIRS,-44` | **FIXED** in transcription file |
| 8 | DATA 2030 row | `BOOK,~7 ... -16` | `BOOK,47 ... PUSH BUTTON ON WALL,-46` | **FIXED** in transcription file |
| 9 | DATA 2040 row | `SHALL BQOK,61` | `SMALL BOOK,64` | **FIXED** in transcription file |
| 10 | DATA 2040, BAS row was empty | `10040 DATA"",0` | real 2040 row present in the listing | **FIXED** in transcription file |
| 11 | item name `KEY ON A KEY CHAIN` (BAS) | KEY ON A KEY CHAIN | `KEY MAKING MACHINE` | **FIXED** in transcription file |
| 12 | item name `THICK CURTAIN SHEET` (BAS) | CURTAIN | `COPPER` | **FIXED** in transcription file |
| 13 | `TIN FOIL`,-33 (BAS) | TIN FOIL | `OPEN WINDOW`,-33 | **FIXED** in transcription file |
| 14 | `GOLD'S SLIDE` (BAS) | GOLD'S | `CHILD'S SLIDE` | **FIXED** in transcription file |
| 15 | `EVERY PUPIL'S LAMP`,50 (BAS) | EVERY PUPIL'S LAMP | `MARY POPPIN'S UMBRELLA`,50 | **FIXED** in transcription file |
| 16 | DATA 2010 row, `LOCKED DOOR` room | -21 | Jul-1981 re-listing: `LOCKED DOOR, -24` | **RESOLVED -24** -- second listing agrees with the 4->1 repair |

## Still open (marked UNRESOLVED, not guessed)
- The item lists for source rooms 18-25 (floor 7) and 45-52 (floor 4) are UNRESOLVED here:
  floors 7 and 4 are still on stale room IDs in this repo, so their DATA rows have not
  been reconciled yet.
- The 2010-row "LOCKED DOOR" room is now resolved to -24 (row 16 above); the remaining
  2000/2010 items are confirmed by the audited floor 8/9 modules.

## What was NOT changed
- The broom stays on floor 9 room 3 (source `LONG BROOM`,3; both listings agree; user
  completed floor 9 in play).
- `KIDNAPPED_OCR.txt` is left untouched on purpose: it is the raw evidence layer.
  Corrected readings live in `KIDNAPPED_SOURCE_CORRECTED.txt`.
- `KIDNAPPED.BAS` DATA rows were **not** rewritten wholesale -- that file is a
  hand-transcribed, structurally different artifact; the corrected rows are published
  separately and the BAS now carries a header pointing at them.
- Floors 1-7 code untouched except the floor 9 graffiti string; floors 7, 5, 4, 3, 2, 1
  still carry stale room IDs and are rewritten floor-by-floor (floor 6 is next).

## Artifacts
- `KIDNAPPED_SOURCE_CORRECTED.txt` -- corrected source transcription with confidence tags
- `KIDNAPPED_OCR.txt` -- untouched raw OCR
- `FLOOR9_GROUND_TRUTH.md`, `FLOOR9_AUDIT_2026-11-03.md` -- floor 9 audit


## Line 618 — CHAIR, not HAIR (2026-12-22)

- OCR / clipped crop: `...PRINT"YOU STEP ON THE HAIR AND MIST..."`
- Correct (original PDF): `618 IF A=9 IF E$="OOR" OR E$="AIR" IF I(3)=A THEN PRINT"YOU STEP ON THE CHAIR AND JUST MANAGE TO REACH THE TRAP DOOR":A=11:GOTO5000 ELSE PRINT"YOU CAN'T REACH IT":GOTO5000`
- The printed line wraps mid-word: the 'C' of CHAIR is the last character of one row and 'HAIR' starts the next, so OCR and the clipped crop read 'HAIR'. Verified as CHAIR against the original PDF (Chris, 2026-12-22).
- `KIDNAPPED_OCR.txt` is left as the raw OCR text layer (locator only).

## Floor 9 PDF reads (2026-12-22)

- **220:** `TM=-2` confirmed (TM starts at -2, not 0).
- **461:** remainder read: `...ELSE IF E$="APE" AND CT=0 THEN J=57:A$(J)="ELECTRIC TAPE":H$(J)=A$(J):A(J)=10:CT=1` (no GOTO after CT=1).
- **700:** no ELSE after `GOTO8000`. EF=0 falls through to 730 `NOTHING HAPPENS`. The port's old "THE ELEVATOR ISN'T WORKING!" was invented and is removed.
- **830:** `IF TM<23` confirmed (not `M<23`).
- **390:** `IF DT=2 THEN 7200` confirmed from the PDF 2026-12-22 (JSON had `720`). Port unchanged.
- **850:** `IF A<13 IF E$="GHT" IF I(56)=1 K3=56:...DK=1` from the PDF 2026-12-22 (JSON had `A=13`, `I(50)`). Port unchanged.

## Reference listing decision (2026-12-22)

`KIDNAPPED_OCR_REVIEWED.txt` (ChatGPT, scan-reviewed) is now the **reference listing**.
Compared against `audit/F15_SOURCE_LINES.json`: 85 overlapping lines, 58 identical, 27 differing.
In every disagreement checked, the reviewed listing was correct.

Confirmed by Chris against the original PDF: 388, 392 (colon, not semicolon), 465 (`A$(J)=E$`),
545 (`PINCHER`), 650, 845 (`"ROPE HANGING OUT WINDOW" ... R1=1`), 1500 (`VISCIOUS`).
Decided on code-consistency grounds: `*` not `X` (AND); 360-365 `>0`; 545 `DP`; 607 `:GOTO300`;
608 `"DOW"`; 616 `GOTO300`; 696 `BR=1`; 710 `FR=1`; 930/995 `R$`/`M$`; 970 `FR=1 ... "HES"`; 2100 `WEST,W`.

`audit/F15_SOURCE_LINES.json` and `KIDNAPPED_SOURCE_CORRECTED.txt` are superseded where they differ.
Next: audit the Python port against the reference listing line by line.
