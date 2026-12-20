# F15 Round 6 - native-raster pixel reads (2026-11-16)

Authority for BASIC text: the 300-dpi native raster `work3000/native/pgN.jpeg`.
OCR / PDF text layers are used only to locate rows and as a second witness.
Every read below comes from a crop of the native raster at 6x-9x. Where two
crops disagree, the disagreement is recorded rather than silently resolved.

## 1. Printed 650 - graffiti strings (page 3, col L)

Crops: `open/lines2/L650_graffiti.png` (composite), `open/lines2/P650_punct0.png`,
`open/lines2/P650_punct1.png` (8x punctuation).

* Branch for room 6: `GRAFFITI: WATCH OUT FOR LIVE ONES`
* Branch for room 53: `GRAFFITI: DO YOU HAVE A SPLIT PERSONALITY?`
* Punctuation settled at 8x in BOTH branches: the character after `GRAFFITI` is a
  colon (two vertically stacked dots), not an exclamation mark and not a quote.
* `P650_punct1.png` raw read: `ONES":GOTO500ELSEIFA=53PRINT"GRAFFITI: DO YOU`
  - the `:` before `ELSE` and the `:` after `PRINT"GRAFFITI` are both single
    stacked-dot colons.
* Disagreement retained: the lower-resolution composite reads the room-6 branch
  as `WATI OUT FOR LIVE ONES`; the 8x reads give `WATCH`. `WATCH` is recorded as
  the read; the low-res form is kept here as the weaker witness.
* Left-hand portion of printed 650 (the `IF` chain ahead of the two `PRINT`s)
  was NOT read at high magnification in this round - it remains OCR-locator only.

