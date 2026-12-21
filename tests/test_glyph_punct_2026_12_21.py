#!/usr/bin/env python3
"""Punctuation of printed lines 473 and 392 (see audit/GLYPH_2026-12-21.md).

Native-raster connected-component measurement on pg2 shows:
  * 473: period after NOW and after IMPOSSIBLE (marks 7x11 / 6x11, flush
    baseline, no descending tail), with TWO spaces after NOW.
  * 392: period after WAY (7x11, flush baseline 777, no tail).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from floors import (floor_1, floor_2, floor_3, floor_4, floor_5,
                    floor_6, floor_7, floor_8, floor_9)


EXPECTED_473 = "BE REASONABLE NOW.  THAT'S IMPOSSIBLE."
FLOORS = (floor_1, floor_2, floor_3, floor_4, floor_5,
          floor_6, floor_7, floor_8, floor_9)


def test_473_is_period_on_all_floors():
    for mod in FLOORS:
        path = mod.__file__
        assert path, mod.__name__
        with open(path, encoding="utf-8") as fh:
            src = fh.read()
        assert EXPECTED_473 in src, mod.__name__
        assert "NOW, THAT'S IMPOSSIBLE," not in src, mod.__name__


def test_473_behavioural_floor5():
    state = floor_5.Floor5Engine.__mro__[0]  # module presence check
    engine_cls = floor_5.Floor5Engine

    class State:
        def __init__(self, location):
            self.location = location
            self.inventory = []
            self.floor = 5

        def add_item(self, item):
            if item not in self.inventory:
                self.inventory.append(item)

        def remove_item(self, item):
            if item in self.inventory:
                self.inventory.remove(item)

    st = State(37)
    eng = engine_cls(st)
    eng.on_enter()
    text, _ = eng.handle_command("GET", "SEXY")
    assert text == EXPECTED_473, repr(text)


def test_392_terminator_is_period():
    # No floor may use a comma variant, and the shared message (wherever it
    # is defined) must end in a period.
    found_period = False
    for mod in FLOORS:
        path = mod.__file__
        assert path, mod.__name__
        with open(path, encoding="utf-8") as fh:
            src = fh.read()
        assert "MOVE THAT WAY," not in src, mod.__name__
        if "YOU CAN'T MOVE THAT WAY." in src:
            found_period = True
    assert found_period
    from floors import floor_8, floor_9
    for mod in (floor_8, floor_9):
        for attr in ("MOVE_THAT_WAY", "CANT_MOVE_MESSAGE", "MOVE_MESSAGE"):
            val = getattr(mod, attr, None)
            if isinstance(val, str):
                assert val == "YOU CAN'T MOVE THAT WAY.", (mod.__name__, attr, val)


if __name__ == "__main__":
    test_473_is_period_on_all_floors()
    test_473_behavioural_floor5()
    test_392_terminator_is_period()
    print("ALL TESTS PASSED")
