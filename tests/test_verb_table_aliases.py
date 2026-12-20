"""Test the source verb table's alias groups.

Source of truth: DATA rows 2100/2110, pixel-exact
(audit/FLOORS_1_5_SOURCE_HANDLERS.md).  The listing dispatches on the
verb INDEX, and the index codes are shared by groups of verbs:

    code 2 -> DROP, PUT, GIVE, PAY
    code 3 -> CLIMB, GO, ENTER

GIVE and ENTER are in the source's verb table (both pixel-verified) and
were absent from the remake.  They are ALIASES of already-implemented
behaviour, so the fix is the alias map, not new mechanics.

Run with:  python3 tests/run_all.py
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from kidnapped import VERB_ALIASES, apply_verb_alias, GameRunner


def test_all_27_source_verbs_are_known():
    """Every verb in DATA 2100 must be reachable in the remake."""
    source_verbs = [
        "GET", "TAKE", "DROP", "PUT", "GIVE", "PAY", "CLIMB", "GO",
        "ENTER", "OPEN", "READ", "CHECK", "WATCH", "PRESS", "PUSH",
        "TAPE", "TIE", "LIGHT", "MAKE", "GLUE", "INFLATE", "SHOOT",
        "KNIT", "DRINK", "POUR", "PLAY", "THROW",
    ]
    assert len(source_verbs) == 27, "DATA 2100 has 27 ordinary verbs"

    # The 4 special-cased verbs live in the parser at listing line 390,
    # not in the DATA table.  They are handled per-floor.
    specials = {"LOOK", "JUMP", "SWIM", "WAIT"}

    # A verb is "reachable" if it is dispatched directly by some floor
    # engine, or mapped by the alias table to one that is.
    import importlib
    dispatched = set()
    for floor in range(1, 10):
        mod = importlib.import_module("floors.floor_%d" % floor)
        src = open(mod.__file__).read()
        for v in source_verbs + list(specials):
            if ('"%s"' % v) in src or ("'%s'" % v) in src:
                dispatched.add(v)

    missing = []
    for v in source_verbs:
        target = apply_verb_alias(v)
        if v in dispatched or target in dispatched:
            continue
        missing.append(v)
    assert not missing, "source verbs unreachable in remake: %r" % (missing,)
    print("   all 27 source verbs reachable")


def test_alias_groups():
    """GIVE aliases to the code-2 group; ENTER to the code-3 group."""
    assert apply_verb_alias("GIVE") == "DROP", "GIVE is code 2, with DROP"
    assert apply_verb_alias("ENTER") == "GO", "ENTER is code 3, with GO"
    assert apply_verb_alias("PUT") == "DROP", "PUT is code 2, with DROP"
    # Ordinary verbs pass through unchanged.
    for v in ("GET", "OPEN", "CLIMB", "DROP", "GO"):
        assert apply_verb_alias(v) == v, "%s must pass through unchanged" % v
    print("   alias groups correct")


def test_give_enter_are_not_refused():
    """GIVE and ENTER must not produce 'You can't do that here.'"""
    gr = GameRunner()
    for verb, noun in (("GIVE", "DOLLAR"), ("ENTER", "DOOR")):
        text, transitioned, escaped = gr.send(verb, noun)
        t = (text or "").upper()
        assert "CAN'T DO THAT HERE" not in t, (
            "%s %s was refused: %r" % (verb, noun, text))
        assert "DON'T KNOW HOW TO DO THAT" not in t, (
            "%s %s was unknown: %r" % (verb, noun, text))
    print("   GIVE/ENTER are dispatched, not refused")


def test_alias_map_covers_both_missing_verbs():
    """Guard against the alias map silently losing a verb."""
    assert "GIVE" in VERB_ALIASES
    assert "ENTER" in VERB_ALIASES
    print("   alias map intact")


def main():
    tests = [
        test_all_27_source_verbs_are_known,
        test_alias_groups,
        test_give_enter_are_not_refused,
        test_alias_map_covers_both_missing_verbs,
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
