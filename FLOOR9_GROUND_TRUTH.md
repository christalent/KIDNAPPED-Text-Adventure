# FLOOR 9 GROUND TRUTH — from the scanned source, not from the OCR layer

STATUS: reconciled 2026-12-20 against the current port (`floors/floor_9.py`,
`tests/`) and the raster-derived audit material. Originally pixel-verified
2026-11-03 by direct reads of 300-500dpi crops of `KIDNAPPED_Original.pdf`.

**Floor 9 is global rooms 1-11 only.** Rooms 13-17 belong to floor 8 and
rooms 18-25 belong to floor 7. Room 12 ("ON A VERY NARROW LEDGE.") is a
verb-only special room, not part of the floor table.

## Why this document exists

The PDF's embedded text layer (pdftotext) is OCR-damaged in a SPECIFIC, systematic
way: the digit **4 is rendered as 1**. Every hand-parsed map we inherited was built
from that damaged layer, so all of them carry the corruption.

Proof (OCR text layer vs. actual pixels):

| listing line | OCR text layer | actual pixels |
|---|---|---|
| 23 | `W=11` | `W=14` |
| 25 | `E=11` | `E=14` |
| 28 | `E=21` | `E=24` |

Worse: `SPEC.md`'s "Correct Floor 9 Room Layout" is NOT a correction. Someone
hand-patched the corrupted `11`s into reciprocal-looking pairs (giving room 13 an
invented `E=14`, room 15 an invented `W=11`) so the bad numbers would LOOK
symmetric. That is where the mapping work went in circles for months.

## Room-number to line-number mapping

Listing line 10 is:

    IF A=66 THEN 600 ELSE IF DT=1 THEN 320 ELSE ON A GOTO 11,12,13,...,75

`A` is the player's room number; `ON A GOTO` dispatches to the room's description
line. The destinations run 11..75 for A=1..65, so:

    **listing line = room number + 10**

The direction values (N=/E=/S=/W=/U=/D=) are ROOM NUMBERS, not line numbers.
Verified independently: 17 of 18 edges close perfectly as a symmetric pair set
under this mapping (1<->4, 1<->2, 1<->8, 1<->7, 2<->3, 4<->5, 4<->6, 8<->9,
8<->10, 13<->14, 13<->16, 14<->15, 16<->17, 19<->18, 20<->18, 21<->18).

Floor membership is NOT encoded in the description lines. It comes from the
pixel-read floor boundaries in `FLOOR9_AUDIT_2026-11-03.md:31-41`:

- floor 9 = rooms 1-11 (arrival room 1)
- floor 8 = rooms 13-17 (arrival room 13)
- floor 7 = rooms 18-25 (arrival room 18)

The older table below carried rooms 12-21 as floor-9 rows; those rows past 11
are the OCR/floor-boundary errors corrected in the 2026-11-03 audit.

## Floor 9 room table — PIXEL-VERIFIED (rooms 1-11)

Rooms 1-11 (listing lines 11-21). Description text is often a variable (J$ / N$)
whose literal value is set elsewhere.

| room | line | description | N | E | S | W | U | D |
|---|---|---|---|---|---|---|---|---|
| 1 | 11 | `J$` | 2 | 8 | 7 | 4 | | |
| 2 | 12 | `N$` | 3 | | 1 | | | |
| 3 | 13 | "IN A CLOSET." | | | 2 | | | |
| 4 | 14 | `J$` | 5 | 1 | 6 | | | |
| 5 | 15 | `N$` | | | 4 | | | |
| 6 | 16 | "IN A RESTROOM." | 4 | | | | | |
| 7 | 17 | `N$` | 1 | | | | | |
| 8 | 18 | `J$` | 9 | | 10 | 1 | | |
| 9 | 19 | "IN AN ELEVATOR." | | | 8 | | | |
| 10 | 20 | "IN A MAINTENANCE ROOM." | 8 | | | | | |
| 11 | 21 | "IN A CRAWLSPACE ON TOP OF THE ELEVATOR." | | | | | | 9 |

Room 12 (listing line 22) = `PRINT"ON A VERY NARROW LEDGE.":GOTO350` — no
direction assignments and no items (`FLOOR9_AUDIT_2026-11-03.md:45`); it is not
drawn on Francis's 11-box floor-9 map panel (`FLOOR9_AUDIT_2026-11-03.md:145,158-161`)
and is visited by neither walkthrough. Excluded from the floor table
(`floors/floor_9.py:54-55`, `tests/test_floor9_map.py:84-91`,
`tests/test_floor9_fixes.py:106-121`).

Rooms 13-17 are floor 8 (`tests/authoritative_tables.py:113-144`); rooms 18-25
are floor 7 (`tests/authoritative_tables.py:254-303`, including room 18's
pixel-read `W=20 N=19 E=24 S=21`).

