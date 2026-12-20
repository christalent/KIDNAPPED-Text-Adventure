# Disputed punctuation reads - native-raster resolution (2026-12-20)

Authority: the native 300-dpi page raster `~/projects/kidnap-decoder/work3000/native/pgN.jpeg`
(the same pixels embedded in `KIDNAPPED_Original.pdf`; page 5 is 2422x3342 px).
All coordinates below are pixel coordinates in those rasters; the crop/page copies in
`open/lines2/` were used only to locate the rows. Threshold for glyph bitmaps: mid-grey
(128) unless stated. README/INDEX rule applies: OCR text layers are a second witness,
never authority.

No code values changed: all three reads confirm what the port already emits, and the
previously recorded "comma" / "semicolon" / "OK! + space" readings do not survive the
native pixels. Evidence is recorded here so the disputes can be closed.

---

## (a) Line 7300 closing terminator - **period confirmed** (port already correct)

Text: `PRINT"TO TRY AGAIN YOU'LL HAVE TO START OVER FROM THE 9TH FLOOR."`
(wrapped: `7300 ... START` on page 5 right column y84.7-92.9 pt, continuation
`OVER FROM THE 9TH FLOOR<glyph>"` at x321.6-396.4 pt, y95.3-103.8 pt).

Raster crop: pg5 x1500-1671, y393-437 (`work3000/native/pg5.jpeg`).

The disputed glyph after `FLOOR`:

| glyph | px bbox | w | h | bottom vs baseline | shape |
|---|---|---|---|---|---|
| after `FLOOR` | x1626-1632, y412-423 | 7 | 12 | bottom y423 = letter baseline (FLOOR ends y423) | diamond, widest rows 416-419, tapers above and below; no tail |
| known **period** (`POISONS YOU."`, same page, y178.9-187.3 pt) | x1502-1508, y762-772 | 7 | 11 (11-13 w/ anti-alias) | bottom y772-773 = letter baseline (YOU ends y772) | diamond, symmetric, flush baseline |
| known **comma** (`GRIZZLY DEATH,`, same page, y43.2-51.4 pt) | x1827-1834, y195-209 | 8 | 15 | letters end y206; comma reaches y209-210 = 3-4 px **below** baseline | diamond upper body plus left-sweeping descending tail rows 203-210 |

The 7300 glyph's height (12 px), width (7 px) and baseline alignment match the period
exactly and lack the comma's descending tail and extra 3-4 px of height. The PDF OCR
text layer also reads `OVER FR!J1 TI£ 9TH FUm."` (period).

Only one occurrence of this sentence exists in the PDF: all 5 pages' text layers and
`open/ocr_listing_lines.txt` were searched; line 7300 on page 5 is the only hit (other
deaths `GOTO 7200` then fall into 7300, they do not restate the sentence).

**Conclusion:** `TO TRY AGAIN YOU'LL HAVE TO START OVER FROM THE 9TH FLOOR.` The
comma in `open/lines2/L7100_target.png` (recorded in `F15_ROUND6_PIXEL_READS.md:169-174`
and `OPEN_REGION_QUEUE.json`) is a misread of this diamond glyph. Port strings at
`floors/floor_4.py:497`, `floors/floor_6.py:925`, `floors/floor_8.py:174`,
`floors/floor_9.py:1073` stay as a period.

---

## (b) Line 474 book-title terminator - **colon confirmed** (port already correct)

Text: `IF E$="OOK" PRINT"TITLE OF BOOK: HOW TO ";:IF A=17/47 THEN PRINT...`
Page 2 right column, printed 474 row at y2580-2607 px (x293-534 pt).

Raster crop: pg2 x1682-2000, y2578-2612 (`work3000/native/pg2.jpeg`).

The glyph immediately after `BOOK` (x1749-1755):

