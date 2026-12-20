#!/usr/bin/env python3
"""Source printed 400: DON'T KNOW WHAT "<A$>" MEANS.

Printed 400 (pixel-read, audit/F15_PIXEL_ROUND2.md:18):

    400 FOR B=13 TO 39:F=LEN(B$(B)):IF LEFT$(A$,F)=B$(B) THEN 450
        ELSE NEXT:PRINT"DON'T KNOW WHAT "CHR$(34)A$CHR$(34)" MEANS.":GOTO390

Reached only after the parser's LOOK / JUMP / SWIM / WAIT special cases
(390), the twelve direction words B$(1..12) (390/392), the I / *ORY
inventory check (394), and only when none of the 27 verbs B$(13..39)
matches.

Run: python3 tests/test_parser_line400.py
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import kidnapped
from kidnapped import GameRunner, is_unrecognised_verb, unknown_verb_message


JUNK = "FROBNICATE"


def test_unknown_verb_message_format():
    assert unknown_verb_message("XYZZY") == "DON'T KNOW WHAT \"XYZZY\" MEANS."
    assert (unknown_verb_message("XYZ", "DOOR")
            == "DON'T KNOW WHAT \"XYZ DOOR\" MEANS.")


def test_unknown_verb_echoes_typed_phrase_on_every_floor():
    # The whole typed input (A$ in the listing) is echoed, upper-cased.
    for floor in range(1, 10):
        r = GameRunner(floor=floor)
        text, transitioned, escaped = r.send(JUNK, "")
        assert text == "DON'T KNOW WHAT \"%s\" MEANS." % JUNK, (floor, text)
        assert not transitioned and not escaped
        text, _, _ = r.send(JUNK, "RED DOOR")
        assert text == "DON'T KNOW WHAT \"%s RED DOOR\" MEANS." % JUNK, (floor, text)


def test_known_verbs_keep_floor_fallback():
    # A source verb whose handler is missing on this floor is NOT printed
    # at 400 - it falls through to printed 1000 or the floor's fallback.
    # KNIT has no handler on floor 9; THROW has none on floor 8.
    r = GameRunner(floor=9)
    text, _, _ = r.send("KNIT", "SCARF")
    assert text == "You can't do that.", text
    r = GameRunner(floor=8)
    text, _, _ = r.send("THROW", "ROPE")
    assert text == "You don't know how to do that.", text
    r = GameRunner(floor=1)
    text, _, _ = r.send("KNIT", "SCARF")
    assert text == "YOU CAN'T DO THAT NOW.", text


def test_specials_and_directions_never_hit_400():
    for word in ("LOOK", "JUMP", "SWIM", "WAIT", "I", "INV", "INVENTORY",
                 "N", "S", "E", "W", "U", "D", "NORTH", "SOUTH", "EAST",
                 "WEST", "UP", "DOWN"):
        assert not is_unrecognised_verb(word), word


def test_all_27_table_verbs_are_recognised():
    for verb in kidnapped.SOURCE_VERB_TABLE:
        assert not is_unrecognised_verb(verb), verb
        assert not is_unrecognised_verb(verb + "X"), verb  # LEFT$ prefix
    assert is_unrecognised_verb(JUNK)


def test_400_does_not_fire_for_directional_refusal():
    # "YOU CAN'T MOVE THAT WAY." (printed 392) is a different line; a
    # direction with no exit must stay as-is, not become 400.
    r = GameRunner(floor=9)
    r.state.location = 1
    text, _, _ = r.send("U", "")
    assert "DON'T KNOW WHAT" not in text, text


if __name__ == "__main__":
    failed = 0
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            try:
                fn()
                print("PASS", name)
            except Exception as exc:
                failed += 1
                import traceback
                traceback.print_exc()
                print("FAIL", name, exc)
    sys.exit(1 if failed else 0)
