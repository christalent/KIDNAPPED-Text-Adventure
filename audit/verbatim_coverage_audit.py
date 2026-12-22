#!/usr/bin/env python3
"""
Honest verbatim coverage audit for the KIDNAPPED remake.

Read-only against game code.  Source messages are ONLY clean, pixel-verified
entries curated from the audit documents in this repository:

  * audit/F15_SOURCE_LINES.json          (pixel transcriptions, high/medium)
  * audit/F15_ROUND5_PIXEL_READS.md
  * audit/F15_ROUND6_PIXEL_READS.md
  * audit/FLOOR6_VERBATIM.md
  * audit/FLOOR6_VAULT_2026-11-05.md
  * audit/FLOOR7_2026-11-05.md
  * audit/ROOM_TABLE_VERIFIED.md
  * audit/FLOORS_1_5_GROUND_TRUTH.md
  * audit/DATA_AND_SUBROUTINES_VERIFIED.md
  * audit/FLOOR9_AUDIT_2026-11-03.md / FLOOR9_GROUND_TRUTH.md
  * KIDNAPPED_SOURCE_CORRECTED.txt
  * FLOOR89_FINDINGS_2026-12-06.md (later pixel reads)

The PDF text layer (KIDNAPPED_OCR.txt) and the lattice decode (rows600.json)
are deliberately NOT read here: their characters are unreliable and caused the
previous audit to count OCR garbage as verbatim matches.  Item-name assignments
such as R$="CUP OF WATER" are not messages and are not counted.

Only real message literals are compared: PRINT strings, J$/N$ room text, and
fixed room descriptions.  Port strings are extracted from the AST of
floors/*.py plus kidnapped.py, floors/carry.py and floors/traps.py.
"""

import ast
import difflib
import glob
import os
import re
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "audit", "VERBATIM_COVERAGE_2026-12-20.md")

# ---------------------------------------------------------------------------
# Curated source messages.
# Tuple: (printed line, floor, text, evidence)
# floor is 1..9 or "shared" for engine-level text.
# Every entry is a PRINT literal or a room description (J$/N$/literal).
# ---------------------------------------------------------------------------
J_HALL = "IN A HALLWAY."
N_OFFICE = "IN AN OFFICE."