## Floor 9 items — PIXEL-VERIFIED (listing lines 2000-2010)

Sign convention CONFIRMED by the magazine's own marginal note on page 4:
*"A negative number indicates an item cannot be [taken]"*. So number = room
location, sign = takeable (positive) / fixed scenery (negative).

    PAPER NOTE, 2              ROOM 2   takeable
    DESK, -2                   ROOM 2   fixed
    CHAIR, 2                   ROOM 2   takeable
    LONG BROOM, 3              ROOM 3   takeable
    TV SET, -5                 ROOM 5   fixed
    CLOCK, -5                  ROOM 5   fixed
    GRAFFITI ON WALL, -6       ROOM 6   fixed
    OPEN WINDOW, -7            ROOM 7   fixed
    TRAP DOOR IN CEILING, -9   ROOM 9   fixed
    DOWN BUTTON, -9            ROOM 9   fixed
    CABINET, -10               ROOM 10  fixed
    ENDS OF 2 'LIVE' WIRES, -11 ROOM 11 fixed
    AQUARIUM, -14              ROOM 14  fixed  (floor 8)
    ROPE, 15                   ROOM 15  takeable (floor 8)
    SLEEPING PILL, 16          ROOM 16  takeable (floor 8)
    OPEN WINDOW, -17           ROOM 17  fixed  (floor 8)
    DESK, -17                  ROOM 17  fixed  (floor 8)
    KEY MAKING MACHINE, -19    ROOM 19  fixed  (floor 7)
    SUPER GLUE, 20             ROOM 20  takeable (floor 7)
    WOODEN STAIR STEP, 20      ROOM 20  takeable (floor 7)

Also confirmed from the listing's own handlers (not DATA): room 7's window has a
"SMALL LEDGE" outside with a "SINGLE KEY ON A KEY CHAIN" on it.

## Open questions — reconciled 2026-12-20

1. **Room 12 "ON A VERY NARROW LEDGE." lists NO exits at all. — RESOLVED.**
   Listing line 22 is `PRINT"ON A VERY NARROW LEDGE.":GOTO350` with no direction
   assignments and no items (`FLOOR9_AUDIT_2026-11-03.md:45`). The floor-9 map
   panel has exactly 11 boxes and does not draw room 12
   (`FLOOR9_AUDIT_2026-11-03.md:145,158-161`); neither walkthrough enters it
   (`FLOOR9_AUDIT_2026-11-03.md:48-51`). The only ledge-trap handler in the
   source is printed 610 `IF E$="DGE" IF A=7 THEN PRINT"LEDGE BREAKS!":GOTO7200`
   (`audit/F15_SOURCE_LINES.json:231`), which is keyed to **room 7**, not 12,
   and is ported that way (`floors/floor_9.py:622-623`). Conclusion: room 12 is
   a verb-only/special room with no directional exits; the port deliberately
   omits it (`floors/floor_9.py:54-55`) and tests pin its absence
   (`tests/test_floor9_map.py:84-91`, `tests/test_floor9_fixes.py:106-121`).
   The old invented room-3 `U=4` / room-4 `D=3` links are gone
   (`floors/floor_9.py:99-116`; `tests/test_floor9_fixes.py:86-94`).

2. **Room 18 has E=24 and S=21, crossing the suspected floor-9 boundary. — WRONG
   PREMISE / RESOLVED.** Room 18 is not on floor 9; it is the arrival room of
   floor 7. The pixel-read floor table places floor 9 = rooms 1-11, floor 8 =
   rooms 13-17, floor 7 = rooms 18-25
   (`FLOOR9_AUDIT_2026-11-03.md:33-35`). Room 18's pixel exits are
   `W=20 N=19 E=24 S=21` (`audit/FLOOR7_2026-11-05.md:50,69`,
   `audit/ROOM_TABLE_VERIFIED.md:63`), carried in the authoritative floor-7
   table (`tests/authoritative_tables.py:254-260`). Floor 9 is declared as
   global rooms 1-11 only (`floors/floor_9.py:12`) and tests require exactly
   rooms 1..11 and forbid 12-17 (`tests/test_floor9_map.py:48,84-91`;
   `tests/test_floor9_fixes.py:106-121`).

