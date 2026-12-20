"""Native-raster punctuation resolutions (audit/PUNCT_RESOLUTION_2026-12-20.md)."""
import glob
import os
import sys
from types import SimpleNamespace

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "floors"))

from floors import floor_1, floor_4, floor_6, floor_8, floor_9

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_7300_terminator_is_period():
    expected = "TO TRY AGAIN YOU'LL HAVE TO START OVER FROM THE 9TH FLOOR."
    assert floor_6.VAULT_DEATH_7300 == expected
    assert floor_8.DEATH_7300 == expected
    assert floor_9.ELECTROCUTION_DEATH_7300 == expected
    engine = object.__new__(floor_4.Floor4Engine)
    engine.state = SimpleNamespace(alive=True, game_over=False)
    out = engine._swim_death("YOU DON'T KNOW HOW TO SWIM!")
    assert out.splitlines()[-1] == expected
    assert not out.splitlines()[-1].endswith('FLOOR,"')


CASES = [
    (floor_1, floor_1.Floor1Engine, "SMALL BOOK",
     "TITLE OF BOOK: HOW TO WALK A TIGHTROPE"),
    (floor_4, floor_4.Floor4Engine, "BOOK",
     "TITLE OF BOOK: HOW TO SWIM"),
]


def test_474_book_title_colon():
    for floor, engine, has_arg, title in CASES:
        _check_474(engine, has_arg, title)


def _check_474(engine, has_arg, title):
    dummy = SimpleNamespace(
        flags={},
        _has=lambda item: item == has_arg,
        _orig__v_read=lambda noun, loc: ("fallback", False),
    )
    text, ok = engine._v_read(dummy, "BOOK", 0)
    assert (text, ok) == (title, False)
    assert "TITLE OF BOOK: HOW TO " in text
    assert "BOOK;" not in text


def test_480_ok_has_no_trailing_space():
    # Pixel grid on page 2 puts the closing quote in the cell immediately after "!".
    for path in glob.glob(os.path.join(ROOT, "floors", "*.py")):
        with open(path, encoding="utf-8") as fh:
            src = fh.read()
        assert '"OK! "' not in src, path
        assert "'OK! '" not in src, path
    assert floor_1.Floor1Engine is not None


if __name__ == "__main__":
    test_7300_terminator_is_period()
    test_474_book_title_colon()
    test_480_ok_has_no_trailing_space()
    print("ALL TESTS PASSED")