VERIFIED_MESSAGES = [
    # ---- Floor 9 room descriptions (lines 11-22) -------------------------
    (11, 9, J_HALL, "FLOOR9_AUDIT_2026-11-03.md:73 (J$ init, pixel)"),
    (12, 9, N_OFFICE, "FLOOR9_AUDIT_2026-11-03.md:73 (N$ init, pixel)"),
    (13, 9, "IN A CLOSET.", "FLOOR9_AUDIT_2026-11-03.md:79 (pixel)"),
    (14, 9, J_HALL, "FLOOR9_AUDIT_2026-11-03.md:80 (pixel)"),
    (15, 9, N_OFFICE, "FLOOR9_AUDIT_2026-11-03.md:81 (pixel)"),
    (16, 9, "IN A RESTROOM.", "FLOOR9_AUDIT_2026-11-03.md:82 (pixel)"),
    (17, 9, N_OFFICE, "FLOOR9_AUDIT_2026-11-03.md:83 (pixel)"),
    (18, 9, J_HALL, "FLOOR9_AUDIT_2026-11-03.md:84 (pixel)"),
    (19, 9, "IN AN ELEVATOR.", "FLOOR9_AUDIT_2026-11-03.md:85 (pixel)"),
    (20, 9, "IN A MAINTENANCE ROOM.", "FLOOR9_AUDIT_2026-11-03.md:86 (pixel)"),
    (21, 9, "IN A CRAWLSPACE ON TOP OF THE ELEVATOR.", "FLOOR9_AUDIT_2026-11-03.md:87 (pixel)"),
    (22, 9, "ON A VERY NARROW LEDGE.", "FLOOR9_AUDIT_2026-11-03.md:45 (pixel; special room)"),

    # ---- Floor 8 room descriptions (lines 23-27) -------------------------
    # Authoritative names from tests/authoritative_tables.py (floor-8/9 pixel
    # audit).  No literal periods are recorded there, so none are invented.
    (23, 8, "IN A HALLWAY", "tests/authoritative_tables.py:118-123"),
    (24, 8, "IN A VISITOR'S LOUNGE.", "tests/authoritative_tables.py:124-131"),
    (25, 8, "IN A CLOSET", "tests/authoritative_tables.py:132-138"),
    (26, 8, "IN AN OFFICE", "tests/authoritative_tables.py:135-142"),
    (27, 8, "IN AN OFFICE", "tests/authoritative_tables.py:143-149"),

    # ---- Floor 7 room descriptions (lines 28-35) -------------------------
    (28, 7, J_HALL, "FLOOR7_2026-11-05.md:50 (pixel)"),
    (29, 7, N_OFFICE, "FLOOR7_2026-11-05.md:51 (pixel)"),
    (30, 7, "IN A TOOL CRIB.", "FLOOR7_2026-11-05.md:52 (pixel)"),
    (31, 7, J_HALL, "FLOOR7_2026-11-05.md:53 (pixel)"),
    (32, 7, N_OFFICE, "FLOOR7_2026-11-05.md:54 (pixel)"),
    (33, 7, "IN A SMALL STORAGE ROOM.", "FLOOR7_2026-11-05.md:55 (pixel)"),
    (34, 7, J_HALL, "FLOOR7_2026-11-05.md:56 (pixel)"),
    (35, 7, "IN A NARROW STAIRWAY.", "FLOOR7_2026-11-05.md:57 (pixel)"),

    # ---- Floor 6 room descriptions (lines 36-46) -------------------------
    (36, 6, J_HALL, "FLOOR6_VERBATIM.md:8 (pixel)"),
    (37, 6, N_OFFICE, "FLOOR6_VERBATIM.md:9 (pixel)"),
    (38, 6, "IN A CLOSET.", "FLOOR6_VERBATIM.md:10 (pixel)"),
    (39, 6, "IN A GAME ROOM.", "FLOOR6_VERBATIM.md:11 (pixel)"),
    (40, 6, N_OFFICE, "FLOOR6_VERBATIM.md:12 (pixel)"),
    (41, 6, J_HALL, "FLOOR6_VERBATIM.md:13 (pixel)"),
    (42, 6, "IN A STORE ROOM.", "FLOOR6_VERBATIM.md:14 (pixel)"),
    (43, 6, N_OFFICE, "FLOOR6_VERBATIM.md:15 (pixel)"),
    (44, 6, "ON A LARGE LEDGE BY WINDOW.", "FLOOR6_VERBATIM.md:16 (pixel)"),
    (45, 6, "IN THE VAULT.", "FLOOR6_VERBATIM.md:17 (pixel)"),
    (46, 6, "ON A LARGE LEDGE BY WINDOW.", "FLOOR6_VERBATIM.md:18 (pixel)"),

    # ---- Floor 5 room descriptions (lines 47-54) -------------------------
    (47, 5, N_OFFICE, "FLOORS_1_5_GROUND_TRUTH.md:26 / ROOM_TABLE_VERIFIED.md"),
    (48, 5, J_HALL, "FLOORS_1_5_GROUND_TRUTH.md:27"),
    (49, 5, N_OFFICE, "FLOORS_1_5_GROUND_TRUTH.md:28"),
    (50, 5, N_OFFICE, "FLOORS_1_5_GROUND_TRUTH.md:29"),
    (51, 5, J_HALL, "FLOORS_1_5_GROUND_TRUTH.md:30"),
    (52, 5, N_OFFICE, "FLOORS_1_5_GROUND_TRUTH.md:31"),
    (53, 5, J_HALL, "FLOORS_1_5_GROUND_TRUTH.md:32"),
    (54, 5, "IN A STAIRCASE.", "ROOM_TABLE_VERIFIED.md:36 (pixel)"),

    # ---- Floor 4 room descriptions (lines 55-61) -------------------------
    (55, 4, J_HALL, "FLOORS_1_5_GROUND_TRUTH.md:34"),
    (56, 4, N_OFFICE, "FLOORS_1_5_GROUND_TRUTH.md:35"),
    (57, 4, "IN A LIBRARY.", "ROOM_TABLE_VERIFIED.md:39 (pixel)"),
    (58, 4, "IN THE SWIM ROOM.", "ROOM_TABLE_VERIFIED.md:40 (pixel)"),
    (59, 4, "IN THE SWIM ROOM.", "ROOM_TABLE_VERIFIED.md:41 (pixel)"),
    (60, 4, "IN A LAUNDRY ROOM.", "ROOM_TABLE_VERIFIED.md:42 (pixel)"),
    (61, 4, "IN A DINING ROOM.", "ROOM_TABLE_VERIFIED.md:43 (pixel)"),

    # ---- Floor 3 room descriptions (lines 62-67) -------------------------
    (62, 3, J_HALL, "FLOORS_1_5_GROUND_TRUTH.md:41"),
    (63, 3, "IN A RESTROOM.", "ROOM_TABLE_VERIFIED.md:45 (pixel)"),
    (64, 3, J_HALL, "FLOORS_1_5_GROUND_TRUTH.md:43"),
    (65, 3, J_HALL, "FLOORS_1_5_GROUND_TRUTH.md:44"),
    (66, 3, "IN A LABORATORY.", "ROOM_TABLE_VERIFIED.md:48 (pixel)"),
    (67, 3, "IN A CHILD'S PLAYROOM.", "ROOM_TABLE_VERIFIED.md:49 (pixel)"),

    # ---- Floor 2 room descriptions (lines 68-71; 72 = GOTO54 alias) ------
    (68, 2, N_OFFICE, "FLOORS_1_5_GROUND_TRUTH.md:47"),
    (69, 2, "IN A LOUNGE.", "ROOM_TABLE_VERIFIED.md:51 (pixel)"),
    (70, 2, "IN A CRAWLWAY.", "ROOM_TABLE_VERIFIED.md:52 (pixel)"),
    (71, 2, "IN A CRAWLWAY.", "ROOM_TABLE_VERIFIED.md:53 (pixel)"),

    # ---- Floor 1 room descriptions (lines 73-75) -------------------------
    (73, 1, "IN A LOUNGE.", "ROOM_TABLE_VERIFIED.md:55 (pixel)"),
    (74, 1, J_HALL, "ROOM_TABLE_VERIFIED.md:56 (pixel)"),
    (75, 1, "IN THE ENTRANCE HALL.", "ROOM_TABLE_VERIFIED.md:57 (pixel)"),

    # ---- Floor 9 handlers -------------------------------------------------
    (320, 9, "POWER FAILURE! IT'S TOO DARK TO SEE!", "FLOOR89_FINDINGS_2026-12-06.md:215 (pixel)"),
    (461, 9, "CABINET IS LOCKED", "F15_ROUND6_PIXEL_READS.md:83 (pixel)"),
    (462, 9, "YOUR ARM IS TOO SHORT TO REACH IT.", "FLOOR89_FINDINGS_2026-12-06.md:166 (pixel 600dpi)"),
    (610, 9, "LEDGE BREAKS!", "F15_SOURCE_LINES.json:610 (pixel)"),
    (625, 9, "CABINET'S OPEN", "F15_SOURCE_LINES.json:625 (pixel)"),
    (650, 9, "GRAFFITI: WATCH OUT FOR LIVE ONES", "F15_ROUND6_PIXEL_READS.md:13 / F15_SOURCE_LINES.json:650 (pixel)"),
    (660, 9, 'NOTE SAYS: "IMPORTANT TV PROGRAM ON"', "F15_SOURCE_LINES.json:660 (pixel, CHR$(34))"),
    (680, 9, "BULLETIN: POWER WILL BE SHUT OFF AT MIDNIGHT", "F15_SOURCE_LINES.json:680 (pixel)"),
    (690, 9, "TIME: ", "F15_SOURCE_LINES.json:690 (pixel)"),
    (690, 9, "PAST MIDNIGHT", "F15_SOURCE_LINES.json:690 (pixel)"),
    (700, 9, "ELEVATOR GOES DOWN!", "F15_SOURCE_LINES.json:700 (pixel)"),
    (830, 9, "YOU'RE ELECTROCUTED!", "F15_SOURCE_LINES.json:830 (pixel)"),
    (830, 9, "WIRES FALL APART AGAIN", "F15_SOURCE_LINES.json:830 (pixel)"),
    (1050, 9, "3 HOURS PASS", "FLOOR89_FINDINGS_2026-12-06.md:109 (pixel)"),

    # ---- Floor 8 handlers -------------------------------------------------
    (540, 8, "YOU DROP PILL IN THE AQUARIUM", "F15_SOURCE_LINES.json:540 (pixel)"),
    # F15 JSON reads PINCHEN; the later 700-dpi pass (FLOOR89_FINDINGS:210)
    # records PINCHER and notes PINCHEN was the earlier misread.
    (545, 8, "PIRANHA DEVOURS DOBERMAN PINCHER THEN DIES OF OVEREATING",
     "FLOOR89_FINDINGS_2026-12-06.md:210 (pixel 700dpi); F15 JSON has PINCHEN"),
    (845, 8, "ROPE TIED TO DESK", "F15_SOURCE_LINES.json:845 (pixel)"),
    (1500, 8, "THERE IS A PATH EAST, BUT A VISCOUS, SNARLING DOBERMAN BLOCKS YOUR WAY.",
     "audit/F15_SOURCE_LINES.json:10 + pixel crop p4l_1500_1530.png (VISCOUS)"),
    (1505, 8, "AQUARIUM IS FULL OF PIRANHA FISH.", "F15_SOURCE_LINES.json:1505 (pixel)"),

    # ---- Floor 7 handlers -------------------------------------------------
    (600, 7, "STEP IS MISSING! YOU FELL DOWN THE STAIRS", "F15_SOURCE_LINES.json:600 (pixel)"),
    (930, 7, "STAIR'S FIXED", "F15_SOURCE_LINES.json:930 (pixel)"),
    (1510, 7, "THE STAIRCASE IS VERY ROTTEN AND ONE WOODEN STEP IS MISSING.",
     "F15_SOURCE_LINES.json:1510 (pixel)"),

    # ---- Floor 6 handlers -------------------------------------------------
    (670, 6, "SIGN: STRING COSTS $1.00", "F15_SOURCE_LINES.json:670 (pixel)"),
    (800, 6, "BALLOON CARRIES YOU DOWN ONE FLOOR", "F15_SOURCE_LINES.json:800 (pixel)"),
    (960, 6, "GUN HAD BLANKS! KIDNAPPER SHOOTS YOU!", "F15_SOURCE_LINES.json:960 (pixel)"),
    (960, 6, "GUN MISFIRES", "F15_SOURCE_LINES.json:960 (pixel)"),
    (467, 6, "YOU GET TOO CLOSE TO HIM, HE JUMPS UP AND STRANGLES YOU.",
     "DATA_AND_SUBROUTINES_VERIFIED.md:34-36 (pixel 500dpi)"),
    (467, 6, "KIDNAPPER SEES YOUR GUN AND FREEZES. YOU GRAB A DOLLAR",
     "DATA_AND_SUBROUTINES_VERIFIED.md:34-36 (pixel 500dpi)"),
    (1515, 6, "KIDNAPPER IS COUNTING MONEY. HE DOESN'T SEE YOU YET.",
     "F15_SOURCE_LINES.json:1515 + crop p4l_1500_1530.png (period)"),
    (1516, 6, "KIDNAPPER IS SCARED", "F15_SOURCE_LINES.json:1516 (pixel)"),

    # ---- Floor 5 handlers -------------------------------------------------
    (710, 5, "SPRINKLER TURNED ON, FIRE OUT, BUT YOUR CLOTHES ARE VERY WET. "
             "YOU TAKE THEM OFF, YOU ARE NOW NAKED,",
     "F15_ROUND6_PIXEL_READS.md:40-49 (pixel 8x; closing-quote placement unresolved)"),
    (970, 5, "YOU HAVE KNITTED A FINE SUIT AND ARE WEARING IT",
     "F15_SOURCE_LINES.json:970 + F15_ROUND5_PIXEL_READS.md:37 (pixel)"),
    (1520, 5, "THERE IS A PATH NORTH, BUT A RAGING FIRE BLOCKS YOUR WAY.",
     "F15_SOURCE_LINES.json:1520 (pixel)"),

    # ---- Floor 4 handlers -------------------------------------------------
    (720, 4, "CLICK", "F15_SOURCE_LINES.json:720 (pixel)"),
    (805, 4, "YOU FLOAT DOWN ONE FLOOR", "F15_SOURCE_LINES.json:805 (pixel)"),
    (805, 4, "UMBRELLA WASN'T OPEN!", "F15_SOURCE_LINES.json:805 (pixel)"),
    (975, 4, "YOU DON'T KNOW HOW TO SWIM!", "F15_SOURCE_LINES.json:975 (pixel)"),
    (1530, 4, "A LARGE SWIMMING POOL SPANS ACROSS THE ENTIRE ROOM, DIVIDING IT IN HALF. "
              "IT IS VERY DEEP AND IT IS EMPTY.",
     "F15_SOURCE_LINES.json:1530 (pixel)"),
    (1540, 4, "SWIMMING POOL IS FULL OF WATER.", "FLOOR89_FINDINGS_2026-12-06.md:270 (pixel)"),
    (474, 4, "SWIM", "F15_SOURCE_LINES.json:474 (pixel; book title branch A=47)"),

    # ---- Floor 3 handlers -------------------------------------------------
    (469, 3, "WHICH ONE?", "F15_SOURCE_LINES.json:469 (pixel)"),
    (616, 3, "IT'S STUCK! YOU'RE NOT STRONG ENOUGH TO OPEN IT!",
     "F15_SOURCE_LINES.json:616 / F15_ROUND6_PIXEL_READS.md:77 (pixel)"),
    (617, 3, "YOU SLIDE THROUGH HOLE IN FLOOR", "F15_SOURCE_LINES.json:617 (pixel)"),
    (650, 3, "GRAFFITI: DO YOU HAVE A SPLIT PERSONALITY?",
     "F15_ROUND6_PIXEL_READS.md:14 / F15_SOURCE_LINES.json:650 (pixel)"),
    (980, 3, "YOU'VE CHANGED BACK!", "F15_SOURCE_LINES.json:980 (pixel)"),
    (982, 3, "YOU'VE CHANGED INTO MR. HYDE! YOU ARE VERY STRONG!",
     "F15_SOURCE_LINES.json:982 (pixel)"),

    # ---- Floor 2 handlers -------------------------------------------------
    (985, 2, "PLANT GROWS TO CEILING", "F15_SOURCE_LINES.json:985 (pixel)"),
    (990, 2, "INDIAN ROPE RISES UP TO YOU", "F15_SOURCE_LINES.json:990 (pixel)"),

    # ---- Floor 1 handlers -------------------------------------------------
    (465, 1, "WE ALL KNOW PIANOS HAVE KEYS", "F15_SOURCE_LINES.json:465 (pixel)"),
    (474, 1, "TITLE OF BOOK: HOW TO ", "F15_SOURCE_LINES.json:474 (pixel)"),
    (474, 1, "WALK A TIGHTROPE", "F15_SOURCE_LINES.json:474 (pixel)"),
    (607, 1, "YOU DON'T KNOW HOW TO WALK A TIGHTROPE", "F15_SOURCE_LINES.json:607 (pixel)"),
    (993, 1, "LIBERACE YOU'RE NOT!", "F15_SOURCE_LINES.json:993 (pixel)"),
    (995, 1, "TIE THE OTHER END FIRST", "F15_SOURCE_LINES.json:995 (pixel)"),
    (995, 1, "HOOK ON ROPE CATCHES HOOK NEAR ENTRANCE AND STRETCHES TIGHT",
     "F15_SOURCE_LINES.json:995 (pixel)"),

    # ---- Shared / engine messages ----------------------------------------
    (390, "shared", "WHAT DO YOU WANT TO DO", "F15_SOURCE_LINES.json:390 (pixel)"),
    (392, "shared", "YOU CAN'T MOVE THAT WAY.", "F15_SOURCE_LINES.json:392 (pixel)"),
    (394, "shared", "YOU ARE CARRYING:", "F15_SOURCE_LINES.json:394 (pixel)"),
    (400, "shared", 'DON\'T KNOW WHAT "A$" MEANS.', "F15_SOURCE_LINES.json:400 (pixel; dynamic)"),
    (472, "shared", 'THERE\'S NO "D$" HERE.', "F15_SOURCE_LINES.json:472 (pixel; dynamic)"),
    (473, "shared", "BE REASONABLE NOW.  THAT'S IMPOSSIBLE.", "F15_SOURCE_LINES.json:473 (pixel)"),
    (480, "shared", "OK! ", "F15_SOURCE_LINES.json:480 (pixel)"),
    (530, "shared", "OK!", "F15_SOURCE_LINES.json:530 (pixel)"),
    (615, "shared", "THE DOOR'S LOCKED", "F15_SOURCE_LINES.json:615 (pixel)"),
    (620, "shared", "DOOR'S OPEN", "F15_SOURCE_LINES.json:620 (pixel)"),
    (620, "shared", "YOU NEED A KEY", "F15_SOURCE_LINES.json:620 (pixel)"),
    (730, "shared", "NOTHING HAPPENS", "F15_SOURCE_LINES.json:730 (pixel)"),
    (1000, "shared", "YOU CAN'T DO THAT NOW.", "F15_SOURCE_LINES.json:1000 (pixel)"),
    (7000, "shared", "YOU DIE A HORRIBLE AND GRIZZLY DEATH, YOUR BODY TORN TO SHREDS.",
     "FLOOR89_FINDINGS_2026-12-06.md:225 (pixel)"),
    (7100, "shared", "YOU NOW LOOK LIKE A PANCAKE!", "FLOOR89_FINDINGS_2026-12-06.md:226 (pixel)"),
    (7200, "shared", "YOU SEEM TO HAVE GOTTEN YOURSELF KILLED!",
     "FLOOR6_VAULT_2026-11-05.md:15 / KIDNAPPED_SOURCE_CORRECTED.txt:103"),
    (7300, "shared", "TO TRY AGAIN YOU'LL HAVE TO START OVER FROM THE 9TH FLOOR.",
     "FLOOR6_VAULT_2026-11-05.md:16 / KIDNAPPED_SOURCE_CORRECTED.txt:104"),
    (8000, "shared", "YOU MADE IT DOWN TO THE NEXT FLOOR BUT YOU DROP ANYTHING YOU WERE CARRYING.",
     "FLOOR6_VERBATIM.md:72 (pixel)"),
    (8000, "shared", "YOU FORGOT THE ANTIDOTE, FLUID POISONS YOU.",
     "FLOOR6_VERBATIM.md:71 (pixel)"),
]

