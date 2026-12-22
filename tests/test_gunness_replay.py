"""Replay the Gunness walkthrough through the real dispatcher.

Gunness's solution (Jacob Gunness, Sept 2004, via CASA's Classic
Adventures Solution Archive) is a prose walkthrough, one "Floor N:"
section per floor.  It is an INDEPENDENT witness to the Francis/Atari
solution: if both published walkthroughs drive the remake to the
street with zero refused commands, the floor implementations agree
with the published game.

The small parser below reads the walkthrough straight from
archive/solutions, so the test needs nothing outside this repository.

Run with:  python3 tests/run_all.py
"""

import os
import re
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO)

SOLUTION = os.path.join(REPO, "archive", "solutions", "sol_gunness.txt")


def _parse():
    """Return [{"floor_label": int, "cmd": str}, ...] in walkthrough order."""
    with open(SOLUTION, encoding="utf-8") as fh:
        text = fh.read()
    text = text[text.index("Floor 9:"):text.index("Jacob Gunness \u2013")]
    # Comments are parenthesised and may wrap across lines.
    text = re.sub(r"\([^()]*\)", " ", text)
    cmds = []
    pieces = re.split(r"Floor (\d):", text)
    for label, body in zip(pieces[1::2], pieces[2::2]):
        for raw in body.split(","):
            cmd = " ".join(raw.split())
            if cmd:
                cmds.append({"floor_label": int(label), "cmd": cmd})
    return cmds


def test_parser_extracts_all_nine_floors():
    """The walkthrough must yield commands for every floor 9..1."""
    cmds = _parse()
    assert cmds, "parser returned no commands"
    labels = set(c["floor_label"] for c in cmds)
    for f in range(1, 10):
        assert f in labels, "floor %d missing from parsed walkthrough" % f
    print("   parsed %d commands across floors %s"
          % (len(cmds), sorted(labels, reverse=True)))


def test_parser_strips_cross_line_comments():
    """Comments wrapping a line break must not become commands."""
    cmds = _parse()
    for c in cmds:
        assert "(" not in c["cmd"], "comment leaked into command: %r" % c["cmd"]
        assert ")" not in c["cmd"], "comment leaked into command: %r" % c["cmd"]
    print("   no comment fragments leaked into commands")


def test_gunness_replay_escapes_with_no_refusals():
    """The whole walkthrough must run clean and reach the street."""
    from kidnapped import GameRunner

    cmds = _parse()
    gr = GameRunner()
    refusals = []
    escaped_at = None

    for i, c in enumerate(cmds):
        parts = c["cmd"].split(None, 1)
        verb = parts[0].upper()
        noun = parts[1].upper() if len(parts) > 1 else ""
        text, transitioned, escaped = gr.send(verb, noun)
        t = (text or "").upper()
        if "CAN'T DO THAT HERE" in t or "DON'T KNOW HOW TO DO THAT" in t:
            refusals.append((i, c["cmd"], text))
        if escaped:
            escaped_at = i
            break

    assert not refusals, "refused commands: %r" % (refusals[:5],)
    assert escaped_at is not None, (
        "walkthrough did not escape; stopped at floor %d loc %d"
        % (gr.state.floor, gr.state.location))
    assert gr.state.floor == 1, "escaped from the wrong floor: %d" % gr.state.floor
    print("   escaped at command #%d with %d commands, 0 refusals"
          % (escaped_at, len(cmds)))


def main():
    tests = [
        test_parser_extracts_all_nine_floors,
        test_parser_strips_cross_line_comments,
        test_gunness_replay_escapes_with_no_refusals,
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
