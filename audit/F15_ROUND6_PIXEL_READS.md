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
