#!/usr/bin/env python3
"""Regression test for the test-harness bug fixed 2026-12-08.

test_full_game_escape.py's main() used to do `failures += test_arrival_contract()`,
but those functions return None on success and a list of failure strings on
failure. `None + int` raised:

    TypeError: unsupported operand type(s) for +=: 'int' and 'NoneType'

so `python3 tests/test_full_game_escape.py` crashed before it ever ran the
Francis or Gunness routes -- while pytest reported "4 passed", because pytest
ignores return values.

This test pins the contract: every test_* function in the escape test must
return None (pass) or a list (fail), and main() must count them.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import test_full_game_escape as esc


def test_count_normalises_none():
    assert esc._count(None) == 0
    assert esc._count([]) == 0
    assert esc._count(["a", "b"]) == 2
    assert esc._count(3) == 3


def test_test_functions_return_none_or_list():
    """No test function may return a bare int -- that is the bug."""
    for name in ("test_arrival_contract",
                 "test_repl_uses_the_same_dispatcher",
                 "test_francis_escapes",
                 "test_gunness_escapes"):
        fn = getattr(esc, name)
        result = fn()
        assert result is None or isinstance(result, list), (
            "%s returned %r; expected None (pass) or list of failures"
            % (name, result))


def test_main_runs_without_raising():
    """main() must complete and report PASS, not raise TypeError."""
    assert esc.main() is None


def test_main_reports_failure_count():
    """A deliberately broken check must make main() count a failure."""
    original = esc.test_arrival_contract
    try:
        esc.test_arrival_contract = lambda: ["synthetic failure"]
        assert esc._run("arrival contract", esc.test_arrival_contract) == 1
    finally:
        esc.test_arrival_contract = original


if __name__ == "__main__":
    failures = 0
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            try:
                fn()
                print("PASS %s" % name)
            except AssertionError as exc:
                failures += 1
                print("FAIL %s: %s" % (name, exc))
    print()
    print("%d failure(s)" % failures)
    sys.exit(1 if failures else 0)
