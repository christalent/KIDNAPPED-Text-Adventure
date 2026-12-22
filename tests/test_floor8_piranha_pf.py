#!/usr/bin/env python3
"""Floor 8: source printed 466 (fatal early GET PIRANHA) and 388->1505 (PF=0 notice)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from floors.floor_8 import Floor8Engine, AQUARIUM_NOTICE, DEATH_7000


class State:
    def __init__(self):
        self.location = 14; self.floor = 8; self.inventory = []
        self.alive = True; self.game_over = False
    def add_item(self, i): self.inventory.append(i)
    def remove_item(self, i):
        if i in self.inventory: self.inventory.remove(i)


def engine():
    st = State(); e = Floor8Engine(st); e.on_enter(); st.location = 14
    return st, e


def _text(r):
    return r[0] if isinstance(r, tuple) else r


def test_early_get_piranha_is_fatal():
    st, e = engine()
    out = _text(e.handle_command("GET", "PIRANHA"))
    assert DEATH_7000 in out, out
    assert st.alive is False and st.game_over is True
    assert "PIRANHA" not in st.inventory


def test_notice_shown_until_pill_dropped():
    st, e = engine()
    assert AQUARIUM_NOTICE in e._describe_room(14)
    assert AQUARIUM_NOTICE not in e._describe_room(13)
    st.inventory.append("SLEEPING PILL")
    e.handle_command("DROP", "PILL")
    assert e.pill_in_tank
    assert AQUARIUM_NOTICE not in e._describe_room(14)


def test_get_piranha_after_pill_is_safe():
    st, e = engine()
    st.inventory.append("SLEEPING PILL")
    e.handle_command("DROP", "PILL")
    out = _text(e.handle_command("GET", "PIRANHA"))
    assert DEATH_7000 not in out and st.alive and "PIRANHA" in st.inventory, out


if __name__ == "__main__":
    for n, f in sorted(globals().items()):
        if n.startswith("test_"): f(); print("PASS", n)
