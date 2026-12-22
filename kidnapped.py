#!/usr/bin/env python3
"""
KIDNAPPED! — Main Game Engine
A Python port of the classic text adventure by Peter Kirsch (1980).
Manages floor transitions, global state, and command routing.
"""

import sys
import importlib
import argparse

# The source's carry limit is house-wide; it lives in floors/carry.py so
# the floor modules can share it without importing this one.
from floors.carry import CARRY_SLOTS, CARRY_FULL_MESSAGE, carry_full


class GameState:
    def __init__(self, floor=9):
        self.location = 1
        self.inventory = []
        self.floor = floor
        self.game_over = False
        self.alive = True
        self.pm_scared = False
        # Source JK: 1 = transformed into Mr. Hyde (printed 982).
        # Printed 8000 tests it on EVERY descent, so it cannot live on
        # a floor engine's own flags dict - that is discarded at
        # transition.
        self.hyde = False

    # The source has exactly seven carry slots:
    #   printed 480  FOR K=1 TO 7:IF C$(K)="" THEN C$(K)=A$(J):...
    #   printed 394  PRINT"YOU ARE CARRYING:":FOR K=1 TO 7:PRINT...C$(K)
    # and when all seven are full the GET falls out of printed 480 into
    # the verb dispatch chain, which has no GET branch, and lands on
    #   printed 1000  PRINT"YOU CAN'T DO THAT NOW.":GOTO390
    # so the item stays where it was and the game continues.
    # The constants live in floors/carry.py so the floor modules can
    # share them without importing this module.
    CARRY_SLOTS = CARRY_SLOTS
    CARRY_FULL_MESSAGE = CARRY_FULL_MESSAGE

    def add_item(self, item):
        # The source stores each item in a single slot, so taking the
        # same thing twice cannot stack two copies.  Dedupe here: the
        # test fakes already did this, and a mismatch between the fake
        # and the real GameState was masking double-adds.
        #
        # The seven-slot cap is enforced too: with every slot full the
        # source's GET finds no free slot and lands on printed 1000.
        if item in self.inventory:
            return False
        if len(self.inventory) >= self.CARRY_SLOTS:
            return False
        self.inventory.append(item)
        # No stdout side-effect: engine text has to flow through the
        # return path, which is what the darkness wrapper and the
        # transition logic read.  The floor's own GET text is returned
        # by the floor; what that text SHOULD be (printed 480) is still
        # open - see the note in floors/carry.py.
        return True

    def remove_item(self, item):
        if item in self.inventory:
            self.inventory.remove(item)

    def carrying_full(self, item=None):
        """True if a new item cannot be taken.

        Re-taking something already carried is not blocked: the
        source's C$(K) lookup finds the existing slot first, so it
        never needs a free one.
        """
        return carry_full(self, item)

    def show_inventory(self):
        if not self.inventory:
            print("You're carrying nothing.")
        else:
            print("You are carrying:")
            for item in self.inventory:
                print(f"  - {item}")


# Verb aliases, derived from the listing's verb table.
#
# Source of truth: DATA rows 2100/2110 (pixel-exact, see
# audit/FLOORS_1_5_SOURCE_HANDLERS.md).  The listing stores 27 ordinary
# verbs and dispatches on D(B), the verb INDEX.  The index codes are
# shared by groups of verbs, so several verbs share one handler:
#
#   code 2 -> DROP, PUT, GIVE, PAY
#   code 3 -> CLIMB, GO, ENTER
#
# GIVE and ENTER were therefore always reachable in the original, they
# just dispatch to the same handler as their code-group siblings.  The
# remake implements the code-2 behaviour under DROP/PUT and the code-3
# behaviour under GO/CLIMB, so the fix is the ALIAS, not a new mechanic.
#
# NOTE: "PAY" is deliberately NOT aliased to DROP.  On floor 6 the
# source uses PUT DOLLAR to buy string; PAY carries its own meaning
# and is handled per-floor where it matters.  GIVE is likewise kept
# distinct from DROP here because the source's GIVE handlers are the
# "hand something to a character" ones (PARSED_BASIC_SOURCE.txt:185,
# burglar drops the dollar), not the "put it down" ones.
#
# Applied globally, before dispatch, so it holds for all nine floors.
VERB_ALIASES = {
    # code 2 group
    "GIVE": "DROP",
    "PUT": "DROP",
    # code 3 group
    "ENTER": "GO",
    # GET / TAKE are the same action; floors 1-5 only dispatch on GET.
    "TAKE": "GET",
}