# Sources that the previous audit used but that are deliberately excluded here.
EXCLUDED_SOURCES = [
    "KIDNAPPED_OCR.txt text layer (systematic 4->1, S/5, O/0 corruption; locator only).",
    "rows600.json lattice decode (OCR-derived; used to locate, not as message truth).",
    "OCR-only rows from F15_LISTING_VERIFIED.json with evidence='ocr' where wording is damaged (600 E$ tokens, 710 wording, 1000 etc. when unread).",
    "Dynamic/item-name assignments that are not PRINT messages: CUP OF WATER (468), LONG STRING (550), OPEN POPPIN'S UMBRELLA (630), LIT FLASHLIGHT (850), CRUDE KEY (900), INFLATED BALLOON WITH STRING (835), LARGE INFLATED BALLOON (950), END OF ROPE TIED TO STAKE (840).",
    "Line 618 chair text: RESOLVED 2026-12-22 from the original PDF as 'YOU STEP ON THE CHAIR AND JUST MANAGE TO REACH THE TRAP DOOR' / ELSE 'YOU CAN\'T REACH IT' (OCR's 'HAIR' was a line-wrap artifact). Port floor_9.py matches verbatim; not yet added to the scored source list.",
    "Line 375 intro text, 3000 'WHAT?', 6000 'OUT. YOU'VE MADE IT.' and 1017 'THE ELEVATOR ISN'T WORKING!' (RESOLVED 2026-12-22: not in the source - printed 700 has no ELSE; port now prints 730 'NOTHING HAPPENS'): no clean pixel transcription in the cited audit docs, so they are not scored.",
    "Line 630 OPEN umbrella prints nothing (GOSUB1100 updates the item only); the port's prose is not counted as source coverage.",
]


