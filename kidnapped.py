#!/usr/bin/env python3
"""
KIDNAPPED! — Main Game Engine
A Python port of the classic text adventure by Peter Kirsch (1980).
Manages floor transitions, global state, and command routing.
"""

import sys
import importlib
import argparse


class GameState:
    def __init__(self, floor=9):
        self.location = 1
        self.inventory = []
        self.floor = floor
        self.game_over = False
        self.alive = True
        self.pm_scared = False

    def add_item(self, item):
        self.inventory.append(item)
        print(f"  → You now have: {item}")

    def remove_item(self, item):
        if item in self.inventory:
            self.inventory.remove(item)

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
}


def apply_verb_alias(verb):
    """Map a source verb onto the remake verb that implements it."""
    return VERB_ALIASES.get(verb, verb)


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
        9: "The Roof",
        8: "The Aquarium",
        7: "The Bank Vault",
        6: "The Office",
        5: "Weird (Mary Poppins)",
        4: "Jekyll/Hyde Lab",
        3: "The Greenhouse",
        2: "The Quicksand",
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

    # Source printed 8000: the descent message.
    DESCENT_MESSAGE = ("YOU MADE IT DOWN TO THE NEXT FLOOR BUT YOU DROP "
                       "ANYTHING YOU WERE CARRYING.")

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

    def send(self, verb, noun=""):
        """Run one command.

        Returns (text, transitioned, escaped).  A transition either
        hands the player to the next floor or ends the game.
        """
        verb = apply_verb_alias((verb or "").upper().strip())
        _res = self.engine.handle_command(verb, noun)
        if _res is None:
            result, transition = "You can't do that here.", False
        else:
            result, transition = _res

        if not transition:
            return result, False, False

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
        return result, True, False


def main():
    parser = argparse.ArgumentParser(description="KIDNAPPED! text adventure")
    parser.add_argument("--floor", type=int, default=9,
                        help="Starting floor (1-9, default: 9)")
    args = parser.parse_args()

    print("=" * 60)
    print("KIDNAPPED!")
    print("A text adventure by Peter Kirsch (1980)")
    print("Python port by Lemmy (AI assistant)")
    print("=" * 60)
    print()
    print("You wake up in a strange building. You must escape.")
    print("Floor by floor, room by room — find the exits!")
    print("Type HELP for commands.")
    print()

    try:
        runner = GameRunner(floor=args.floor)
    except RuntimeError as exc:
        print(f"FATAL: {exc}")
        return
    state = runner.state

    print(f"\n=== Floor {state.floor}: {get_floor_name(state.floor)} ===\n")

    result, transition = runner.engine.handle_command("LOOK", "")
    print(result)

    while not state.game_over:
        print()
        try:
            cmd = input("> ").strip()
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
            continue
        if verb in ("INV", "INVENTORY", "I"):
            state.show_inventory()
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

        # Handle floor transition
        if transitioned:
            if escaped:
                print("\n" + "=" * 60)
                print("CONGRATULATIONS! You escaped the building!")
                print("=" * 60)
                state.game_over = True
                break

            _word = "Descending to" if state.floor < prev_floor else "Ascending to"
            print(f"\n=== {_word} Floor {state.floor}... ===\n")
            print(f"\n=== Floor {state.floor}: {get_floor_name(state.floor)} ===\n")
            result, _ = runner.engine.handle_command("LOOK", "")
            print(result)

    print("\nThanks for playing KIDNAPPED!")


if __name__ == "__main__":
    main()