# Full direction words -> the letters every floor engine understands.
DIRECTION_WORDS = {
    "NORTH": "N", "SOUTH": "S", "EAST": "E",
    "WEST": "W", "UP": "U", "DOWN": "D",
}


def apply_verb_alias(verb):
    """Map a source verb onto the remake verb that implements it."""
    return VERB_ALIASES.get(verb, verb)


# ----------------------------------------------------------------------
# Source printed 400: unrecognised verbs.
#
#   400 FOR B=13 TO 39:F=LEN(B$(B)):IF LEFT$(A$,F)=B$(B) THEN 450
#       ELSE NEXT:PRINT"DON'T KNOW WHAT "CHR$(34)A$CHR$(34)" MEANS.":GOTO390
#
# The parser special-cases LOOK / JUMP / SWIM / WAIT (printed 390),
# the twelve direction words B$(1..12) (390/392), and I / *ORY (394)
# before it reaches 400.  So 400 is the fall-through ONLY for a verb
# that is not in any of those tables and not one of the 27 ordinary
# verbs B$(13..39); a known verb with no handler on this floor is NOT
# printed here - it falls through the verb-code dispatch chain to
# printed 1000 (or the floor's existing fallback).
#
# A$ is the whole typed input line, not just the verb word: printed 450
# computes D$=RIGHT$(A$,(LEN(A$)-F)-1), i.e. everything after the
# matched verb prefix minus the separating space (audit/FLOOR6_VERBATIM.md,
# line 450; the verb match at 400 is LEFT$(A$,F)=B$(B), a prefix test).
# The port splits verb/noun before dispatch, so send() reconstructs the
# phrase as "<VERB> <NOUN>" when a noun was typed.
SOURCE_VERB_TABLE = (
    "GET", "TAKE", "DROP", "PUT", "GIVE", "PAY", "CLIMB", "GO",
    "ENTER", "OPEN", "READ", "CHECK", "WATCH", "PRESS", "PUSH",
    "TAPE", "TIE", "LIGHT", "MAKE", "GLUE", "INFLATE", "SHOOT",
    "KNIT", "DRINK", "POUR", "PLAY", "THROW",
)
SOURCE_DIRECTIONS = (
    "N", "S", "E", "W", "U", "D",
    "NORTH", "SOUTH", "EAST", "WEST", "UP", "DOWN",
)
SOURCE_SPECIALS = ("LOOK", "JUMP", "SWIM", "WAIT", "I", "INV", "INVENTORY")
# Port-side spellings the floors accept for the source verbs/commands.
PORT_SYNONYMS = (
    "L", "X", "Z", "USE", "EXAMINE", "UNLOCK", "APPLY", "GRAB", "PICK",
    "PLACE", "VIEW", "DESCEND", "DISCARD", "FIX", "REPAIR", "BLOW", "FILL",
    "FIRE",
)
# Port-only verbs and prose are playability extras, OFF by default so the
# game plays as the 1980 listing does.  Enable with --fixed.
PLAYABILITY_EXTRAS = False

KNOWN_SOURCE_VERBS = frozenset(
    SOURCE_VERB_TABLE + SOURCE_DIRECTIONS + SOURCE_SPECIALS + PORT_SYNONYMS)

# Existing per-floor "known verb, no handler" fallback strings.  These
# stay untouched for known verbs; they only become the 400 message when
# the verb itself is unrecognised.
UNKNOWN_VERB_FALLBACKS = (
    "YOU CAN'T DO THAT NOW.",
    "You don't know how to do that.",
    "You can't do that.",
)


def unknown_verb_message(verb, noun=""):
    """Printed 400 wording, echoing A$ exactly as the source prints it."""
    phrase = verb if not noun else "%s %s" % (verb, noun)
    return "DON'T KNOW WHAT \"%s\" MEANS." % phrase