3. **Item DATA continues past line 2030. — RESOLVED; the FLASHLIGHT/TAPE
   premise is WRONG.** The DATA table ends at line 2040; there are no lines
   2050/2060 (`audit/DATA_AND_SUBROUTINES_VERIFIED.md:16-18`). It holds 55
   items across rows 2000-2040, and the READ loop is pixel-verified as
   `FOR A=1 TO 55` (`audit/DATA_AND_SUBROUTINES_VERIFIED.md:22-27`;
   `audit/DATA_ITEM_INVENTORY.md:7-19`). FLASHLIGHT and ELECTRIC TAPE are NOT
   in DATA at all — printed 461 creates them at run time in room 10's cabinet
   (`audit/OCR_LISTING_LOCATOR.md:148-149`;
   `audit/F15_ROUND6_PIXEL_READS.md:84-89`;
   `FLOOR89_FINDINGS_2026-12-06.md:166`): `J=56` -> `A$(56)="FLASHLIGHT"`,
   `J=57` -> `A$(57)="ELECTRIC TAPE"`, `A(...)=10`, with one-shot flags CF/CT.
   The port models them as room-10 cabinet contents
   (`floors/floor_9.py:74,175`; `tests/test_floor9_fixes.py:198-202`). The
   `A$(58)` array has 58 slots because runtime items (DOLLAR slot 56, KEY slot
   58, etc.) use slots beyond the 55 DATA entries — that is not a truncated
   DATA row.

4. **The literal text behind `J$` and `N$` room descriptions. — RESOLVED.**
   `J$ = "IN A HALLWAY."` and `N$ = "IN AN OFFICE."`, initialised at listing
   line 220 (`FLOOR9_AUDIT_2026-11-03.md:33,73`). The same mechanism and texts
   are recorded in the floor-7 and floors-1-5 audits
   (`audit/FLOOR7_2026-11-05.md:60-61,164`;
   `audit/FLOORS_1_5_GROUND_TRUTH.md:56-57`). The port's room names match:
   1/4/8 = "IN A HALLWAY", 2/5/7 = "IN AN OFFICE"
   (`floors/floor_9.py:15-22,81,109,136,150`).

## What was known-wrong in the port — reconciled 2026-12-20

All of the following were corrected in the current `floors/floor_9.py`; the
old bullets described the pre-audit port.

- **"rooms 11-15 form an invented 4-cycle (11->13->14->15->11)" — FIXED/STALE.**
  Current floor 9 owns only rooms 1-11 (`floors/floor_9.py:12,79-190`);
  authoritative tables place 13-15 on floor 8 (`tests/authoritative_tables.py:118-144`,
  rooms 13-15). `tests/test_floor9_map.py:48,84-91` enforces no rooms 12-17 on
  floor 9.
- **"invented vertical links (room 3 U=4, room 4 D=3)" — FIXED.** Room 3 is
  `{"S": 2}` (`floors/floor_9.py:105`) and room 4 is `{"N": 5, "E": 1, "S": 6}`
  (`floors/floor_9.py:114`); `tests/test_floor9_fixes.py:86-94` asserts no
  U on 3, no D on 4, no U on 10.
- **"rooms 18-20 dropped entirely from the port" — WRONG PREMISE / FIXED.**
  18-20 are floor 7, not floor 9 (`tests/authoritative_tables.py:254-272`;
  `FLOOR9_AUDIT_2026-11-03.md:34-35`). Floor 9 correctly excludes them, and
  the floor-7 module is compared against that authoritative table
  (`tests/test_all_floors_map.py:57-61,231-277`).
- **"room 7 and room 10 have no items" — FIXED.** Room 7 has OPEN WINDOW and
  KEY ON KEY CHAIN (`floors/floor_9.py:143`);
  room 10 has CABINET, FLASHLIGHT, ELECTRIC TAPE (`floors/floor_9.py:175`).
  Tests pin the cabinet/key behaviour (`tests/test_floor9_fixes.py:139-147,163-203`).
- **"room 15 = ROPE vs source ROPE,15; room 16 = SMALL KEY vs SLEEPING PILL,16"
  — WRONG FLOOR ATTRIBUTION.** Both are floor 8: 15 = ROPE, 16 = SLEEPING PILL
  (`tests/authoritative_tables.py:129-138`; `FLOOR9_AUDIT_2026-11-03.md:34`).
  Floor 9 has neither room.
- **"README's 72 rooms vs the original's 65 is 7 invented rooms" — FIXED.**
  `README.md:8` says "65 rooms across 9 floors"; `README.md:47-51` explains
  64 map rooms plus the verb-only room 12. `tests/test_source_corrections.py:56-62`
  guards against "Total: 72 rooms" returning and requires "65 rooms".
- **"tests/test_all_floors_map.py compares the port against SOURCE_PAIRS pulled
  from the same suspect table -> circular" — FIXED.** The test now compares each
  floor against `tests/authoritative_tables.py` (`tests/test_all_floors_map.py:14-15,57-61,231-277`).
  `UNAUDITED_FLOORS` is empty (`tests/authoritative_tables.py:244`), so floors
  1-5 are validated too, loaded straight from
  `audit/floors_1_5_verified.json` (`tests/authoritative_tables.py:306-336`).
