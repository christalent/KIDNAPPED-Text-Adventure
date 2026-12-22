#!/usr/bin/env python3
"""String-defect regression tests for 2026-12-21 (see audit/STRINGS_2026-12-21.md).

Two defects:
  (a) shared line 472: `THERE'S NO "D$" HERE.` with the noun the player typed.
  (b) room descriptions: `IN`/`AN`/`THE` prefixes and final periods restored
      from the pixel-verified tables in audit/ (ROOM_TABLE_VERIFIED.md,
      FLOOR6_VERBATIM.md).

Run:  python3 tests/test_string_defects_2026_12_21.py
"""

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
if HERE not in sys.path:
    sys.path.insert(0, HERE)

from floors import floor_1, floor_2, floor_3, floor_4, floor_5
from floors import floor_6, floor_7, floor_8, floor_9


class FakeState:
    def __init__(self, location=26):
        self.location = location
        self.floor = 6
        self.inventory = []
        self.alive = True
        self.game_over = False

    def add_item(self, item):
        if item not in self.inventory:
            self.inventory.append(item)

    def remove_item(self, item):
        if item in self.inventory:
            self.inventory.remove(item)


def test_472_no_door_uses_typed_noun():
    state = FakeState(location=26)
    engine = floor_6.Floor6Engine(state)
    engine.on_enter()
    state.location = 26
    text, _ = engine.handle_command("OPEN", "DOOR")
    assert text == 'THERE\'S NO "DOOR" HERE.', text

    # D$ is whatever the player typed, not hardcoded TO THE NOUN.
    state.location = 26
    text, _ = engine.handle_command("OPEN", "SIDE DOOR")
    assert text == 'THERE\'S NO "SIDE DOOR" HERE.', text


# Pixel-verified room table strings (audit/ROOM_TABLE_VERIFIED.md and
# audit/FLOOR6_VERBATIM.md).  Floors 1-5 also mirror in
# audit/floors_1_5_verified.json.
FLOOR_1_NAMES = {
    63: "IN A LOUNGE.",
    64: "IN A HALLWAY.",
    65: "IN THE ENTRANCE HALL.",
}
FLOOR_2_NAMES = {
    58: "IN AN OFFICE.",
    59: "IN A LOUNGE.",
    60: "IN A CRAWLWAY.",
    61: "IN A CRAWLWAY.",
    62: "IN A STAIRCASE.",
}
FLOOR_3_NAMES = {
    52: "IN A HALLWAY.",
    53: "IN A RESTROOM.",
    54: "IN A HALLWAY.",
    55: "IN A HALLWAY.",
    56: "IN A LABORATORY.",
    57: "IN A CHILD'S PLAYROOM.",
}
FLOOR_4_NAMES = {
    45: "IN A HALLWAY.",
    46: "IN AN OFFICE.",
    47: "IN A LIBRARY.",
    48: "IN THE SWIM ROOM.",
    49: "IN THE SWIM ROOM.",
    50: "IN A LAUNDRY ROOM.",
    51: "IN A DINING ROOM.",
}
FLOOR_5_NAMES = {
    37: "IN AN OFFICE.",
    38: "IN A HALLWAY.",
    39: "IN AN OFFICE.",
    40: "IN AN OFFICE.",
    41: "IN A HALLWAY.",
    42: "IN AN OFFICE.",
    43: "IN A HALLWAY.",
    44: "IN A STAIRCASE.",
}


def test_floors_1_to_5_room_names_have_prefix_and_period():
    for mod, expected in (
        (floor_1, FLOOR_1_NAMES),
        (floor_2, FLOOR_2_NAMES),
        (floor_3, FLOOR_3_NAMES),
        (floor_4, FLOOR_4_NAMES),
        (floor_5, FLOOR_5_NAMES),
    ):
        for rid, name in expected.items():
            got = mod.ROOMS[rid]["name"]
            assert got == name, (mod.__name__, rid, got, name)


