#!/usr/bin/env python3
"""Descending while still Mr. Hyde kills (source printed 8000).

    8000 I(38)=0:G(1)=0:IF JK=1 THEN PRINT"YOU FORGOT THE ANTIDOTE,
    FLUID POISONS YOU.":GOTO7200 ELSE BR=0:FL=FL-1:PRINT"YOU MADE IT
    DOWN TO THE NEXT FLOOR BUT YOU DROP ANYTHING YOU WERE CARRYING.":...

JK=1 is the transformed state (printed 982, DRINK FLUID).  The yellow
SOLUTION is the antidote (printed 980) and reverts it.  The only way off
floor 3 is the slide in room 57, and the steel door in room 55 needs
Hyde's strength (printed 616/620) - so the player is necessarily Hyde
on the way to the slide and MUST drink the antidote first.

Run:  python3 tests/test_floor3_antidote.py
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import kidnapped

ANTIDOTE = "YOU FORGOT THE ANTIDOTE, FLUID POISONS YOU."
KILLED = "YOU SEEM TO HAVE GOTTEN YOURSELF KILLED!"


def _runner():
    r = kidnapped.GameRunner(floor=3)
    st = r.state
    st.add_item("JAR OF FLUID")
    st.add_item("JAR OF YELLOW SOLUTION")
    return r, st


def _to_the_slide(r, st):
    """Open the steel door as Hyde and step into the playroom."""
    st.location = 56                       # the laboratory
    text, _, _ = r.send("DRINK", "FLUID")
    assert "MR. HYDE" in text, text
    st.location = 55                       # the steel door
    text, _, _ = r.send("OPEN", "DOOR")
    assert text == "OK!", text             # printed 620
    text, _, _ = r.send("GO", "DOOR")
    assert st.location == 57, st.location


def test_descending_while_hyde_kills():
    r, st = _runner()
    _to_the_slide(r, st)
    assert st.hyde is True, st.hyde
    text, transitioned, escaped = r.send("CLIMB", "SLIDE")
    assert ANTIDOTE in text, text
    assert KILLED in text, text
    assert transitioned is False and escaped is False, (transitioned, escaped)
    assert st.game_over is True and st.alive is False
    assert st.floor == 3, st.floor        # never reached floor 2


def test_antidote_first_survives():
    r, st = _runner()
    _to_the_slide(r, st)
    text, _, _ = r.send("DRINK", "SOLUTION")
    assert "CHANGED BACK" in text, text    # printed 980
    assert st.hyde is False, st.hyde
    text, transitioned, escaped = r.send("CLIMB", "SLIDE")
    assert ANTIDOTE not in text, text
    assert transitioned is True, (text, transitioned)
    assert st.floor == 2, st.floor


def test_a_normal_descent_is_unaffected():
    r = kidnapped.GameRunner(floor=5)
    assert r.state.hyde is False
    r.state.location = 44
    text, transitioned, _ = r.send("CLIMB", "STAIRS")
    assert ANTIDOTE not in text, text
    assert transitioned is True, (text, transitioned)


if __name__ == "__main__":
    for n, f in sorted(globals().items()):
        if n.startswith("test_"):
            f()
            print("PASS", n)