def norm(s):
    s = s.replace("\u2019", "'").replace("\u2018", "'")
    s = s.replace("\u201c", '"').replace("\u201d", '"')
    s = s.replace("CHR$(34)", '"')
    s = s.replace("{", "").replace("}", "")
    s = re.sub(r"\s+", " ", s).strip().upper()
    return s


def strip_punct_ws(s):
    return re.sub(r"[\s.!?]+$", "", norm(s))


def collect_port_strings():
    """Return floor -> list of (file, line, text); shared -> list."""
    port = defaultdict(list)
    paths = sorted(glob.glob(os.path.join(ROOT, "floors", "floor_*.py")))
    shared_paths = [
        os.path.join(ROOT, "kidnapped.py"),
        os.path.join(ROOT, "floors", "carry.py"),
        os.path.join(ROOT, "floors", "traps.py"),
    ]
    for path in paths + shared_paths:
        if not os.path.exists(path):
            continue
        base = os.path.basename(path)
        if base.startswith("floor_"):
            m = re.match(r"floor_(\d+)\.py$", base)
            if m is None:
                continue
            key = m.group(1)
        else:
            key = "shared"
        tree = ast.parse(open(path, encoding="utf-8").read())
        # Exclude docstrings so prose in docstrings is never counted.
        docstrings = set()
        for node in ast.walk(tree):
            if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                if node.body:
                    first = node.body[0]
                    if (isinstance(first, ast.Expr)
                            and isinstance(first.value, ast.Constant)
                            and isinstance(first.value.value, str)):
                        docstrings.add(id(first.value))
        seen = set()
        for node in ast.walk(tree):
            val = None
            if isinstance(node, ast.Constant) and isinstance(node.value, str):
                if id(node) in docstrings:
                    continue
                val = node.value
            elif isinstance(node, ast.JoinedStr):
                parts = []
                for v in node.values:
                    if isinstance(v, ast.Constant):
                        parts.append(str(v.value))
                    elif isinstance(v, ast.FormattedValue):
                        parts.append("{}")
                val = "".join(parts)
            if val is None or not isinstance(node, ast.expr):
                continue
            v = re.sub(r"\s+", " ", val).strip()
            # Ignore tiny tokens like N/S/E/W or 'OK' abbreviations; real
            # messages are at least 4 characters.
            if len(v) < 4 or not re.search(r"[A-Za-z]{2}", v):
                continue
            key2 = (node.lineno, v)
            if key2 in seen:
                continue
            seen.add(key2)
            port[key].append((base, node.lineno, v))
    return port


