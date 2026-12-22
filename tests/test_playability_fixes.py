"""Regression tests for bugs found by playing through the real game loop.

Run with:  python3 tests/run_all.py
"""

import os
import subprocess
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO)

from kidnapped import GameRunner  # noqa: E402


def play(floor, *commands, room=None):
    """Send commands; return (runner, text of the last one)."""
    runner = GameRunner(floor)
    if room is not None:
        runner.state.location = room
    text = ""
    for command in commands:
        verb, _, noun = command.partition(" ")
        text = runner.send(verb, noun)[0]
    return runner, text


def test_inventory_command_works_in_the_repl():
    for floor in range(1, 10):
        for spelling in ("I", "INV", "INVENTORY"):
            p = subprocess.run(
                [sys.executable, "kidnapped.py", "--floor", str(floor)],
                input=spelling + "\nQUIT\n", cwd=REPO,
                capture_output=True, text=True, timeout=60)
            assert p.returncode == 0, (floor, spelling, p.stderr)
            assert "Goodbye!" in p.stdout, (floor, spelling, p.stdout)


def test_stairs_only_work_in_the_staircase():
    for floor, staircase in ((5, 44), (2, 62)):
        rooms = sys.modules[
            type(GameRunner(floor).engine).__module__].ROOMS
        for room in rooms:
            for command in ("GO STAIRS", "CLIMB STAIRS"):
                runner, _ = play(floor, command, room=room)
                expected = floor - 1 if room == staircase else floor
                assert runner.state.floor == expected, (floor, room, command)


ROPE_READY = ("GET ROPE", "GET KEY", "E", "GET BOOK", "TIE ROPE",
              "THROW ROPE")


def test_tightrope_without_reading_the_book_is_fatal():
    runner, text = play(1, *ROPE_READY, "CLIMB ROPE")
    assert "YOU DON'T KNOW HOW TO WALK A TIGHTROPE" in text
    assert runner.state.game_over and not runner.state.alive


def test_tightrope_after_reading_the_book():
    runner, _ = play(1, *ROPE_READY, "READ BOOK", "CLIMB ROPE")
    assert runner.state.location == 65
    runner.send("GO", "ROPE")
    assert runner.state.location == 64


def test_tightrope_cannot_be_reached_from_the_lounge():
    runner, _ = play(1, *ROPE_READY, "READ BOOK", "W", "CLIMB ROPE")
    assert runner.state.location == 63
    assert not runner.state.game_over


def test_dollar_dropped_in_the_vault_can_be_recovered():
    for noun in ("DOLLAR", "MONEY"):
        runner, _ = play(6, "GET GUN", room=30)
        runner.state.location = 35
        runner.send("GET", "DOLLAR")
        assert "DOLLAR" not in runner.engine.get_room(35)["items"]
        assert "Things here" not in runner.send("LOOK")[0]
        runner.send("DROP", "DOLLAR")
        assert runner.send("LOOK")[0].count("DOLLAR") == 1
        runner.send("GET", noun)
        assert runner.state.inventory.count("DOLLAR") == 1
        assert "The money is gone." == runner.send("GET", noun)[0]


def test_full_direction_words_match_the_letters_on_every_floor():
    words = {"N": "NORTH", "S": "SOUTH", "E": "EAST", "W": "WEST"}
    for floor in range(1, 10):
        for letter, word in words.items():
            want, _ = play(floor, "GO " + letter)
            for command in (word, "GO " + word):
                got, _ = play(floor, command)
                assert got.state.location == want.state.location, (
                    floor, command)


def test_take_is_get():
    runner, _ = play(5, "TAKE YARN", room=39)
    assert "BALL OF YARN" in runner.state.inventory


if __name__ == "__main__":
    import traceback

    _tests = [(n, f) for n, f in sorted(globals().items())
              if n.startswith("test_") and callable(f)]
    _failed = 0
    for _name, _func in _tests:
        try:
            _func()
            print("PASS " + _name)
        except Exception:
            _failed += 1
            print("FAIL " + _name)
            traceback.print_exc()
    sys.exit(1 if _failed else 0)