def test_floors_1_to_5_mirror_json_matches_pixel_table():
    with open(os.path.join(ROOT, "audit", "floors_1_5_verified.json")) as fh:
        audit = json.load(fh)
    for mod, key, expected in (
        (floor_1, "1", FLOOR_1_NAMES),
        (floor_2, "2", FLOOR_2_NAMES),
        (floor_3, "3", FLOOR_3_NAMES),
        (floor_4, "4", FLOOR_4_NAMES),
        (floor_5, "5", FLOOR_5_NAMES),
    ):
        rooms = audit[key]["room"]
        for rid, name in expected.items():
            assert rooms[str(rid)][0] == name, (key, rid, rooms[str(rid)][0], name)
            assert mod.ROOMS[rid]["name"] == name, (key, rid)


FLOOR_6_NAMES = {
    26: "IN A HALLWAY.",
    27: "IN AN OFFICE.",
    28: "IN A CLOSET.",
    29: "IN A GAME ROOM.",
    30: "IN AN OFFICE.",
    31: "IN A HALLWAY.",
    32: "IN A STORE ROOM.",
    33: "IN AN OFFICE.",
    34: "ON A LARGE LEDGE BY WINDOW.",
    35: "IN THE VAULT.",
    36: "ON A LARGE LEDGE BY WINDOW.",
}
FLOOR_7_NAMES = {
    18: "IN A HALLWAY.",
    19: "IN AN OFFICE.",
    20: "IN A TOOL CRIB.",
    21: "IN A HALLWAY.",
    22: "IN AN OFFICE.",
    23: "IN A SMALL STORAGE ROOM.",
    24: "IN A HALLWAY.",
    25: "IN A NARROW STAIRWAY.",
}
FLOOR_9_NAMES = {
    1: "IN A HALLWAY.",
    2: "IN AN OFFICE.",
    3: "IN A CLOSET.",
    4: "IN A HALLWAY.",
    5: "IN AN OFFICE.",
    6: "IN A RESTROOM.",
    7: "IN AN OFFICE.",
    8: "IN A HALLWAY.",
    9: "IN AN ELEVATOR.",
    10: "IN A MAINTENANCE ROOM.",
    11: "IN A CRAWLSPACE ON TOP OF THE ELEVATOR.",
}


def test_floors_6_7_9_room_names_have_period():
    for mod, expected in ((floor_6, FLOOR_6_NAMES),
                          (floor_7, FLOOR_7_NAMES),
                          (floor_9, FLOOR_9_NAMES)):
        for rid, name in expected.items():
            got = mod.ROOMS[rid]["name"]
            assert got == name, (mod.__name__, rid, got, name)


def test_floor_8_names_keep_prefix_and_period():
    # Room 14 is source line 24. Native-raster glyph measurement
    # (audit/GLYPH_LINES_24_710_2026-12-21.md) settles it as
    # IN A VISITOR'S LOUNGE. (apostrophe raised to cap height; period
    # flush to the baseline).
    expected = {
        13: "IN A HALLWAY.",
        14: "IN A VISITOR'S LOUNGE.",
        15: "IN A CLOSET.",
        16: "IN AN OFFICE.",
        17: "IN AN OFFICE.",
    }
    for rid, name in expected.items():
        got = floor_8.ROOMS[rid]["name"]
        assert got == name, (rid, got, name)


def test_floor_7_describe_room_does_not_double_period():
    state = FakeState(location=18)
    engine = floor_7.Floor7Engine(state)
    engine.on_enter()
    state.location = 18
    text = engine._describe_room(18)
    assert "IN A HALLWAY.." not in text, text
    assert text.splitlines()[0] == "YOU'RE IN A HALLWAY.".ljust(50) + "FLOOR 7", text
    state.extras = True
    assert engine._describe_room(18).splitlines()[0] == "IN A HALLWAY."


if __name__ == "__main__":
    failures = 0
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            try:
                fn()
                print("PASS", name)
            except Exception as exc:
                failures += 1
                print("FAIL", name, exc)
    sys.exit(1 if failures else 0)