def find_match(entry, port):
    floor = entry[1]
    text = entry[2]
    target = norm(text)
    candidates = []
    if floor == "shared":
        for k in sorted(port):
            candidates.extend(port[k])
    else:
        candidates.extend(port.get(str(floor), []))
        candidates.extend(port.get("shared", []))
    # Exact match wins.  Otherwise a source message that occurs verbatim
    # inside a longer concatenated port string (e.g. a vault description
    # that embeds the 1515 sentence) counts as EMBEDDED, not as missing.
    for fn, ln, ps in candidates:
        if norm(ps) == target:
            return "VERBATIM", (fn, ln, ps), 1.0
    if len(target) >= 10:
        for fn, ln, ps in candidates:
            pn = norm(ps)
            if target in pn and len(pn) > len(target):
                return "EMBEDDED", (fn, ln, ps), 1.0
    best = (0.0, None)
    for fn, ln, ps in candidates:
        pn = norm(ps)
        if strip_punct_ws(target) == strip_punct_ws(pn):
            score = 0.99
            if score > best[0]:
                best = (score, (fn, ln, ps))
            continue
        if len(target) >= 8 and len(pn) >= 8:
            r = difflib.SequenceMatcher(None, target, pn).ratio()
            if r > best[0]:
                best = (r, (fn, ln, ps))
    if best[1] is None:
        return "MISSING", None, 0.0
    if best[0] >= 0.80:
        return "DIFFERENT", best[1], best[0]
    return "MISSING", None, best[0]


