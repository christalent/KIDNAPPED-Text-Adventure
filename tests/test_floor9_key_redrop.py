"""Dropped key must be re-GETtable (source 470/480); port bug blocked escape."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kidnapped import GameRunner

r = GameRunner(floor=9)
eng = r.engine
r.state.location = 7
r.state.add_item("LONG BROOM")
assert r.send("GET", "KEY")[0] == "OK!"
assert r.send("DROP", "KEY")[0] != ""
assert "KEY ON KEY CHAIN" not in r.state.inventory
assert r.send("GET", "KEY")[0] == "OK!", "dropped key not re-GETtable on ledge room"
r.send("DROP", "KEY"); r.state.location = 6
eng._room_items.setdefault(6, []).append(eng._room_items[7].pop(eng._room_items[7].index("KEY ON KEY CHAIN")))
assert r.send("GET", "KEY")[0] == "OK!", "dropped key not re-GETtable elsewhere"
print("ok")
