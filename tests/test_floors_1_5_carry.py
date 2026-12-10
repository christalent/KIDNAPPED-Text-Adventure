#!/usr/bin/env python3
"""
The source's seven carry slots, and the GET/DROP search scope, on floors 1-5.

Two rules from the listing are checked here.

1. THE CARRY CAP.  The source's GET (printed 480) scans the seven carry
   slots C$(1..7) for a free one:

       PRINT"OK!":FOR K=1 TO 7:IF C$(K)="" THEN C$(K)=A$(J)
                  :GOSUB3500::H(K)=J:A$(J)="":A(J)=0:GOTO5000 ELSE NEXT

   The loop has no overflow branch, so a full inventory makes the GET fall
   out into the ordinary verb dispatch chain, which has no GET branch of
   its own and lands on printed 1000:

       PRINT"YOU CAN'T DO THAT NOW."

   The port reproduces that message (floors/carry.py: CARRY_FULL_MESSAGE).
   The item stays where it is: the source's GET never removes A$(J) when
   it fails to find a free slot.

2. THE SEARCH SCOPE.  The same printed 480 ends the pick-up with
   A$(J)="":A(J)=0 - a carried item is REMOVED FROM THE WORLD ARRAY.
   The world array is what GET searches, so an item the player already
   carries is no longer "here" and a second GET is refused with the
   port's "You don't see that here.".  Before this fix the port built the
   GET search pool out of the room's items PLUS the player's inventory,
   so a second GET of the same thing printed "You pick up the ..." again.

   DROP (printed 500) scans the carry slots and nothing else:

       FOR J=1 TO 7:IF E$<>RIGHT$(C$(J),3)ELSE520

   so DROP only ever finds what the player is carrying; anything else
   gets printed 510's refusal, which the port words as
   "You aren't carrying that.".

The floor-1 KEY is a special case worth its own test: it is not an item
in the listing at all but is worked loose from the piano, so a second
GET KEY must neither duplicate it nor trip the carry cap.

Run:  python3 -m pytest tests/test_floors_1_5_carry.py -q
      python3 tests/test_floors_1_5_carry.py
"""

import importlib
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from floors.carry import CARRY_SLOTS, CARRY_FULL_MESSAGE

# The message the player sees when all seven carry slots are full.
FULL = "YOU CAN'T DO THAT NOW."
assert CARRY_FULL_MESSAGE == FULL, CARRY_FULL_MESSAGE
assert CARRY_SLOTS == 7, CARRY_SLOTS


class State:
    """Minimal GameState stand-in compatible with the floor engines.

    Copied from tests/test_floors_1_5_walkthrough.py so that this file
    stands on its own and does not import another test module.
    """

    def __init__(self, location, floor):
        self.location = location
        self.inventory = []
        self.floor = floor
        self.alive = True
        self.game_over = False
        self.dark = False
        self.flashlight_on = False
        self.turns = 0
        self.game_time = "10:00 PM"
        self.power_out = False
        self.elevator_fixed = False

    def add_item(self, item):
        if item not in self.inventory:
            self.inventory.append(item)

    def remove_item(self, item):
        if item in self.inventory:
            self.inventory.remove(item)


def make_engine(floor, location, inventory=()):
    """Build one floor engine standing in the given room."""
    mod = importlib.import_module("floors.floor_%d" % floor)
    cls = getattr(mod, "Floor%dEngine" % floor)
    state = State(location, floor)
    state.inventory = list(inventory)
    engine = cls(state)
    engine.on_enter()
    state.location = location
    return state, engine


def cmd(engine, verb, noun):
    """Run one command and return its message."""
    text, _ = engine.handle_command(verb, noun)
    return text


# The takeable item each floor starts with, and the room it lies in.
# (ITEM_ROOMS in each floor module; the item is in the room's initial
# item list and is not fixed scenery.)
FLOOR_TAKEABLE = {
    1: (63, "LONG ROPE"),
    2: (58, "PAPER CUP"),
    3: (56, "JAR OF FLUID"),
    4: (47, "BOOK"),
    5: (40, "KNITTING NEEDLES"),
}

# Floors whose takeable room holds nothing else, so a second GET of the
# same item finds nothing at all.  Floor 3's room 56 holds BOTH jars and
# the source matches GET on the first three letters ("JAR"), so a second
# GET there takes the OTHER jar - see test_floor3_second_get_refuses.
UNAMBIGUOUS_FLOORS = (1, 2, 4, 5)