**Port consequence (applied):** `floors/floor_9.py` now returns
`GRAFFITI: WATCH OUT FOR LIVE ONES` for `GRAFFITI ON WALL` in room 6 (it
previously returned the quoted fragment `'WATCH OUT FOR LIVE ONES'`), and
`floors/floor_3.py` now returns `GRAFFITI: DO YOU HAVE A SPLIT PERSONALITY?`
(it previously wrapped the source string in invented prose, "The graffiti is a
child's scrawl: 'THE STEEL DOOR ONLY OPENS FOR THE ...'").

## 2. Printed 710 - sprinkler (page 3, col R, rows 8-11)

Crops: `open/lines2/L710_sprinkler.png`, `open/lines2/L710_r9.png`,
`open/lines2/L710_r10.png`, `open/lines2/L710_r11.png`.

Row reads, verbatim:

* row 8 (8x): `710 IFA=42IFFR=0PRINT"SPRINKLER TURNED ON, FIRE OUT,`
* row 9 (8x): `BUT YOUR CLOTHES ARE VERY WET."` (trailing quote not resolved
  at the crop edge in the standalone crop - the composite shows the same row
  ending in a double quote)
* row 10 (8x): `YOU TAKE THEM OFF, YOU ARE NOW NAKED,CHR$=1:A$(57)="WET CLOTHES"`
* row 11: unread in this round (crop exists, read still outstanding)

Established: the sprinkler branch is gated on `IF A=42 IF FR=0`; the printed
text is `SPRINKLER TURNED ON, FIRE OUT, BUT YOUR CLOTHES ARE VERY WET. YOU
TAKE THEM OFF, YOU ARE NOW NAKED,`; and the line sets `A$(57)="WET CLOTHES"`.
The exact placement of the closing quote between `NAKED,` and `CHR$=1` is NOT
resolved by the crops so far and is recorded as such.

## 3. Printed 616 - floor-3 steel door (page 3, col L, rows 31-36)

Crops: `open/lines2/L616_r31.png` ... `L616_r36.png`, `open/lines2/Z616_gategate.png` (9x).

Row reads, verbatim:

* row 31 (8x): `616 IF$="OOR"IFA=55IFSD=1ORJK=1THENA=57:GOTO30ELSEPRINT"IT'S`
* row 32: `TUCK! YOU'RE NOT STRONG`
* row 33 (8x): `ENOUGH TO OPEN IT!":GOTO5000`
* 9x gate crop: `IFE$="OR"IFA=55IFSD=1ORJK=1THENA=57`

Unresolved disagreements (NOT silently reconciled):

* the noun test reads `$="OOR"` in the 8x row crop and `E$="OR"` in the 9x crop;
* the flag test reads `OR JK=1` in both crops, while the OCR text layer gives
  `OR K=1`;
* row 31 ends `PRINT"IT'S` and row 32 begins `TUCK!`. The message is
  "IT'S STUCK! YOU'RE NOT STRONG ENOUGH TO OPEN IT!" only if the `S` of `STUCK`
  sits on the previous row (crop-edge truncation) or at the start of row 32
  (crop truncation). The crops do not settle it; the OCR locator witness reads
  `IT'S STUCK! YOU'RE NOT STRONG ENOUGH TO OPEN IT`.

Established regardless of those glyph-level disagreements: the door is at room
55, opens to room 57 (`A=57: GOTO 30`), and the refusal text is
`IT'S STUCK! YOU'RE NOT STRONG ENOUGH TO OPEN IT!` followed by `GOTO 5000`.

## 4. Printed 461 - floor-9 cabinet GET (page 2, col R, rows 24-26)

Crops: `open/lines2/L461_r24.png`, `L461_r25.png`, `L461_r26.png`.

* row 24 (8x): `461 IF$="GHT"ORE$="APE"IFA=10IFC1=0THENPRINT"CABINET IS LOCKED"`
* row 25 (8x, raw): `<GOTO0G0ELSEIFE$="GHT"ANDCF=0THENJ=56:A$(J)="FLASHLIGHT":H$(J)=`
* row 26 (8x, raw): `A$(J):A(J)=10:CF=1ELSEIF$="APE"ANDCT=0THENJ=57:A$(J)="ELECTRIC`

Established: a GET whose noun ends in `GHT` (light) or `APE` (tape) at room 10
with the cabinet flag `C1=0` prints `CABINET IS LOCKED`; otherwise it hands over
`FLASHLIGHT` (`J=56`) or `ELECTRIC ...` (`J=57`, truncated at the crop edge -
the trailing characters are not resolved).
The exact `GOTO` target after `CABINET IS LOCKED` is not resolved by the crops.

## 5. Printed 696 - READ BOOK (page 3, col L)

Crop: `open/lines2/L696_readbook.png`.

`696 IFE$="OOK"IFI(38)=1ORI(52)=1THENR=1:GOTO4900`

Established: the book-read flag `R` is set when `I(38)=1` OR `I(52)=1` - the
condition is a disjunction. The OCR locator witness recorded only `I(38)=1`,
which would make it a conjunction-free single test; the pixels show both
operands and the `OR`. Recorded as a source-confirmed refinement of the
round-4 locator note.

## 6. Printed 800 / 805 / 810 - descent block (page 3, col R, rows 15-19)

Crops: `open/lines2/Z800_balloon.png`, `open/lines2/Z800_then7100.png` (9x),
`open/lines2/T800_line.png`, `open/lines2/T810_line.png` (7x).

9x raw read: `IF:←600RA=610RA=64THEN7100ELSEIFA=340RA=36IFTI(25)=1ANDB0=2TH`

Established so far: `IF A=60 OR A=61 OR A=64 THEN 7100 ELSE IF A=34 OR A=36 IF
I(25)=1 AND B0=2 TH...` - the descent targets are room 7100 (from 60/61/64) and
the balloon branch is gated on `I(25)=1 AND B0=2`. Printed 810 reads `GOTO 730`
(text-layer witness only, pixel read outstanding).

**This item remains OPEN.** The balloon message body, the 805 row and the
7100/7200/7300 texts still need high-magnification pixel reads.

## 7. Printed 985 / 990 - plant water / play flute (page 4, col L)

Crops: `open/lines2/T985_line.png`, `T985_tail.png`, `T990_line.png`, `T990_tail.png`.

Heads read earlier: `985 ... PRINT"PLANT GR...` and `990 ... PRINT"IN...`.
The gates are confirmed (`985`: `IF A=59 IF E$="TER" IF I(57)=1`;
`990`: `IF A=61 IF I(50)=1 IF R1=0`). The message bodies are still cropped.

**This item remains OPEN.**

## Open items after round 6

| queue item | state |
|---|---|
| Q1 floor-3 steel door / graffiti | graffiti closed; 616 glyph disagreements recorded; 600-615 unverified |
| Q2 GET region | 461 read; 465/474 read in round 5 |
| Q3 plant water / play flute | heads only - message bodies still cropped |
| Q4 descent 800-810 | head read; balloon body, 805, 7100/7200/7300 outstanding |
| Q5 READ BOOK flag | closed (696 read, OR-condition recorded) |
| Q6 KNIT gate | resolved in round 5 |

## 8. Queue closure (2026-12-20) - OPEN_REGION_QUEUE.json Q1-Q6

Re-checked each of the six Nov-15 queue items against later audit docs/commits,
then did fresh vision reads of the native-raster crops in
`/home/chris/projects/kidnap-decoder/open/lines2/` where anything was still open.

* **Q1 (floor 3 steel door / graffiti / FR stairs)** - CLOSED. Graffiti closed in
  round 6; 600-618 read 2026-12-10 (`FLOOR89_FINDINGS_2026-12-06.md:230-244`).
  Re-read `Z616_gategate.png` / `L616_oor.png` at 9x:
  `IFE$="OOR"IFA=55IFSD=1ORJK=1THENA=57:GOTO30` - the noun token is 3 letters
  `OOR` and the flag is `JK=1` (not `K=1`). Row 31 ends `PRINT"IT'S`, row 32
  reads `TUCK! YOU'RE NOT STRONG`; the leading `S` of `STUCK` falls on the row
  boundary and is not present in any raster crop (OCR witness reads `STUCK`).
  Residual glyph caveat recorded, not guessed. FR stairs refusal already removed
  (`49b27c0`; printed 612 has no FR test).
* **Q2 (GET region 465/474/461)** - CLOSED. 465 and 474 in
  `F15_SOURCE_LINES.json:119,156`; 461/462 resolved 2026-12-10
  (`FLOOR89_FINDINGS_2026-12-06.md:166`, commit `19c4678`). 474 colon vs
  semicolon disagreement between round-5 crop and JSON retained.
* **Q3 (plant water 985 / play flute 990)** - CLOSED. Round 7 fixed the crop to
  full page width and read both messages; port texts match
  (`floors/floor_2.py:440,466`). Round-7 `PLANT GRANS` vs later `PLANT GROWS`
  glyph disagreement retained.
* **Q4 (descent 800-810)** - CLOSED. Fresh read of `L800_jump.png` (composite)
  gives the full 800 line: `IF A=60 OR A=61 OR A=64 THEN 7100 ELSE IF A=34 OR
  A=36 IF I(25)=1 AND B0=2 THEN PRINT"BALLOON CARRIES YOU DOWN ONE FLOOR":A=43:
  GOTO8000 ELSE 7100` - the tail is `ELSE 7100`, NOT `ELSE 805`; the 2026-12-10
  doubt is resolved. 805 = `... ELSE PRINT"UMBRELLA WASN'T OPEN!":GOTO7100`
  (same composite), 810 = `GOTO730` (`T810_line.png`). `L7100_target.png` reads:
  `7100 PRINT"YOU NOW LOOK LIKE A PANCAKE!"`,
  `7200 PRINT"YOU SEEM TO HAVE GOTTEN YOURSELF KILLED!"`,
  `7300 PRINT:PRINT"TO TRY AGAIN YOU'LL HAVE TO START` / `OVER FROM THE 9TH FLOOR,"`.
  The 7300 terminator reads comma in this crop while earlier audit/port use a
  period; disagreement recorded.
* **Q5 (696 READ BOOK / BR)** - CLOSED in round 6: `IFE$="OOK"IFI(38)=1ORI(52)=1THENR=1:GOTO4900`.
* **Q6 (970 KNIT gate)** - CLOSED in round 5: `IF FR=1 ... IF E$="HES"`.

### Port discrepancies reported (NOT changed in this commit)

1. `floors/floor_6.py:692-699` (`_jump`): printed 800 routes **A=60/61/64** and
   **A=34/36 without the tied balloon** to 7100 "YOU NOW LOOK LIKE A PANCAKE!"
   (death). The port returns `"There's nothing to jump from here."` for
   non-ledge rooms and never maps A=60/61/64 to 7100.
2. `floors/floor_3.py:452-456` / `462-464`: printed 616 is in the GO/ENTER
   handler (`A=55, SD=1 OR JK=1 -> A=57`). The port tests `JK` in OPEN and
   requires OPEN first, so `GO DOOR` while Hyde returns `"The steel door is
   closed."` instead of opening to room 57.
3. `7300` closing punctuation: `L7100_target.png` reads `FLOOR,"` (comma);
   port uses a period at `floors/floor_4.py:497`, `floors/floor_6.py:925`,
   `floors/floor_8.py:174`, `floors/floor_9.py:1073`.