def lead_checks():
    """Verify the two disputed leads directly from the port AST/files."""
    checks = []
    # VISCIOUS vs VISCOUS at floors/floor_8.py:416
    p8 = os.path.join(ROOT, "floors", "floor_8.py")
    lines8 = open(p8, encoding="utf-8").read().splitlines()
    src416 = " ".join(lines8[414:417]).strip()
    checks.append(("floor_8.py:416 PATH EAST text", src416))
    # 1515 comma vs period at floors/floor_6.py vault description
    p6 = os.path.join(ROOT, "floors", "floor_6.py")
    text6 = open(p6, encoding="utf-8").read()
    m = re.search(r"VAULT_DESC_COUNTING\s*=\s*\((.*?)\)", text6, re.S)
    checks.append(("floor_6.py VAULT_DESC_COUNTING", " ".join(m.group(1).split()) if m else "NOT FOUND"))
    return checks


def main():
    port = collect_port_strings()

    # Deduplicate distinct messages per floor.
    dedup = {}
    for line, floor, text, ev in VERIFIED_MESSAGES:
        key = (floor, norm(text))
        if key in dedup:
            continue
        dedup[key] = (line, floor, text, ev)
    entries = list(dedup.values())

    results = defaultdict(list)
    for line, floor, text, ev in entries:
        status, best, score = find_match((line, floor, text, ev), port)
        results[floor].append({
            "line": line, "floor": floor, "text": text, "evidence": ev,
            "status": status, "best": best, "score": score,
        })

    floor_order = [9, 8, 7, 6, 5, 4, 3, 2, 1, "shared"]
    lines_out = []
    A = lines_out.append
    A("# VERBATIM COVERAGE AUDIT — 2026-12-20 (honest redo)")
    A("")
    A("Generated by `audit/verbatim_coverage_audit.py` (read-only; no game code edited).")
    A("")
    A("**Method.** Source messages are ONLY clean, pixel-verified PRINT/J$/N$ literals")
    A("transcribed in the repo audit docs (`audit/F15_SOURCE_LINES.json`,")
    A("`audit/*PIXEL_READS.md`, `audit/FLOOR6_VERBATIM.md`, `audit/FLOOR6_VAULT_2026-11-05.md`,")
    A("`audit/FLOOR7_2026-11-05.md`, `audit/ROOM_TABLE_VERIFIED.md`,")
    A("`audit/FLOORS_1_5_GROUND_TRUTH.md`, `audit/DATA_AND_SUBROUTINES_VERIFIED.md`,")
    A("`FLOOR9_AUDIT_2026-11-03.md`, `FLOOR89_FINDINGS_2026-12-06.md`,")
    A("`KIDNAPPED_SOURCE_CORRECTED.txt`). OCR text (`KIDNAPPED_OCR.txt`) and the lattice")
    A("decode (`rows600.json`) are not read. Item-name assignments are not messages and")
    A("are excluded. Port strings are AST string constants from `floors/*.py` plus")
    A("`kidnapped.py`, `floors/carry.py` and `floors/traps.py` (docstrings excluded).")
    A("Exact normalised match = VERBATIM; trailing-punctuation or fuzzy >= 0.80 = DIFFERENT;")
    A("otherwise MISSING. No OCR-tolerant squashed matching is used, so short tokens like")
    A("`N`/`S` can never be counted as matches.")
    A("")
    A("## Disputed leads")
    A("")
    A("- **1500 VISCIOUS vs VISCOUS** (`floors/floor_8.py:416`): pixel crop")
    A("  `work3000/f15e/p4l_1500_1530.png` and `audit/F15_SOURCE_LINES.json:10` read")
    A("  **VISCOUS** (no second I). `FLOOR89_FINDINGS_2026-12-06.md:227` recorded")
    A("  VISCIOUS; that note is superseded by the crop and F15 transcription.")
    A("  The port currently returns **VISCIOUS** — needs fixing (see list below).")
    A("- **1515 comma vs period** (`floors/floor_6.py` vault description): pixel crop")
    A("  `work3000/f15e/p4l_1500_1530.png` and `audit/F15_SOURCE_LINES.json:25` read")
    A("  **period**: `KIDNAPPER IS COUNTING MONEY. HE DOESN'T SEE YOU YET.`")
    A("  (`FLOOR6_VERBATIM.md:76` had a comma; the crop settles it as a period.)")
    A("  The port already uses a period.")
    A("")
    for label, val in lead_checks():
        A(f"- Current port `{label}`: `{val}`")
    A("")
    A("## Counts per floor")
    A("")
    A("| Floor | Source messages | Verbatim | Embedded | Different | Missing | Coverage |")
    A("|---|---:|---:|---:|---:|---:|---:|")
    total = [0, 0, 0, 0, 0]
    for fl in floor_order:
        es = results.get(fl, [])
        v = sum(1 for x in es if x["status"] == "VERBATIM")
        em = sum(1 for x in es if x["status"] == "EMBEDDED")
        d = sum(1 for x in es if x["status"] == "DIFFERENT")
        m = sum(1 for x in es if x["status"] == "MISSING")
        total[0] += len(es); total[1] += v; total[2] += em; total[3] += d; total[4] += m
        cov = 100.0 * (v + em) / len(es) if es else 0.0
        label = "Shared/engine" if fl == "shared" else f"Floor {fl}"
        A(f"| {label} | {len(es)} | {v} | {em} | {d} | {m} | {cov:.0f}% |")
    cov = 100.0 * (total[1] + total[2]) / total[0] if total[0] else 0.0
    A(f"| **Total** | **{total[0]}** | **{total[1]}** | **{total[2]}** | **{total[3]}** | **{total[4]}** | **{cov:.0f}%** |")
    A("")
    A("> Distinct source messages per floor; duplicate room-name texts are counted once")
    A("> under their floor. `shared` is parser/universal engine text.")
    A("")

    for fl in floor_order:
        es = results.get(fl, [])
        title = "Shared / engine messages" if fl == "shared" else f"Floor {fl}"
        A(f"## {title}")
        A("")
        A("| Status | Line | Source text | Port match | Evidence |")
        A("|---|---:|---|---|---|")
        rank = {"MISSING": 0, "DIFFERENT": 1, "EMBEDDED": 2, "VERBATIM": 3}
        for x in sorted(es, key=lambda e: (rank[e["status"]], e["line"])):
            src = x["text"].replace("|", "\\|")
            if x["best"] is None:
                ptxt = "**MISSING**"
            else:
                fn, ln, ps = x["best"]
                pclean = norm(ps).replace("|", "\\|")
                ptxt = f"`{fn}:{ln}` — {pclean}"
                # A trailing-period-only difference on room prose is noted
                # separately so it does not dilute message coverage.
                if x["status"] == "DIFFERENT" and "IN A " in src[:7] and "ROOM" not in src:
                    ptxt += " _(prefix/punctuation only)_"
                elif x["status"] == "DIFFERENT":
                    ptxt += f" _(score {x['score']:.2f})_"
            ev = x["evidence"].replace("|", "\\|")
            A(f"| {x['status']} | {x['line']} | {src} | {ptxt} | {ev} |")
        A("")

    A("## Needed port fixes")
    A("")
    fixes = [x for fl in floor_order for x in results.get(fl, [])
             if x["status"] in ("MISSING", "DIFFERENT")]
    embeds = [x for fl in floor_order for x in results.get(fl, [])
              if x["status"] == "EMBEDDED"]
    if not fixes:
        A("None.")
    else:
        for x in sorted(fixes, key=lambda e: (str(e["floor"]), e["line"], e["text"])):
            fl = "shared" if x["floor"] == "shared" else f"floor {x['floor']}"
            if x["status"] == "MISSING":
                A(f"- **{fl} line {x['line']}**: MISSING — source wants `{x['text']}`.")
            else:
                fn, ln, ps = x["best"]
                A(f"- **{fl} line {x['line']}**: DIFFERENT from `{fn}:{ln}` "
                  f"(score {x['score']:.2f}) — source `{x['text']}` vs port `{ps}`.")
    if embeds:
        A("")
        A("Present but embedded in a longer non-source description (consider making")
        A("the source sentence standalone):")
        A("")
        for x in sorted(embeds, key=lambda e: (str(e["floor"]), e["line"], e["text"])):
            fl = "shared" if x["floor"] == "shared" else f"floor {x['floor']}"
            fn, ln, ps = x["best"]
            A(f"- **{fl} line {x['line']}**: inside `{fn}:{ln}` — `{ps}`")
    A("")
    A("## Excluded / unscored entries")
    A("")
    for e in EXCLUDED_SOURCES:
        A(f"- {e}")
    A("")
    A("## Lead resolution detail")
    A("")
    A("- `1500`: verified source `THERE IS A PATH EAST, BUT A VISCOUS, SNARLING DOBERMAN BLOCKS YOUR WAY.`")
    A("  (`audit/F15_SOURCE_LINES.json`, crop `p4l_1500_1530.png`). Port at")
    A("  `floors/floor_8.py:416` says `VISCIOUS`; change to `VISCOUS`.")
    A("- `1515`: verified source `KIDNAPPER IS COUNTING MONEY. HE DOESN'T SEE YOU YET.`")
    A("  (`audit/F15_SOURCE_LINES.json`, crop `p4l_1500_1530.png`). Port matches with a period.")
    A("")

    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines_out) + "\n")
    print("wrote", OUT)
    for fl in floor_order:
        es = results.get(fl, [])
        v = sum(1 for x in es if x["status"] == "VERBATIM")
        em = sum(1 for x in es if x["status"] == "EMBEDDED")
        d = sum(1 for x in es if x["status"] == "DIFFERENT")
        m = sum(1 for x in es if x["status"] == "MISSING")
        print(f"{fl}: total={len(es)} verbatim={v} embedded={em} different={d} missing={m}")
    for label, val in lead_checks():
        print(label, "=>", val)


if __name__ == "__main__":
    main()