| glyph | upper mark | lower mark | lower bottom vs baseline | shape |
|---|---|---|---|---|
| after `BOOK` | x1749-1755, y2581-2591 (7x11) | x1749-1755, y2596-2607 (7x12) | y2607 = letter baseline (BOOK letters y2581-2607) | symmetric diamond, no tail |
| known **colon** (same row, after closing quote, x1920-1927) | x1920-1927, y2582-2592 | x1920-1926, y2597-2607 (7x11) | y2607 = baseline | symmetric diamond |
| known **semicolon** (same row, after closing quote, x1905-1911) | x1905-1911, y2581-2591 | x1905-1911, y2596-2610 (7x15) | y2610 = 3 px **below** baseline | left-sweeping tail rows 2608-2611 |

The `BOOK` glyph's lower mark is 7x12, ends flush at the baseline y2607 and has no
descending tail: it matches the colon (7x11, flush) and not the semicolon (7x15, tail
to y2610). The OCR text layer reads `TITlf IF BOO{: 101 TO` (colon).

**Conclusion:** `TITLE OF BOOK: HOW TO ` (colon). Port strings at
`floors/floor_1.py:446` (`...WALK A TIGHTROPE`) and `floors/floor_4.py:477` (`...SWIM`)
already use the colon. Their stale "terminator still disputed" comments were updated.

---

## (c) Line 480 `OK!` trailing space - **no trailing space in source** (port correct)

Text: `480 PRINT"OK!";:FOR ...` - page 2 right column, row y2668-2693 px
(body starts px 1287 = x309.1 pt).

Raster crop: pg2 x1280-1700, y2664-2698 (`work3000/native/pg2.jpeg`). Column
segments (threshold 128/220):

```
"PRINT"  x1287-1365   (5 cells: 79 px -> ~16.1 px/cell)
open "   x1368-1379
"OK"     x1382-1412   (2 cells, 31 px)
"!"      x1418-1422   (narrow stroke in cell 1416-1431)
close "  x1430-1442   (two marks at 1430-1435, 1437-1442)
";"      x1448-1456
"F"      x1459-1474
```

Cell grid (pitch 16.1 px from body start 1287.5): PRINT = cells 0-4, open quote cell 5
(1368), O cell 6 (1384), K cell 7 (1400), `!` cell 8 (1416), closing quote cell 9
(1430), semicolon cell 10 (1448). The closing quote begins in the very next cell after
`!`; a space cell between `!` and `"` would put the closing quote at ~1446 and the
semicolon at ~1464, shifting them 16 px right of what the pixels show.

**Conclusion:** the source prints `"OK!"` with **no** trailing space. The earlier
`PRINT"OK! ";:...` form in `audit/F15_SOURCE_LINES.json` and
`audit/verbatim_coverage_audit.py` came from the OCR text layer, not the pixels.
Port returns exactly `"OK!"` (`floor_1.py:314`, `floor_2.py:314`, `floor_3.py:324`,
`floor_4.py:354`, `floor_5.py:355`, `floor_6.py:746/755/770`, `floor_7.py:308`,
`floor_8.py:458/492/515`, `floor_9.py:742`, `floors/carry.py` docstring) - keep it
without a trailing space. `audit/F15_SOURCE_LINES.json` 480 text corrected to
`PRINT"OK!";:...` (was `PRINT"OK! ";:...`).

---

## Result

| item | evidence | port action |
|---|---|---|
| 7300 terminator | period geometry (7x12, flush baseline, no tail); comma on same page is 8x15 with tail to y209 | none (already period) |
| 474 `BOOK:` vs `BOOK;` | colon geometry (7x12 flush) vs semicolon (7x15 tail to y2610) on same row | none (already colon); comments updated |
| 480 `OK! ` vs `OK!` | closing quote at cell 9 immediately after `!` cell 8; no 16 px space cell | none (already `"OK!"`); JSON corrected |

Regression tests: `tests/test_punct_resolution_2026_12_20.py`.
