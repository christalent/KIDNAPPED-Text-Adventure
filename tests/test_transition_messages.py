#!/usr/bin/env python3
"""Source PRINT lines attached to GOTO8000 transitions.

Printed 700:  PRINT"ELEVATOR GOES DOWN!":A=13:GOTO8000
Printed 617:  IF A=57 PRINT"YOU SLIDE THROUGH HOLE IN FLOOR":A=58:GOTO8000
Printed 805:  IF I(39)=1 IF UM=1 THEN PRINT"YOU FLOAT DOWN ONE FLOOR":A=52:GOTO8000

The engines keep the bare TRANSITION:floor_N:room marker and stash the
message in last_transition_note; GameRunner.send lifts it onto
runner.last_transition_note, which the REPL prints before switching floors.
The returned marker itself stays exactly TRANSITION:floor_N:room.
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import kidnapped


def test_elevator_goes_down_message():
    r = kidnapped.GameRunner(floor=9)
    r.state.location = 9
    r.engine.elevator_fixed = True
    msg, transitioned, escaped = r.send("PRESS", "DOWN BUTTON")
    assert transitioned and not escaped, (transitioned, escaped)
    assert msg == "TRANSITION:floor_8:13", msg
    assert r.last_transition_note == "ELEVATOR GOES DOWN!", r.last_transition_note


def test_slide_message():
    # Non-Hyde path: the slide lands on floor 2 room 58 and the printed 617
    # line is carried on runner.last_transition_note.
    r = kidnapped.GameRunner(floor=3)
    r.state.hyde = False
    r.state.location = 57
    msg, transitioned, escaped = r.send("CLIMB", "SLIDE")
    assert transitioned and not escaped, (msg, transitioned, escaped)
    assert msg == "TRANSITION:floor_2:58", msg
    assert r.last_transition_note == "YOU SLIDE THROUGH HOLE IN FLOOR", r.last_transition_note
    assert r.state.floor == 2 and r.state.location == 58


def test_float_down_message():
    r = kidnapped.GameRunner(floor=4)
    r.state.location = 50
    r.state.add_item("MARY POPPIN'S UMBRELLA")
    r.engine.handle_command("OPEN", "UMBRELLA")
    msg, transitioned, escaped = r.send("JUMP", "")
    assert transitioned and not escaped, (transitioned, escaped)
    assert msg == "TRANSITION:floor_3:52", msg
    assert r.last_transition_note == "YOU FLOAT DOWN ONE FLOOR", r.last_transition_note


def test_slide_note_precedes_hyde_antidote_death():
    # Source 617 prints YOU SLIDE THROUGH HOLE IN FLOOR then GOTO8000;
    # 8000 tests JK=1 FIRST and prints the antidote death.  The note must
    # not be dropped on the Hyde branch.
    r = kidnapped.GameRunner(floor=3)
    r.state.hyde = True
    r.state.location = 57
    text, transitioned, escaped = r.send("CLIMB", "SLIDE")
    assert transitioned is False and escaped is False, (transitioned, escaped)
    assert text.startswith("YOU SLIDE THROUGH HOLE IN FLOOR\n"), text
    assert r.ANTIDOTE_DEATH in text, text
    assert r.last_transition_note == "YOU SLIDE THROUGH HOLE IN FLOOR", r.last_transition_note
    assert r.state.game_over is True and r.state.alive is False
    assert r.state.floor == 3


if __name__ == "__main__":
    import traceback
    failed = 0
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            try:
                fn()
                print("PASS ", name)
            except Exception:
                failed += 1
                print("FAIL ", name)
                traceback.print_exc()
    sys.exit(1 if failed else 0)
