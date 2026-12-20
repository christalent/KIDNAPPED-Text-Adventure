#!/usr/bin/env python3
"""printed 466 (GET) and 600 (CLIMB/GO/ENTER) MAN/TOR death traps."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from floors.traps import DEATH_7200, DEATH_7000
import test_floors_1_5_walkthrough as w
import test_floor8_piranha_pf as f8


def _t(r):
    return r[0] if isinstance(r, tuple) else r


def f2(room):
    st, e = w.make_engine(2); st.location = room; return st, e


def test_floor2_alligator_fatal_for_get_and_enter():
    for verb in ("GET", "TAKE", "CLIMB", "GO", "ENTER"):
        st, e = f2(58)
        out = _t(e.handle_command(verb, "ALLIGATOR"))
        assert DEATH_7000 in out, (verb, out)
        assert st.alive is False and st.game_over is True


def test_floor2_room58_real_items_unaffected():
    for verb, noun in (("GET", "PAPER CUP"), ("GET", "WATER COOLER")):
        st, e = f2(58)
        assert DEATH_7000 not in _t(e.handle_command(verb, noun))
        assert getattr(st, "alive", True) is not False


def test_floor2_other_room_not_fatal():
    st, e = f2(57)
    assert DEATH_7000 not in _t(e.handle_command("GET", "ALLIGATOR"))


def test_floor8_get_man_room17_and_enter_man_room16():
    for room, verb in ((17, "GET"), (16, "ENTER"), (16, "CLIMB"), (16, "GO")):
        st, e = f8.engine(); st.location = room
        out = _t(e.handle_command(verb, "DOBERMAN"))
        assert DEATH_7000 in out, (room, verb, out)
        assert st.alive is False


def test_floor8_wrong_room_or_verb_not_fatal():
    for room, verb in ((16, "GET"), (17, "ENTER"), (15, "GET")):
        st, e = f8.engine(); st.location = room
        assert DEATH_7000 not in _t(e.handle_command(verb, "DOBERMAN")), (room, verb)
        assert st.alive


def test_floor5_fire_and_floor1_and_are_7200_traps():
    for fl, room, noun in ((5, 41, "FIRE"), (1, 64, "SAND")):
        for verb in ("CLIMB", "GO", "ENTER"):
            st, e = w.make_engine(fl); st.location = room
            out = _t(e.handle_command(verb, noun))
            assert DEATH_7200 in out and st.alive is False, (fl, verb, out)
    st, e = w.make_engine(5); st.location = 41
    assert DEATH_7200 not in _t(e.handle_command("GET", "FIRE"))


def test_floor7_stairs_fall_only_while_step_missing():
    from floors.floor_7 import Floor7Engine
    from floors.traps import STAIR_FALL
    class S:
        location = 25; floor = 7; inventory = []; alive = True; game_over = False
        def add_item(self, i): self.inventory.append(i)
        def remove_item(self, i): self.inventory.remove(i)
    for verb in ("CLIMB", "GO", "ENTER"):
        st = S(); e = Floor7Engine(st)
        out = _t(e.handle_command(verb, "STAIRS"))
        assert STAIR_FALL in out and DEATH_7200 in out and st.alive is False, out
    st = S(); e = Floor7Engine(st); e.stairs_fixed = True
    out = _t(e.handle_command("CLIMB", "STAIRS"))
    assert STAIR_FALL not in out and st.alive


if __name__ == "__main__":
    for n, f in sorted(globals().items()):
        if n.startswith("test_"): f(); print("PASS", n)