def is_unrecognised_verb(verb):
    """True when printed 400 would fire for this typed verb word.

    Printed 390/394 match LOOK/JUMP/SWIM/WAIT, the 12 directions and
    I/*ORY by exact string; printed 400 then matches each of the 27
    verbs B$(13..39) by PREFIX (LEFT$(A$,F)=B$(B)).  So a word that
    starts with a table verb is known to the source, even if it is
    longer than the table entry.
    """
    word = ((verb or "").strip().upper().split() or [""])[0]
    if not word:
        # Printed 390 accepts an empty A$; 400 would print it as unknown.
        return True
    if (word in SOURCE_DIRECTIONS or word in SOURCE_SPECIALS
            or word in PORT_SYNONYMS):
        return False
    return not any(word.startswith(b) for b in SOURCE_VERB_TABLE)


def load_floor_engine(floor_num):
    """Import and return the floor engine for the given floor number."""
    try:
        module = importlib.import_module(f"floors.floor_{floor_num}")
        engine_class_name = f"Floor{floor_num}Engine"
        engine_class = getattr(module, engine_class_name)
        return engine_class
    except (ImportError, AttributeError) as e:
        print(f"Error loading floor {floor_num}: {e}")
        return None


def get_floor_name(floor_num):
    """Return the theme name for a floor number."""
    themes = {
        9: "The Elevator and the Power Cut",
        8: "The Aquarium",
        7: "The Tool Crib and the Narrow Stairway",
        6: "The Ledges and the Vault",
        5: "The Fire and the Knitting",
        4: "The Pool and the Umbrella",
        3: "The Laboratory (Mr. Hyde)",
        2: "The Plant and the Flute",
        1: "Ground Floor — ESCAPE!",
    }
    return themes.get(floor_num, f"Floor {floor_num}")


def show_help():
    print("Commands:")
    print("  N/S/E/W/U/D  — Move (North/South/East/West/Up/Down)")
    print("  LOOK         — Look around the current room")
    print("  GET <item>   — Pick up an item")
    print("  DROP <item>  — Drop an item")
    print("  USE <item>   — Use an item")
    print("  OPEN <thing> — Open something")
    print("  EXAMINE <x>  — Examine something")
    print("  PUSH <x>     — Push a button or switch")
    print("  I / INV      — Show inventory")
    print("  HELP         — Show this help")
    print("  QUIT         — Quit the game")


def ensure_valid_location(engine, state):
    """Some floors' on_enter() leaves state.location outside their own room table.

    A direct '--floor N' start then lands the player nowhere. Pick the floor's
    own arrival room (or its lowest room) instead.
    """
    mod = sys.modules.get(type(engine).__module__)
    rooms = getattr(mod, "ROOMS", None) if mod else None
    if not rooms:
        return
    if getattr(state, "location", None) in rooms:
        return
    special = getattr(mod, "SPECIAL_ROOMS", {}) or {}
    candidates = [e["landing_room"] for e in special.values()
                   if isinstance(e, dict) and "landing_room" in e]
    candidates.append(min(rooms))
    for cand in candidates:
        if cand in rooms:
            state.location = cand
            return



