#!/usr/bin/env python3
"""The darkness rule (printed 300/10/320/390) must wrap EVERY command.

    300  IF DK=0 AND TM>24 THEN DT=1
     10  ... ELSE IF DT=1 THEN 320
    320  PRINT CHR$(29)"POWER FAILURE! IT'S TOO DARK TO SEE!":DT=2:GOTO390
    390  ... IF DT=2 THEN 7200

Printed 300 tests before dispatch, so a command this floor does not
parse is caught by the rule too - it never reaches printed 1000.  The
port used to return early on an unparsed command and skip the check
entirely, so a player in the dark could type nonsense forever and never
see the power failure.  Only a transition escapes the rule: a descent
leaves floor 9 via GOTO8000 out of dispatch, so 300 never sees it.

Run:  python3 tests/test_floor9_dark_unparsed.py
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import kidnapped

POWER = "POWER FAILURE! IT'S TOO DARK TO SEE!"
KILLED = "YOU SEEM TO HAVE GOTTEN YOURSELF KILLED!"


def _runner(turn, lit):
    r = kidnapped.GameRunner(floor=9)
    r.engine._turn = turn
    r.state.flashlight_on = lit
    return r


def test_crossing_command_completes_and_arms():
    r = _runner(24, False)                    # this command makes TM 25
    text, _, _ = r.send("XYZZY", "")
    assert POWER not in text, text
    assert r.engine._dark == 1, r.engine._dark


def test_unparsed_command_in_the_dark_trips_the_power_failure():
    r = _runner(30, False)
    r.send("XYZZY", "")                       # 300 arms DT=1
    text, _, _ = r.send("XYZZY", "")          # 10 -> 320
    assert POWER in text, text
    assert r.engine._dark == 2, r.engine._dark
    assert r.state.alive


def test_the_command_after_the_power_failure_kills():
    r = _runner(30, False)
    r.send("XYZZY", "")
    r.send("XYZZY", "")
    text, _, _ = r.send("LOOK", "")
    assert KILLED in text, text
    assert r.state.game_over is True


def test_a_parsed_command_still_trips_it():
    r = _runner(30, False)
    r.send("LOOK", "")
    text, _, _ = r.send("LOOK", "")
    assert POWER in text, text


def test_lit_flashlight_never_trips_it():
    r = _runner(30, True)
    for verb in ("XYZZY", "LOOK"):
        text, _, _ = r.send(verb, "")
        assert POWER not in text, (verb, text)
    assert r.engine._dark == 0, r.engine._dark


def test_before_tm_24_never_trips_it():
    r = _runner(10, False)
    for verb in ("XYZZY", "LOOK"):
        text, _, _ = r.send(verb, "")
        assert POWER not in text, (verb, text)


if __name__ == "__main__":
    for n, f in sorted(globals().items()):
        if n.startswith("test_"):
            f()
            print("PASS", n)
