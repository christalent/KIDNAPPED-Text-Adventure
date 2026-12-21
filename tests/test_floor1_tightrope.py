#!/usr/bin/env python3
"""Floor 1 tightrope crossing against printed source line 607.

Printed 607 (pixel-read, audit/F15_SOURCE_LINES.json):

    607 IF E$="OPE" IF A=65 THEN A=64:GOTO300
        ELSE IF RS=2 IF A=64 IF BR=1 THEN A=65:GOTO300
        ELSE PRINT"YOU DON'T KNOW HOW TO WALK A TIGHTROPE":GOTO7200

Consequences the engine must reproduce:
  * CLIMB/GO/ENTER ...ROPE in room 65 always returns to room 64
    (unconditional - no rope state or book gate).
  * room 64 -> 65 requires RS=2 (rope hooked) AND BR=1 (book read).
  * any other rope-climb attempt prints "YOU DON'T KNOW HOW TO WALK A
    TIGHTROPE" and jumps to 7200 (death), not a soft refusal.

Regression: the old handler moved the player to room 65 unconditionally
when the rope was hooked and ignored the book gate, so
GET LONG ROPE / E / TIE / PUT / THROW / ENTER left the player stuck in
room 65 with no key and no exits.

Run:  python3 tests/test_floor1_tightrope.py
"""

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from floors.traps import DEATH_7200, DEATH_7300
from floors.floor_1 import Floor1Engine
from kidnapped import GameState, GameRunner


def _engine(room, inventory=()):
    st = GameState(floor=1)
    st.location = room
    st.inventory = list(inventory)
    eng = Floor1Engine(st)
    eng.on_enter()
    st.location = room
    return st, eng


def test_climb_rope_back_from_65_is_unconditional():
    """A=65 -> A=64 even with no rope state and no book read."""
    for verb in ("CLIMB", "GO"):
        st, eng = _engine(65)
        msg, _ = eng.handle_command(verb, "LONG ROPE")
        assert st.location == 64, (verb, st.location, msg)
        assert st.alive is True, msg
    # ENTER is aliased to GO in the dispatcher (kidnapped.VERB_ALIASES);
    # drive it through the real runner to cover the alias path too.
    r = GameRunner(floor=1)
    r.state.location = 65
    r.send("ENTER", "LONG ROPE")
    assert r.state.location == 64, (r.state.location, r.engine.flags)


def test_climb_rope_64_to_65_needs_hooked_and_book():
    # hooked + book read -> crosses
    st, eng = _engine(64, ("LONG ROPE", "SMALL BOOK"))
    eng.flags["tied"] = True
    eng.flags["hooked"] = True
    eng.flags["know_rope"] = True
    msg, _ = eng.handle_command("CLIMB", "ROPE")
    assert st.location == 65, (st.location, msg)
    assert st.alive is True, msg

    # hooked but book never read -> dies at 7200, stays in 64
    st, eng = _engine(64, ("LONG ROPE",))
    eng.flags["tied"] = True
    eng.flags["hooked"] = True
    msg, _ = eng.handle_command("CLIMB", "ROPE")
    assert "YOU DON'T KNOW HOW TO WALK A TIGHTROPE" in msg, msg
    assert DEATH_7200 in msg and DEATH_7300 in msg, msg
    assert st.location == 64, st.location
    assert st.alive is False and st.game_over is True

    # book read but rope never hooked -> dies at 7200
    st, eng = _engine(64, ("LONG ROPE",))
    eng.flags["know_rope"] = True
    msg, _ = eng.handle_command("CLIMB", "ROPE")
    assert "YOU DON'T KNOW HOW TO WALK A TIGHTROPE" in msg, msg
    assert DEATH_7200 in msg, msg
    assert st.location == 64 and st.alive is False


def test_fuzz_repro_no_longer_softlocks_in_room_65():
    """GET LONG ROPE / E / TIE / PUT / THROW / ENTER LONG ROPE.

    Without the book read, ENTER LONG ROPE must kill the player at 7200
    rather than strand them in room 65 with no key and no exits.
    """
    r = GameRunner(floor=1)
    cmds = [
        ("GET", "LONG ROPE"),
        ("GO", "E"),
        ("TIE", "LONG ROPE"),
        ("PUT", "LONG ROPE"),
        ("THROW", "LONG ROPE"),
    ]
    for verb, noun in cmds:
        r.send(verb, noun)
    text, _, _ = r.send("ENTER", "LONG ROPE")
    assert "YOU DON'T KNOW HOW TO WALK A TIGHTROPE" in text, text
    assert DEATH_7200 in text, text
    assert r.state.alive is False, "expected 7200 death, not a live state"
    assert r.state.location != 65, "player must not be stranded in room 65"
    assert r.state.location == 64


def test_full_crossing_and_return_through_runner():
    """Read book, tie, throw, cross 64->65, then climb back 65->64."""
    r = GameRunner(floor=1)
    for verb, noun in [
        ("GET", "LONG ROPE"),
        ("GO", "E"),
        ("GET", "BOOK"),
        ("READ", "BOOK"),
        ("TIE", "ROPE"),
        ("THROW", "ROPE"),
    ]:
        r.send(verb, noun)
    r.send("CLIMB", "ROPE")
    assert r.state.location == 65, (r.state.location, r.engine.flags)
    r.send("CLIMB", "ROPE")
    assert r.state.location == 64, (r.state.location, r.engine.flags)
    assert r.state.alive is True


def test_non_rope_noun_unaffected():
    st, eng = _engine(64)
    msg, _ = eng.handle_command("CLIMB", "CHAIR")
    assert st.alive is True and st.location == 64, (msg, st.location, st.alive)


def main():
    tests = [
        test_climb_rope_back_from_65_is_unconditional,
        test_climb_rope_64_to_65_needs_hooked_and_book,
        test_fuzz_repro_no_longer_softlocks_in_room_65,
        test_full_crossing_and_return_through_runner,
        test_non_rope_noun_unaffected,
    ]
    failed = 0
    for t in tests:
        try:
            t()
            print("PASS %s" % t.__name__)
        except AssertionError as e:
            print("FAIL %s: %s" % (t.__name__, e))
            failed += 1
        except Exception as e:
            print("ERROR %s: %r" % (t.__name__, e))
            failed += 1
    return failed


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