# Seven junk items to fill the carry slots.  Distinct first three and
# last three letters, so no junk item can be confused with another by
# the source's three-letter matching.
JUNK = [
    "ALPHA BOLT",
    "BRAVO NUT",
    "CHARLIE SCREW",
    "DELTA WEDGE",
    "ECHO FILE",
    "FOXTROT GEAR",
    "GOLF SPOKE",
]


# ---------------------------------------------------------------------
# Floor 5: the carry cap, room 40, KNITTING NEEDLES.
# ---------------------------------------------------------------------
def test_floor5_full_inventory_refuses_get():
    state, engine = make_engine(5, 40, JUNK)
    assert len(state.inventory) == CARRY_SLOTS
    text = cmd(engine, "GET", "KNITTING NEEDLES")
    assert text == FULL, text
    # The needles are still in the room and were not picked up.
    assert "KNITTING NEEDLES" in engine._room_items[40], engine._room_items[40]
    assert "KNITTING NEEDLES" not in state.inventory, state.inventory


def test_floor5_dropping_one_item_frees_a_slot():
    state, engine = make_engine(5, 40, JUNK)
    text = cmd(engine, "DROP", "ALPHA BOLT")
    assert text == "You drop the ALPHA BOLT.", text
    assert "ALPHA BOLT" not in state.inventory, state.inventory
    assert len(state.inventory) == CARRY_SLOTS - 1
    # Now there is a free slot, so the GET succeeds.
    text = cmd(engine, "GET", "KNITTING NEEDLES")
    assert text == "You pick up the KNITTING NEEDLES.", text
    assert "KNITTING NEEDLES" in state.inventory, state.inventory
    assert "KNITTING NEEDLES" not in engine._room_items[40]


def test_floor5_second_get_is_refused():
    state, engine = make_engine(5, 40)
    text = cmd(engine, "GET", "KNITTING NEEDLES")
    assert text == "You pick up the KNITTING NEEDLES.", text
    # The source removes the item from the world array when it is taken,
    # so the second GET no longer finds it.
    text = cmd(engine, "GET", "KNITTING NEEDLES")
    assert text == "You don't see that here.", text
    assert state.inventory.count("KNITTING NEEDLES") == 1, state.inventory


def test_floor5_drop_of_an_item_not_held_is_refused():
    state, engine = make_engine(5, 40)
    text = cmd(engine, "DROP", "KNITTING NEEDLES")
    assert text == "You aren't carrying that.", text
    # The item is still lying in the room; a refused DROP takes nothing.
    assert "KNITTING NEEDLES" in engine._room_items[40]
    assert "KNITTING NEEDLES" not in state.inventory


def test_floor5_retaking_a_carried_item_never_trips_the_cap():
    state, engine = make_engine(5, 40)
    assert cmd(engine, "GET", "KNITTING NEEDLES") == "You pick up the KNITTING NEEDLES."
    # Fill the remaining six slots.
    state.inventory.extend(JUNK[:CARRY_SLOTS - 1])
    assert len(state.inventory) == CARRY_SLOTS
    # A repeat GET of something already carried must not report a full
    # inventory: the source finds the existing carry slot first.
    text = cmd(engine, "GET", "KNITTING NEEDLES")
    assert text != FULL, text
    assert state.inventory.count("KNITTING NEEDLES") == 1, state.inventory


# ---------------------------------------------------------------------
# The same three checks on every floor that has a takeable item.
# ---------------------------------------------------------------------
def test_carry_cap_holds_on_every_floor():
    for floor, (room, item) in sorted(FLOOR_TAKEABLE.items()):
        state, engine = make_engine(floor, room, JUNK)
        text = cmd(engine, "GET", item)
        assert text == FULL, (floor, text)
        assert item in engine._room_items[room], (floor, engine._room_items[room])
        assert item not in state.inventory, (floor, state.inventory)


def test_second_get_is_refused_on_every_floor():
    for floor in UNAMBIGUOUS_FLOORS:
        room, item = FLOOR_TAKEABLE[floor]
        state, engine = make_engine(floor, room)
        text = cmd(engine, "GET", item)
        assert text == "You pick up the %s." % item, (floor, text)
        text = cmd(engine, "GET", item)
        assert text == "You don't see that here.", (floor, text)
        assert state.inventory.count(item) == 1, (floor, state.inventory)


def test_drop_of_an_item_not_held_is_refused_on_every_floor():
    for floor, (room, item) in sorted(FLOOR_TAKEABLE.items()):
        state, engine = make_engine(floor, room)
        text = cmd(engine, "DROP", item)
        assert text == "You aren't carrying that.", (floor, text)
        assert item not in state.inventory, (floor, state.inventory)
        assert item in engine._room_items[room], (floor, engine._room_items[room])