class GameRunner:
    """Plays the game without the REPL.

    main() is a thin wrapper around this class, so a test can drive a
    whole route through the REAL dispatcher - the same transition
    handling, the same arrival rules - instead of re-implementing them
    and drifting away from the game.
    """

    def __init__(self, floor=9):
        self.state = GameState(floor=floor)
        engine_class = load_floor_engine(floor)
        if not engine_class:
            raise RuntimeError("could not load floor %d" % floor)
        self.engine = engine_class(self.state)
        self.engine.on_enter()
        ensure_valid_location(self.engine, self.state)
        self.escaped = False
        # Source PRINTs attached to GOTO8000 transitions (printed 700, 617,
        # 805).  Engines set last_transition_note on themselves; send()
        # lifts it here so the REPL can print it without altering the
        # bare TRANSITION:floor_N:room marker callers rely on.
        self.last_transition_note = ""

    # Source printed 8000: the descent message.
    DESCENT_MESSAGE = ("YOU MADE IT DOWN TO THE NEXT FLOOR BUT YOU DROP "
                       "ANYTHING YOU WERE CARRYING.")
    # Source printed 8000: what 8000 prints INSTEAD of descending when
    # JK=1 - the player is still Mr. Hyde and never took the antidote.
    ANTIDOTE_DEATH = "YOU FORGOT THE ANTIDOTE, FLUID POISONS YOU."

    def _drop_carried_on_descent(self):
        """Clear the player's inventory on a floor descent.

        Source printed 8000 clears the carry slots (C$(1..7)) and the
        held item slots 56-58 before the next floor loads.  The port's
        single inventory list stands in for all of those, so clearing it
        reproduces the source's behaviour.
        """
        inv = getattr(self.state, "inventory", None)
        if inv:
            inv.clear()
        for attr in ("elevator_fixed", "flashlight_on"):
            if hasattr(self.state, attr):
                setattr(self.state, attr, False)

    def render_display(self):
        """Render the current room WITHOUT charging a clock tick.

        Source printed 390: TM=TM+1 happens on every INPUT, i.e. on
        every PLAYER command.  The opening display and the post-descent
        display are not player commands, so they must not advance the
        clock - otherwise the REPL's TM drifts from GameRunner.send's TM
        for the same route.

        Not every floor exposes a _look() (floors 7 and 8 render through
        _describe_room), so the engine's own LOOK path is used and the
        single tick it charges is rolled back.
        """
        self.state.extras = getattr(self, "extras", PLAYABILITY_EXTRAS)
        engine = self.engine
        if hasattr(engine, "_look"):
            return engine._look()
        before = self._clock_value()
        result, _ = engine.handle_command("LOOK", "")
        self._set_clock_value(before)
        return result

    def tick_clock(self):
        """Charge one clock tick without running a command.

        Used for the port-only HELP command: the source charges a tick
        for every input (printed 390), so HELP advances the clock too.
        """
        engine = self.engine
        advance = getattr(engine, "_advance_time", None)
        if advance is not None:
            advance()
            return
        before = self._clock_value()
        engine.handle_command("LOOK", "")
        self._set_clock_value(before)

    def _clock_value(self):
        """The engine's current clock reading, whatever it calls it."""
        engine = self.engine
        for attr in ("_turn", "turns"):
            if hasattr(engine, attr):
                return getattr(engine, attr)
        return 0

    def _set_clock_value(self, value):
        """Restore a clock reading after a display-only command.

        Only the ENGINE's own clock is restored.  state.turns is a
        shared counter that floor 9 must not clobber with its local
        TM, so it is deliberately left untouched.
        """
        engine = self.engine
        if hasattr(engine, "_turn"):
            engine._turn = value
        if hasattr(engine, "turns"):
            engine.turns = value

    def send(self, verb, noun=""):
        """Run one command.

        Returns (text, transitioned, escaped).  A transition either
        hands the player to the next floor or ends the game.
        """
        # Source printed 390: IF DT=2 THEN 720 - once the game is over,
        # the next input ends the game rather than being dispatched.
        # The REPL loop stopped on game_over, but send() itself did not,
        # so a caller could keep playing a dead game.
        if getattr(self.state, "game_over", False):
            return ("You're dead. The game is over.", False, False)

        extras = getattr(self, "extras", PLAYABILITY_EXTRAS)
        self.state.extras = extras
        _w = ((verb or "").strip().upper().split() or [""])[0]
        if not extras and _w in PORT_SYNONYMS:
            # Port-only verb: the source has no table entry -> printed 400.
            # Printed 390 still ran TM=TM+1 before 400 rejected it.
            if hasattr(self.engine, "_advance_time"):
                self.engine._advance_time()
            return (unknown_verb_message((verb or "").strip().upper(),
                                         (noun or "").strip().upper()),
                    False, False)

        self.last_transition_note = ""
        if hasattr(self.engine, "last_transition_note"):
            self.engine.last_transition_note = ""

        _raw_verb = (verb or "").upper().strip()
        _raw_noun = (noun or "").upper().strip()
        verb = apply_verb_alias(_raw_verb)
        # Full direction words (NORTH, GO NORTH) -> the letters engines know.
        if verb in DIRECTION_WORDS and not _raw_noun:
            verb, noun = "GO", DIRECTION_WORDS[verb]
        elif verb == "GO" and _raw_noun in DIRECTION_WORDS:
            noun = DIRECTION_WORDS[_raw_noun]
        _res = self.engine.handle_command(verb, noun)
        if _res is None:
            result, transition = "YOU CAN'T DO THAT NOW.", False
        else:
            result, transition = _res

        # Source printed 400: an unrecognised verb is not in any parser
        # table and never reaches a handler; it prints
        # DON'T KNOW WHAT "<A$>" MEANS.  A known verb whose handler is
        # missing on this floor keeps the floor's existing fallback
        # (printed 1000 or the engine's own wording).
        if (isinstance(result, str)
                and result.strip().upper() in
                [m.upper() for m in UNKNOWN_VERB_FALLBACKS]
                and is_unrecognised_verb(_raw_verb)):
            result, transition = unknown_verb_message(_raw_verb,
                                                      _raw_noun), False

        if not transition:
            return result, False, False

        # Source handlers PRINT a message before GOTO8000 (printed 700
        # ELEVATOR GOES DOWN!, 617 YOU SLIDE THROUGH HOLE IN FLOOR,
        # 805 YOU FLOAT DOWN ONE FLOOR).  Engines keep the bare
        # TRANSITION marker and put the message in last_transition_note;
        # send() lifts it onto the runner, never into the marker text.
        _note = getattr(self.engine, "last_transition_note", "") or ""
        if hasattr(self.engine, "last_transition_note"):
            self.engine.last_transition_note = ""

        target_floor = None
        landing_room = None
        if isinstance(result, str) and result.startswith("TRANSITION:floor_"):
            try:
                _pf, _pr = result[len("TRANSITION:"):].split(":", 1)
                target_floor = int(_pf.split("_")[1])
                landing_room = int(_pr)
            except (ValueError, IndexError):
                target_floor = None

        next_floor = target_floor if target_floor is not None else self.state.floor - 1
        if next_floor < 1:
            # Floor 1's front door: the game is won.
            self.last_transition_note = _note
            self.escaped = True
            return result, True, True

        # ------------------------------------------------------------------
        # Source printed 8000 (audit/FLOOR6_VERBATIM.md:71-73):
        #   8000 I(38)=0:G(1)=0:IF JK=1 THEN
        #     PRINT"YOU FORGOT THE ANTIDOTE, FLUID POISONS YOU.":GOTO7200
        #     ELSE BR=0:FL=FL-1:PRINT"YOU MADE IT DOWN TO THE NEXT FLOOR
        #     BUT YOU DROP ANYTHING YOU WERE CARRYING.":...
        #
        # Every descent in the original goes through 8000, and 8000
        # clears the carry slots (C$(1..7)) and the held items 56-58
        # (KEY / FLASHLIGHT / TAPE).  So the player arrives on the next
        # floor empty-handed, and is told so.
        #
        # This applies to EVERY floor transition, not just floor 9's
        # elevator - the rule lives in the source's shared transition
        # handler.  Applied here in the one place all transitions pass
        # through.
        # ------------------------------------------------------------------
        # Printed 8000 tests JK BEFORE it clears the carry slots:
        #   8000 I(38)=0:G(1)=0:IF JK=1 THEN PRINT"YOU FORGOT THE
        #   ANTIDOTE, FLUID POISONS YOU.":GOTO7200 ELSE BR=0:FL=FL-1:...
        # JK=1 is the transformed Mr. Hyde state (floor 3, printed 982);
        # the yellow SOLUTION (printed 980) is the antidote and reverts
        # it.  The only way off floor 3 is the slide in room 57, and the
        # steel door in room 55 needs Hyde's strength (printed 616/620),
        # so the player is necessarily Hyde on the way to the slide and
        # must drink the antidote first or die here.
        #
        # The leaving floor's own line ("ELEVATOR GOES DOWN!") is printed
        # before GOTO8000, so it comes first either way.
        note = getattr(self.engine, "last_transition_note", "")
        note = note + "\n" if note else ""
        if getattr(self.state, "hyde", False):
            from floors.traps import DEATH_7200, DEATH_7300
            self.state.alive = False
            self.state.game_over = True
            # Printed 617 prints the slide note BEFORE GOTO8000, and 8000
            # then tests JK=1 and prints the antidote death.  So the note
            # still appears even when the Hyde descent kills the player.
            _parts = []
            if _note:
                _parts.append(_note)
            _parts.extend((self.ANTIDOTE_DEATH, DEATH_7200, DEATH_7300))
            self.last_transition_note = _note
            return ("\n".join(_parts), False, False)

        self.descent_text = self.DESCENT_MESSAGE
        self._drop_carried_on_descent()

        engine_class = load_floor_engine(next_floor)
        if not engine_class:
            raise RuntimeError("floor %d not implemented" % next_floor)

        self.state.floor = next_floor
        if landing_room is not None:
            self.state.location = landing_room
        self.engine = engine_class(self.state)
        self.engine.on_enter()
        ensure_valid_location(self.engine, self.state)
        self.last_transition_note = _note
        return result, True, False


