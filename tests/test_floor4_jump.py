"""printed 805: JUMP without an open umbrella -> UMBRELLA WASN'T OPEN! -> death."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__)); sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from test_floors_1_5_carry import make_engine


def test_jump_with_closed_umbrella_is_fatal():
    st, e = make_engine(4, 50, ["MARY POPPIN'S UMBRELLA"])
    out = e.handle_command("JUMP", "")[0]
    assert "UMBRELLA WASN'T OPEN!" in out and st.alive is False


def test_jump_with_open_umbrella_floats_down():
    st, e = make_engine(4, 50, ["MARY POPPIN'S UMBRELLA"])
    e.handle_command("OPEN", "UMBRELLA")
    out, moved = e.handle_command("JUMP", "")
    assert moved and out.startswith("TRANSITION:floor_3:52")