def test_retaking_a_carried_item_never_trips_the_cap_on_every_floor():
    for floor in UNAMBIGUOUS_FLOORS:
        room, item = FLOOR_TAKEABLE[floor]
        state, engine = make_engine(floor, room)
        assert cmd(engine, "GET", item) == "You pick up the %s." % item, floor
        state.inventory.extend(JUNK[:CARRY_SLOTS - 1])
        assert len(state.inventory) == CARRY_SLOTS
        text = cmd(engine, "GET", item)
        assert text != FULL, (floor, text)
        assert state.inventory.count(item) == 1, (floor, state.inventory)


# ---------------------------------------------------------------------
# Floor 3's room 56 holds two jars and the source matches GET on the
# first three letters, so the second GET takes the OTHER jar.  What must
# hold is that the jar already carried is never handed out twice.
# ---------------------------------------------------------------------
def test_floor3_second_get_refuses():
    state, engine = make_engine(3, 56)
    assert cmd(engine, "GET", "JAR OF FLUID") == "You pick up the JAR OF FLUID."
    assert cmd(engine, "GET", "JAR OF YELLOW SOLUTION") == \
        "You pick up the JAR OF YELLOW SOLUTION."
    text = cmd(engine, "GET", "JAR OF FLUID")
    assert text == "You don't see that here.", text
    assert state.inventory.count("JAR OF FLUID") == 1, state.inventory
    assert state.inventory.count("JAR OF YELLOW SOLUTION") == 1, state.inventory


def test_floor3_reget_with_a_full_inventory_refuses_not_full():
    # Both jars are gone from the room, so a further GET finds nothing.
    # It must not be reported as a full inventory: the cap is only hit
    # when there is something in the room to pick up.
    state, engine = make_engine(3, 56)
    assert cmd(engine, "GET", "JAR OF FLUID") == "You pick up the JAR OF FLUID."
    assert cmd(engine, "GET", "JAR OF YELLOW SOLUTION") == \
        "You pick up the JAR OF YELLOW SOLUTION."
    state.inventory.extend(JUNK[:CARRY_SLOTS - 2])
    assert len(state.inventory) == CARRY_SLOTS
    text = cmd(engine, "GET", "JAR OF FLUID")
    assert text == "You don't see that here.", text
    assert state.inventory.count("JAR OF FLUID") == 1, state.inventory
    assert state.inventory.count("JAR OF YELLOW SOLUTION") == 1, state.inventory


# ---------------------------------------------------------------------
# Floor 1's KEY: worked loose from the piano, so it is not in the
# listing's item list at all.  A second GET KEY must not duplicate it.
# ---------------------------------------------------------------------
def test_floor1_key_is_never_duplicated():
    state, engine = make_engine(1, 63)
    text = cmd(engine, "GET", "KEY")
    assert "key loose from the piano" in text, text
    assert state.inventory.count("KEY") == 1, state.inventory
    # The second GET finds no KEY (it was never a room item) and must
    # neither duplicate it nor report a full inventory.
    text = cmd(engine, "GET", "KEY")
    assert text != FULL, text
    assert state.inventory.count("KEY") == 1, state.inventory


def test_floor1_key_pickup_respects_the_carry_cap():
    state, engine = make_engine(1, 63, JUNK)
    text = cmd(engine, "GET", "KEY")
    assert text == FULL, text
    assert "KEY" not in state.inventory, state.inventory


def test_floor1_carry_cap_holds_for_a_room_item():
    state, engine = make_engine(1, 63, JUNK)
    text = cmd(engine, "GET", "LONG ROPE")
    assert text == FULL, text
    assert "LONG ROPE" in engine._room_items[63], engine._room_items[63]
    assert "LONG ROPE" not in state.inventory, state.inventory


# ---------------------------------------------------------------------
# Script entry point: run every check and report.
# ---------------------------------------------------------------------
def main():
    failures = []
    tests = sorted(
        (name, obj) for name, obj in globals().items()
        if name.startswith("test_") and callable(obj))
    for name, test in tests:
        try:
            test()
        except AssertionError as exc:
            failures.append((name, exc))
            print("FAIL  %s: %s" % (name, exc))
        except Exception as exc:  # pragma: no cover - defensive
            failures.append((name, exc))
            print("ERROR %s: %r" % (name, exc))
        else:
            print("PASS  %s" % name)
    print("")
    if failures:
        print("CARRY TESTS: FAIL (%d of %d failed)"
              % (len(failures), len(tests)))
        return 1
    print("CARRY TESTS: PASS (%d checks)" % len(tests))
    return 0


if __name__ == "__main__":
    sys.exit(main())