def main():
    parser = argparse.ArgumentParser(description="KIDNAPPED! text adventure")
    parser.add_argument("--floor", type=int, default=9,
                        help="Starting floor (1-9, default: 9)")
    parser.add_argument("--fixed", action="store_true",
                        help="Playability extras: port-only verbs (USE, "
                             "EXAMINE, UNLOCK...) and descriptive messages")
    args = parser.parse_args()

    print("=" * 60)
    print("KIDNAPPED!")
    print("A text adventure by Peter Kirsch (1980)")
    print("Python port by Lemmy (AI assistant)")
    print("=" * 60)
    print()
    source_opening = args.floor == 9 and not args.fixed
    if not source_opening:
        print("You wake up in a strange building. You must escape.")
        print("Floor by floor, room by room — find the exits!")
    print("Type HELP for commands.")
    print()

    try:
        runner = GameRunner(floor=args.floor)
        runner.extras = args.fixed
    except RuntimeError as exc:
        print(f"FATAL: {exc}")
        return
    state = runner.state

    if not source_opening:
        print(f"\n=== Floor {state.floor}: {get_floor_name(state.floor)} ===\n")

    # Source printed 390: TM=TM+1 happens on every INPUT, i.e. on every
    # PLAYER command.  The opening display is not a player command, so
    # it must not advance the clock - otherwise the REPL's TM drifts from
    # GameRunner.send's TM for the same route, and a route that is
    # lethal in the source survives in the REPL.
    #
    # The display is produced through the engine so it is identical to
    # what a LOOK command would print, then the clock is rolled back by
    # the one tick that LOOK charged.  Rolling back is done here rather
    # than by calling a private _look() because not every floor exposes
    # one (floors 7 and 8 render through _describe_room).
    print(runner.render_display())

    while not state.game_over:
        print()
        try:
            cmd = input("WHAT DO YOU WANT TO DO? ").strip()  # printed 390: PRINT"...";:INPUTA$ - bare INPUT adds "? "
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if not cmd:
            continue

        parts = cmd.upper().split()
        verb = parts[0]
        noun = " ".join(parts[1:]) if len(parts) > 1 else ""

        # Parse direction shortcuts
        if verb in ("N", "S", "E", "W", "U", "D"):
            noun = verb
            verb = "GO"

        # Built-in commands
        if verb in ("QUIT", "Q", "EXIT"):
            print("Goodbye!")
            break
        if verb in ("HELP", "H", "?"):
            show_help()
            # HELP is a port-only command, but the source charges a tick
            # for every input (printed 390: TM=TM+1 before dispatch), so
            # it advances the clock too.  Without this the REPL and
            # GameRunner.send disagree about TM for the same route.
            runner.tick_clock()
            continue
        if verb in ("INV", "INVENTORY", "I"):
            # Route INV through the engine so it charges a tick like
            # every other command.  The engine already handles INV.
            # The source charges TM for every input (printed 390).
            result, _, _ = runner.send("INV", "")
            print(result)
            continue

        # Pass to the floor engine, through the real dispatcher
        prev_floor = state.floor
        try:
            result, transitioned, escaped = runner.send(verb, noun)
        except RuntimeError as exc:
            print(f"FATAL: {exc}")
            state.game_over = True
            break
        if not (isinstance(result, str) and result.startswith("TRANSITION:")):
            print(result)
        if runner.last_transition_note:
            print(runner.last_transition_note)

        # Handle floor transition
        if transitioned:
            if escaped:
                print("\n" + "=" * 60)
                print("CONGRATULATIONS! You escaped the building!")
                print("=" * 60)
                state.game_over = True
                break

            print(runner.descent_text)
            _word = "Descending to" if state.floor < prev_floor else "Ascending to"
            print(f"\n=== {_word} Floor {state.floor}... ===\n")
            print(f"\n=== Floor {state.floor}: {get_floor_name(state.floor)} ===\n")
            # The arrival display is not a player command, so it does
            # not charge a clock tick (source printed 390).
            print(runner.render_display())

    print("\nThanks for playing KIDNAPPED!")


if __name__ == "__main__":
    main()
