"""
KIDNAPPED! - Floor 9: The Elevator Hallway (starting floor)

Ground truth: FLOOR9_AUDIT_2026-11-03.md - pixel-derived room and item
tables read from KIDNAPPED_Original.pdf (SoftSide, Dec 1980), reconciled
against two published walkthroughs (sol_gunness.txt, sol_atari.txt) and
Garry Francis's 2015 floor map. Every move of both walkthroughs replays
cleanly on the table below. Do not trust KIDNAPPED.BAS, PARSED_BASIC_SOURCE.txt,
SPEC.md or the earlier version of this file - the PDF OCR layer reads a
printed 4 as a 1, and the old port had rooms 13-17 filed here.

Floor 9 = global rooms 1-11 ONLY.

  room  description                                  exits
    1   J$ "IN A HALLWAY."                    W=4  N=2  E=8  S=7
    2   N$ "IN AN OFFICE."                    N=3           S=1
    3      "IN A CLOSET."                                  S=2
    4   J$ "IN A HALLWAY."                    N=5  E=1     S=6
    5   N$ "IN AN OFFICE."                                S=4
    6      "IN A RESTROOM."                       N=4
    7   N$ "IN AN OFFICE."                                N=1
    8   J$ "IN A HALLWAY."                    W=1  N=9     S=10
    9      "IN AN ELEVATOR."                              S=8
   10      "IN A MAINTENANCE ROOM."             N=8
   11      "IN A CRAWLSPACE ON TOP OF THE ELEVATOR."    D=9

Items:
    room 2   PAPER NOTE, DESK(scenery), CHAIR
    room 3   LONG BROOM
    room 5   TV SET(scenery), CLOCK(scenery)
    room 6   GRAFFITI ON WALL(scenery)
    room 7   OPEN WINDOW(scenery), KEY ON KEY CHAIN (fish it down with the BROOM)
    room 9   TRAP DOOR IN CEILING(scenery), DOWN BUTTON(scenery)
    room 10  CABINET(scenery) hiding FLASHLIGHT and TAPE
    room 11  ENDS OF 2 'LIVE' WIRES(scenery)

What this floor is actually about (all port prose, the room and item
names are the magazine's):
  1. GET CHAIR (room 2) and GET LONG BROOM (room 3).
  2. Fish the KEY ON KEY CHAIN off the ledge outside the window in room 7
     with the LONG BROOM.
  3. Unlock the CABINET in room 10 with that key; take the FLASHLIGHT
     and the TAPE.
  4. Carry the CHAIR into the elevator (room 9), DROP it under the
     TRAP DOOR IN CEILING and CLIMB CHAIR to reach the crawlspace (room 11).
  5. The ends of two LIVE WIRES are live until 11 PM; after that the
     power is out and TAPE WIRES repairs the elevator.
  6. Press the DOWN BUTTON in room 9 to descend to floor 8, room 13.

Room 1 is a HALLWAY, not the elevator - the elevator is room 9.
The CABINET is in room 10 (the maintenance room), not in room 1.
The BROOM is in room 3 (the closet).

Note: room 12 ("ON A VERY NARROW LEDGE.") is deliberately NOT here. It is
a verb-only special room: it is on no map and in neither walkthrough.
"""

import math
from floors.carry import carry_full, CARRY_FULL_MESSAGE

FLOOR_NUMBER = 9
NEXT_FLOOR_DOWN = 8

# --------------------------------------------------------------------
# Verb-linked room pairs. The up-link from the elevator (9) to the
# crawlspace (11) is a verb transition (CLIMB CHAIR), not a directional
# exit, so room 11 carries D=9 while room 9 carries no matching U.
# Declared here so the generic map tests can tell a deliberate
# verb link apart from a missing reverse exit.
# --------------------------------------------------------------------
VERB_LINK_PAIRS = {(9, 11), (11, 9)}

# Items that sit behind the CABINET in room 10 until it is unlocked.
CABINET_CONTENTS = ("FLASHLIGHT", "ELECTRIC TAPE")

# --------------------------------------------------------------------
# Room table - pixel-derived, see FLOOR9_AUDIT_2026-11-03.md sec. 2/3
# --------------------------------------------------------------------
ROOMS = {
    1: {
        "name": "IN A HALLWAY.",
        "desc": (
            "A bare corridor, office carpet gone tacky with age. Four "
            "doorways open off it and the ceiling is a low grey grid. "
            "Nobody has dusted this hallway in years."
        ),
        "exits": {"W": 4, "N": 2, "E": 8, "S": 7},
        "items": [],
    },
    2: {
        "name": "IN AN OFFICE.",
        "desc": (
            "A small office. A DESK with a pad of paper on it, a CHAIR "
            "pushed back from the desk, and a stale smell of old coffee."
        ),
        "exits": {"N": 3, "S": 1},
        "items": ["PAPER NOTE", "DESK", "CHAIR"],
    },
    3: {
        "name": "IN A CLOSET.",
        "desc": (
            "A narrow janitor's closet. Coats hang from a rail, a shelf "
            "holds a bucket, and a LONG BROOM leans in the corner."
        ),
        "exits": {"S": 2},
        "items": ["LONG BROOM"],
    },
    4: {
        "name": "IN A HALLWAY.",
        "desc": (
            "Another corridor, older than the first. The lights here are "
            "frozen on and buzz faintly. Doors lead north, east and south."
        ),
        "exits": {"N": 5, "E": 1, "S": 6},
        "items": [],
    },
    5: {
        "name": "IN AN OFFICE.",
        "desc": (
            "An office with the lights off. A TV SET sits on a stand, its "
            "screen dark, and a CLOCK on the wall."
        ),
        "exits": {"S": 4},
        "items": ["TV SET", "CLOCK"],
    },
    6: {
        "name": "IN A RESTROOM.",
        "desc": (
            "A restroom. Two stalls, a row of sinks, and something "
            "scratched into the tile: GRAFFITI ON WALL."
        ),
        "exits": {"N": 4},
        "items": ["GRAFFITI ON WALL"],
    },
    7: {
        "name": "IN AN OFFICE.",
        "desc": (
            "An office whose OPEN WINDOW has been forced. Cold night air "
            "comes through it. A narrow ledge runs below the window."
        ),
        "exits": {"N": 1},
        "items": ["OPEN WINDOW", "KEY ON KEY CHAIN"],
        "special_desc": (
            "A KEY ON KEY CHAIN glints on the ledge outside the window, "
            "just out of reach."
        ),
    },
    8: {
        "name": "IN A HALLWAY.",
        "desc": (
            "A service hallway ending in a dead end of damp concrete. "
            "One way leads back west, one north, one south."
        ),
        "exits": {"W": 1, "N": 9, "S": 10},
        "items": [],
    },
    9: {
        "name": "IN AN ELEVATOR.",
        "desc": (
            "The elevator car, dead and dark. A DOWN BUTTON is set into "
            "the wall panel, and there is a TRAP DOOR IN CEILING above "
            "the light fixture."
        ),
        "exits": {"S": 8},
        "items": ["TRAP DOOR IN CEILING", "DOWN BUTTON"],
    },
    10: {
        "name": "IN A MAINTENANCE ROOM.",
        "desc": (
            "A maintenance room of shelves, pipe and paint cans. A CABINET "
            "is bolted to the wall, its door shut tight."
        ),
        "exits": {"N": 8},
        "items": ["CABINET", "FLASHLIGHT", "ELECTRIC TAPE"],
    },
    11: {
        "name": "IN A CRAWLSPACE ON TOP OF THE ELEVATOR.",
        "desc": (
            "A crawlspace on top of the elevator car. Dust, dead cabling "
            "and the ends of two WIRES sticking out of a junction box, "
            "sparking."
        ),
        "exits": {"D": 9},
        # Source printed 830 sets A$(12)="TAPED WIRES" when the taping
        # succeeds, so the noun in this room is RENAMED by the puzzle.
        # Floor9Engine.TAPED_WIRES_ITEM carries the post-taping name.
        "items": ["ENDS OF 2 'LIVE' WIRES"],
    },
}


class Floor9Engine:
    """Engine for Floor 9 - the elevator hallway (starting floor)."""

    # ------------------------------------------------------------------
    # Time / midnight mechanic.
    #
    # The ends of the two live wires in room 11 carry current, and the
    # magazine's check reads (source n=830, native pixels):
    #   IF D(B)<>9 THEN 850 ELSE IF A=11 IF E$="RES" IF TM<23 THEN
    #     PRINT"YOU'RE ELECTROCUTED!":GOTO7200 ELSE IF I(57)=1 THEN ...
    # So the wires are live while TM is below 23, and safe from TM=23 on.
    # The clock the player can read is n=690: TI=INT(TM/2), displayed as
    # "<TI> P.M." or "PAST MIDNIGHT" once TI>12.
    # ------------------------------------------------------------------
    # Source line 390 (audit/F15_SOURCE_LINES.json n=390):
    #   ONERRORGOTO3000:C=0:TM=TM+1:PRINT:PRINT"WHAT DO YOU WANT TO DO";...
    #   -> TM is incremented once per command.
    # Source line 1050 (native pixels, page 4 left column; NOT in the
    # audit corpus - transcribed here from the raster):
    #   1050 PRINT"3 HOURS PASS":TM=TM+5:GOTO390
    #   -> WAIT advances TM by 5 (on top of the +1 from line 390) and
    #      announces "3 HOURS PASS". This is the only other place the
    #      listing assigns TM.
    # Source line 690 (n=690):
    #   IFE$="OCK"IFA=5PRINT"TIME: ";:TI=INT(TM/2):IFTI>12THEN
    #     PRINT"PAST MIDNIGHT":GOTO5000ELSEPRINTTT"P.M.":GOTO5000
    #   -> the clock display is derived: TI = INT(TM/2).
    # Source line 830 (n=830):
    #   IF D(B)<>9 THEN 850 ELSE IF A=11 IF E$="RES" IF TM<23 THEN
    #     PRINT"YOU'RE ELECTROCUTED!":GOTO7200 ELSE IF I(57)=1 THEN
    #     EF=1:A$(12)="TAPED WIRES":H$(12)=A$(12):GOTO4900 ELSE
    #     PRINT"WIRES FALL APART AGAIN":GOTO5000
    #   -> the live-wire test is TM<23 (native pixels read "IFTM<23";
    #      the corpus entry n=830 transcribes it as "IF M<23", which drops
    #      the leading T. See FLOOR9_CLOCK_SOURCE_TRUTH_2026-12-06.md).
    #
    # TM starts at -2: printed 220 (PDF-verified 2026-12-22) is
    #   220 A=1:G=1:FL=9:TM=-2:J$="IN A HALLWAY.":N$="IN AN OFFICE."...
    # TI = INT(TM/2) is the hour of day.
    #
    # This is what makes both published solutions work:
    #   Francis  - 21st command is TAPE WIRES, preceded by one WAIT:
    #               TM = 20 + 1(wait cmd) + 5(wait bonus) = 26  -> safe.
    #               Without the WAIT, TM would be 21 -> electrocuted.
    #   Gunness  - 29th command is TAPE WIRES, no WAIT:
    #               TM = 29  -> safe.
    # The WAIT in Francis's route is therefore not flavour; it is the
    # step that gets TM past 23.
    TM_LIMIT = 23                # source: IF TM<23 THEN ELECTROCUTED
    TM_LIMIT_STRICT = True       # True = lethal while TM < 23
    WAIT_TM_BONUS = 5            # source n=1050: TM=TM+5
    WAIT_MESSAGE = "3 HOURS PASS"  # source n=1050

    # ------------------------------------------------------------------
    # Item aliases for fuzzy verb/noun matching
    # ------------------------------------------------------------------
    _NOUN_ALIASES = {
        "PAPER NOTE": "PAPER NOTE",
        "NOTE": "PAPER NOTE",
        "DESK": "DESK",
        "CHAIR": "CHAIR",
        "LONG BROOM": "LONG BROOM",
        "BROOM": "LONG BROOM",
        "TV": "TV SET",
        "TV SET": "TV SET",
        "CLOCK": "CLOCK",
        "GRAFFITI": "GRAFFITI ON WALL",
        "GRAFFITI ON WALL": "GRAFFITI ON WALL",
        "WALL": "GRAFFITI ON WALL",
        "OPEN WINDOW": "OPEN WINDOW",
        "WINDOW": "OPEN WINDOW",
        "KEY": "KEY ON KEY CHAIN",
        "KEY ON KEY CHAIN": "KEY ON KEY CHAIN",
        "KEY ON A KEY CHAIN": "KEY ON KEY CHAIN",
        "KEYCHAIN": "KEY ON KEY CHAIN",
        "DOWN BUTTON": "DOWN BUTTON",
        "BUTTON": "DOWN BUTTON",
        "PUSH BUTTON": "DOWN BUTTON",
        "TRAP DOOR": "TRAP DOOR IN CEILING",
        "TRAP DOOR IN CEILING": "TRAP DOOR IN CEILING",
        "CABINET": "CABINET",
        "FLASHLIGHT": "FLASHLIGHT",
        "LAMP": "FLASHLIGHT",
        "LIGHT": "FLASHLIGHT",
        # Source printed 461 creates the item as "ELECTRIC TAPE":
        #   ELSEIF E$="APE" AND CT=0 THEN J=57:A$(J)="ELECTRIC TAPE":...
        # so "ELECTRIC TAPE" is the canonical name.  The short forms
        # stay as aliases so both spellings work at the parser.
        "ELECTRIC TAPE": "ELECTRIC TAPE",
        "TAPE": "ELECTRIC TAPE",
        "ELECTRICAL TAPE": "ELECTRIC TAPE",
        # NOTE: no SLEEPING PILL alias here.  The pill is a floor-8
        # object (room 16) and lives only on that floor.
        # Source DATA listing (KIDNAPPED_SOURCE_CORRECTED.txt:28) names
        # the object "ENDS OF 2 'LIVE' WIRES" - the quote marks are the
        # author's, marking the two wires as live.  The unquoted form
        # stays as an alias so both spellings parse.
        "ENDS OF 2 'LIVE' WIRES": "ENDS OF 2 'LIVE' WIRES",
        "ENDS OF 2 LIVE WIRES": "ENDS OF 2 'LIVE' WIRES",
        "WIRES": "ENDS OF 2 'LIVE' WIRES",
        "WIRE": "ENDS OF 2 'LIVE' WIRES",
        "LIVE WIRES": "ENDS OF 2 'LIVE' WIRES",
        # Source n=830 renames the room-12 noun to "TAPED WIRES" once
        # the taping succeeds; both names resolve to the same object.
        "TAPED WIRES": "ENDS OF 2 'LIVE' WIRES",
    }

    _NON_TAKEABLE = {
        "DESK", "TV SET", "CLOCK", "GRAFFITI ON WALL", "OPEN WINDOW",
        "TRAP DOOR IN CEILING", "DOWN BUTTON", "CABINET",
        "ENDS OF 2 'LIVE' WIRES",
    }

    def __init__(self, state):
        self.state = state
        # Puzzle state
        self.cabinet_open = False
        self._in_cabinet = set()
        self._opening = True
        self.tape_used = False
        self.elevator_fixed = False
        self._key_on_ledge = True
        self._broom_used_for_key = False
        # Per-room mutable items (start from the room table)
        self._room_items = self._init_room_items()
        # Time state
        # Source printed 220 (pixel-read 700 dpi, 2026-12-10):
        #   220 A=1:G=1:FL=9:TM=-2:J$=...  -> TM starts at -2, not 0.
        self._turn = -2
        self._dark = 0   # source DT: 1 = armed (next cmd -> POWER FAILURE), 2 = next cmd dies
        self._midnight_announced = False

    # ------------------------------------------------------------------
    # Item initialization
    # ------------------------------------------------------------------
    TAPED_WIRES_ITEM = "TAPED WIRES"

    def _has_tape(self):
        """True if the player is holding the ELECTRIC TAPE.

        The canonical inventory name is "ELECTRIC TAPE" (source printed
        461), but the parser accepts the short "TAPE" spelling, so both
        are accepted here.
        """
        inv = getattr(self.state, "inventory", [])
        return "ELECTRIC TAPE" in inv or "TAPE" in inv

    def _rename_room_item(self, room_id, old_name, new_name):
        """Rename an item in a room's live item list.

        Source n=830 rewrites A$(12) to "TAPED WIRES" when the wires are
        taped, so the noun the player sees changes with the puzzle state.
        """
        lst = self._room_items.get(room_id)
        if not lst:
            return
        for i, it in enumerate(lst):
            if it == old_name:
                lst[i] = new_name
                return

    def _init_room_items(self):
        """Runtime item lists: what the player can actually see right now.

        Two items are held back from the static table:
          - FLASHLIGHT and TAPE are behind the CABINET in room 10 until
            the cabinet is unlocked with the key.
          - the KEY ON KEY CHAIN is in room 7 but out of reach until the
            LONG BROOM is used to fish it down.
        """
        items = {}
        for rid, r in ROOMS.items():
            lst = list(r["items"])
            if rid == 10:
                for it in CABINET_CONTENTS:
                    if it in lst:
                        lst.remove(it)
            if rid == 7 and "KEY ON KEY CHAIN" in lst:
                lst.remove("KEY ON KEY CHAIN")
            items[rid] = lst
        return items

    # ------------------------------------------------------------------
    # Time / midnight helpers
    # ------------------------------------------------------------------
    def _current_time_str(self):
        """Source n=690: the clock display is TI = INT(TM/2).

        TM is the source's turn counter (n=390). TI is therefore the
        hour half-way between two turns; the source prints it bare,
        followed by " P.M.".
        """
        # NOTE: no modulo.  Source n=690 is TI=INT(TM/2) with no wrap,
        # and the same test gates the display: TI>12 -> "PAST MIDNIGHT".
        # A modulo would wrap TI=48 back to 0 and print "0 P.M." on a
        # clock that should read PAST MIDNIGHT, and would disagree with
        # _is_past_midnight() which has no modulo either.
        ti = math.floor(self._turn / 2)  # BASIC INT floors
        if ti > 12:
            return "PAST MIDNIGHT"
        return f"{ti} P.M."

    def _is_past_midnight(self):
        """Source n=690: PAST MIDNIGHT is printed when TI>12."""
        return math.floor(self._turn / 2) > 12

    def _advance_time(self, bonus=0):
        """Advance the source's clock variable TM.

        Source n=390: TM=TM+1 on every command.
        Source n=1050: TM=TM+5 on a WAIT (on top of the +1), which
        prints "3 HOURS PASS".
        """
        # NOTE: the engine's clock is the floor-local TM.  It is NOT
        # mirrored into state.turns: that is a shared counter, and
        # overwriting it with floor 9's TM would clobber whatever else
        # tracks turns.  Nothing reads it, so it is left alone.
        self._opening = False
        self._turn += 1 + bonus

    @property
    def wires_live(self):
        """Source n=830: IF TM<23 THEN PRINT"YOU'RE ELECTROCUTED!".

        Native pixels read "IFTM<23" (the corpus entry n=830 drops the
        leading T and reads "IF M<23"). TM is the source's half-hour
        counter (n=390), advanced by +1 per command and by +5 on a WAIT
        (n=1050), so the wires are live while TM<23 - that is, lethal
        early in the game - and safe once TM reaches 23.

        The published solutions both rely on this: Francis's route
        WAITs to push TM past 23 before tapping the wires, Gunness's
        reaches TM=29 on command count alone.
        """
        return self._turn < self.TM_LIMIT

    # ------------------------------------------------------------------
    # Room access
    # ------------------------------------------------------------------
    def get_room(self, rid):
        if rid not in ROOMS:
            return None
        r = dict(ROOMS[rid])
        r["id"] = rid
        r["items"] = list(self._room_items.get(rid, []))
        return r

    def on_enter(self):
        """Called when the player enters Floor 9 (game start)."""
        self.state.floor = FLOOR_NUMBER
        self.state.location = 1
        if not hasattr(self.state, "flashlight_on"):
            self.state.flashlight_on = False
        if not hasattr(self.state, "power_out"):
            self.state.power_out = False
        # Reset all per-floor state
        self.__init__(self.state)
        # __init__ resets the engine's own clock and room tables, so the
        # shared state attributes are refreshed AFTER it, not before -
        # otherwise the reset clobbers them again.

    # ------------------------------------------------------------------
    # Command dispatcher
    # ------------------------------------------------------------------
    POWER_FAILURE = "POWER FAILURE! IT'S TOO DARK TO SEE!"

    def handle_command(self, verb, noun=""):
        """Source printed 300/10/320/390 darkness rule wraps every command,
        including ones this floor does not parse (only a transition escapes it).

        300: IF DK=0 AND TM>24 THEN DT=1     (flashlight off after TM 24)
         10: ... ELSE IF DT=1 THEN 320
        320: PRINT CHR$(29)"POWER FAILURE! IT'S TOO DARK TO SEE!":DT=2:GOTO390
        390: ... INPUT A$:IF DT=2 THEN 7200

        Timeline (raster-verified 2026-12-15: TM>24, DT=2 THEN 7200, 320's
        GOTO390 re-prompts): the command that pushes TM past 24 completes
        and 300 arms DT=1 (_dark=1).  The NEXT command never dispatches -
        10 jumps to 320, which prints POWER FAILURE, sets DT=2 and
        re-prompts (_dark=2).  The command AFTER that dies at 7200.
        """
        from floors.traps import DEATH_7200, DEATH_7300
        if self._dark == 1:
            # Printed 10: DT=1 pre-empts dispatch -> 320.  The typed
            # command is swallowed; 390 prompts again with DT=2.
            self._advance_time()
            self._dark = 2
            return self.POWER_FAILURE, False
        if self._dark == 2:
            self._advance_time()
            for attr, val in (("alive", False), ("game_over", True)):
                try:
                    setattr(self.state, attr, val)
                except Exception:
                    pass
            return DEATH_7200 + "\n" + DEATH_7300, False
        res = self._handle_command_inner(verb, noun)
        if res is not None and res[1]:
            # A transition leaves floor 9 via GOTO8000 out of dispatch,
            # so printed 300 never sees that command.
            return res
        lit = getattr(self.state, "flashlight_on", False)
        if (self._dark == 0 and self._turn > 24 and not lit
                and getattr(self.state, "alive", True)
                and self.state.floor == FLOOR_NUMBER):
            # Printed 300: IF DK=0 AND TM>24 THEN DT=1.  Arms for the NEXT
            # command; this command's result stands.
            self._dark = 1
        return res

    def _handle_command_inner(self, verb, noun=""):
        verb = (verb or "").upper().strip()
        noun = (noun or "").upper().strip()
        if verb in ("TAKE", "GRAB", "PICK"):
            verb = "GET"
        if verb in ("PUT", "PLACE"):
            verb = "DROP"
        if verb in ("WATCH", "VIEW"):
            verb = "EXAMINE"

        loc = self.state.location

        # WAIT - advance the in-game clock without doing anything else
        if verb in ("WAIT", "Z"):
            # Source n=1050: PRINT"3 HOURS PASS":TM=TM+5:GOTO390
            self._advance_time(bonus=self.WAIT_TM_BONUS)
            # Source n=1050 prints only "3 HOURS PASS" and advances TM.
            # There is no power-cut event in the source: the wiring
            # puzzle is solved by tapping the wires after TM passes 23,
            # not by a scripted blackout.  The port's invented flicker
            # contradicted the room-5 description and the CLOCK, so it
            # is gone.
            # printed 1050: PRINT"3 HOURS PASS":TM=TM+5:GOTO390 - nothing else.
            return self.WAIT_MESSAGE, False

        # Every other action also advances time
        self._advance_time()

        # Movement - handle bare direction, full word, and "GO <dir>"
        d = self._parse_direction(verb, noun)
        if d is not None:
            if d == "D":
                return self._go_down()
            return self._go(d), False

        # Verb transitions
        if verb == "CLIMB" or (verb == "GO" and noun in (
                "CHAIR", "TRAP DOOR", "TRAP DOOR IN CEILING")):
            return self._climb(noun)

        if verb in ("LOOK", "L"):
            return self._look(), False
        if verb == "GET":
            return self._get(noun), False
        if verb == "DROP":
            return self._drop(noun), False
        if verb in ("USE", "APPLY"):
            return self._use(noun), False
        if verb in ("LIGHT", "SWITCH ON", "TURN ON"):
            # Both published walkthroughs say "LIGHT FLASHLIGHT".
            return self._use(noun), False
        if verb in ("TIE", "TAPE"):
            # The verb matters: "TAPE WIRES" tapes the wires, while
            # "TAPE CHAIR" is a refusal, not an electrocution.
            return self._use(noun or "ELECTRIC TAPE", verb_was_tape=True), False
        if verb in ("OPEN", "UNLOCK"):
            return self._open(noun), False
        if verb in ("EXAMINE", "READ", "X", "CHECK", "LOOK AT"):
            return self._examine(noun), False
        if verb in ("PUSH", "PRESS"):
            return self._push(noun)
        if verb in ("INVENTORY", "INV", "I"):
            return self._inventory(), False
        return "You can't do that.", False

    @staticmethod
    def _parse_direction(verb, noun):
        v = (verb or "").upper()
        n = (noun or "").upper()
        if v in ("N", "NORTH") or (v == "GO" and n in ("N", "NORTH")):
            return "N"
        if v in ("S", "SOUTH") or (v == "GO" and n in ("S", "SOUTH")):
            return "S"
        if v in ("E", "EAST") or (v == "GO" and n in ("E", "EAST")):
            return "E"
        if v in ("W", "WEST") or (v == "GO" and n in ("W", "WEST")):
            return "W"
        if v in ("U", "UP") or (v == "GO" and n in ("U", "UP")):
            return "U"
        if v in ("D", "DOWN") or (v == "GO" and n in ("D", "DOWN")):
            return "D"
        return None

    # ------------------------------------------------------------------
    # Movement
    # ------------------------------------------------------------------
    def _go(self, d):
        if not getattr(self.state, "extras", False):
            # Printed 392: B(B)=0 -> PRINT"YOU CAN'T MOVE THAT WAY."
            if d not in self.get_room(self.state.location)["exits"]:
                return "YOU CAN'T MOVE THAT WAY."
        r = self.get_room(self.state.location)
        if d not in r["exits"]:
            return self._blocked(d)
        dest = r["exits"][d]
        self.state.location = dest
        return self._look()

    def _blocked(self, d):
        """Message for a direction that does not exist from here."""
        if self.state.location == 9 and d == "U":
            return ("The TRAP DOOR IN CEILING is above your head, out of "
                    "reach. You'd need something to climb on.")
        # Source n=392: PRINT"YOU CAN'T MOVE THAT WAY.":GOTO390
        return "YOU CAN'T MOVE THAT WAY."

    def _go_down(self):
        """Handle 'D' / 'DOWN'."""
        r = self.get_room(self.state.location)
        if "D" not in r["exits"]:
            return self._blocked("D"), False
        self.state.location = r["exits"]["D"]
        return self._look(), False

    def _climb(self, noun):
        """Verb transition: CLIMB CHAIR in the elevator (room 9) -> room 11.

        The only way up is the trap door in the ceiling of the elevator
        car, and the only way to reach it is to stand on the CHAIR.
        """
        loc = self.state.location
        n = (noun or "").upper().strip()
        if not n:
            return "You can't climb that.", False
        if n[-3:] == "DGE" and loc == 7:
            # printed 610: IF E$="DGE" IF A=7 THEN PRINT"LEDGE BREAKS!":GOTO7200
            return self._electrocution_death("LEDGE BREAKS!"), False
        if n not in ("CHAIR", "TRAP DOOR", "TRAP DOOR IN CEILING"):
            return f"You can't climb the {n}.", False
        if loc != 9:
            return "There's nothing here to climb.", False
        # Source printed 618:
        #   IF A=9 IF E$="OOR" OR E$="AIR" IF I(3)=A THEN
        #     PRINT"YOU STEP ON THE CHAIR...":A=11:GOTO5000
        #   ELSE PRINT"YOU CAN'T REACH IT":GOTO5000
        #
        # I(3)=A is a LOCATION test: the chair must be HERE, in this
        # room, on the floor - not in your hands.  Standing on a chair
        # you are carrying is not a thing.
        chair_here = "CHAIR" in self._room_items.get(9, [])
        if not chair_here:
            return "YOU CAN'T REACH IT", False
        self.state.location = 11
        return ("YOU STEP ON THE CHAIR AND JUST MANAGE TO REACH THE TRAP DOOR\n"
                + self._look()), False  # printed 618, verbatim

    def _descend_to_floor_8(self):
        """PRESS BUTTON in the elevator (room 9) -> floor 8, room 13.

        Uses the codebase's cross-floor convention: a
        'TRANSITION:floor_N:room' marker with transition=True. The
        main engine drops to the next floor and calls its on_enter(),
        which puts the player in the landing room.

        Source printed 700:
            IF D(B)<>6 THEN 830 ELSE IF E$<>"TON" THEN 1000 ELSE
              IF A=9 IF EF=1 THEN PRINT"ELEVATOR GOES DOWN!":A=13:GOTO8000
        (No ELSE - PDF 2026-12-22.  EF=0 falls through to 730 NOTHING HAPPENS.)
        EF=1 is the "elevator fixed" flag, set by the taping in room 11.
        """
        self.last_transition_note = "ELEVATOR GOES DOWN!"  # printed 700
        return "TRANSITION:floor_8:13", True

    # ------------------------------------------------------------------
    # Look / inventory
    # ------------------------------------------------------------------
    def _look(self):
        loc = self.state.location
        r = self.get_room(loc)
        if not getattr(self.state, "extras", False):
            return self._source_display(r)
        desc = r["desc"]
        if loc == 10 and self.cabinet_open:
            desc = "A maintenance room of shelves, pipe and paint cans. The CABINET is open."
        lines = [f"**{r['name']}**", desc]
        if loc == 7 and self._key_on_ledge:
            lines.append(r.get("special_desc", ""))
        items = self._room_items.get(loc, [])
        if items:
            lines.append(f"Things here: {', '.join(items)}.")
        lines.append(f"Exits: {', '.join(r['exits'].keys())}.")
        return "\n".join(lines)

    def _source_display(self, room):
        """SoftSide 10-21, 300-376 and 386-387, with PRINT@50 on the first row."""
        directions = {"W": "WEST", "N": "NORTH", "E": "EAST",
                      "S": "SOUTH", "U": "UP", "D": "DOWN"}
        exits = [name for d, name in directions.items() if d in room["exits"]]
        heading = "YOU'RE " + room["name"]
        lines = [heading.ljust(50) + "FLOOR 9"]
        if exits:
            lines.append("SOME EXITS ARE:  " + " ".join(exits))
        lines.append("")

        # 370 lists room objects. The key and unopened supplies have
        # separate messages until taken. Dropped supplies are ordinary items.
        items = [item for item in room["items"] if item not in self._in_cabinet]
        if items:
            lines.append("THINGS YOU SEE HERE:")
            lines.extend("  " + item for item in items)
            lines.append("")

        if self._opening and room["id"] == 1:
            lines.extend([
                "YOU AWAKEN ON THE 9TH FLOOR OF A STRANGE",
                "BUILDING, OBVIOUSLY A KIDNAP VICTIM.  YOU ARE",
                "ALONE AT THE MOMENT AND MUST ESCAPE FROM THE",
                "BUILDING, FLOOR BY FLOOR",
            ])
        self._opening = False
        if room["id"] == 7:
            lines.append("YOU SEE A SMALL LEDGE OUTSIDE THE WINDOW")
            if self._key_on_ledge:
                lines.append("AND A SINGLE KEY ON A KEY CHAIN ON THE LEDGE")
        if room["id"] == 10:
            if "FLASHLIGHT" in self._in_cabinet:
                lines.append("A FLASHLIGHT IS THERE")
            if "ELECTRIC TAPE" in self._in_cabinet:
                lines.append("ELECTRICAL TAPE IS THERE")
        return "\n".join(lines).rstrip()

    def _inventory(self):
        inv = getattr(self.state, "inventory", [])
        if not inv:
            return "You're carrying nothing."
        # Printed 850: GOSUB1100 renames item 56 to "LIT FLASHLIGHT".
        if getattr(self.state, "flashlight_on", False):
            inv = ["LIT FLASHLIGHT" if i == "FLASHLIGHT" else i for i in inv]
        return "You are carrying: " + ", ".join(inv)

    # ------------------------------------------------------------------
    # GET / DROP
    # ------------------------------------------------------------------
    def _get(self, noun):
        loc = self.state.location
        t = self._NOUN_ALIASES.get(noun)
        if not t:
            return f"No '{noun}' here."

        # Items that can't be taken at all - even if their noun was
        # recognised by the alias map (CABINET, TRAP DOOR, scenery...).
        if t in self._NON_TAKEABLE:
            # Source printed 473: fixed scenery has a negative room number.
            return "BE REASONABLE NOW.  THAT'S IMPOSSIBLE."

        # KEY ON KEY CHAIN on the ledge outside the window in room 7
        #
        # Source printed 462 (FLOOR9_REVIEW_SONNET55_2026-12-08.md:158):
        #   IF A=7 IF KY=0 IF E$="KEY" IF I(?)<>1 THEN
        #     PRINT"YOUR ARM IS TOO SHORT TO REACH IT":GOTO5000
        #   ELSE J=58:A$(J)=E$...:I(58)=1:KY=1
        #
        # I(?)<>1 is the BROOM-held test: your arm cannot reach the key
        # unless you are HOLDING the LONG BROOM.  There is no separate
        # "USE BROOM" step in the original - the broom simply has to be
        # in your hand when you reach for the key.  The refusal message
        # is the source's, not the port's prose.
        if t == "KEY ON KEY CHAIN":
            if loc != 7:
                return f"No {t} here."
            if not self._key_on_ledge:
                return "The key is gone."
            has_broom = "LONG BROOM" in self.state.inventory
            if not has_broom:
                return "YOUR ARM IS TOO SHORT TO REACH IT."
            self._key_on_ledge = False
            self._broom_used_for_key = True
            self.state.add_item("KEY ON KEY CHAIN")
            if not getattr(self.state, "extras", False):
                return "OK!"  # 462 falls through to 480
            return ("You lean out the window and use the LONG BROOM to "
                    "hook the key chain off the ledge. It clatters into "
                    "your hand!")

        # Source printed 461 (audit/F15_SOURCE_LINES.json n=461):
        #   IF E$="GHT" OR E$="APE" IF A=10 IF C1=0 THEN
        #     PRINT"CABINET IS LOCKED":GOTO5000
        # The cabinet contents are hidden while C1=0, so asking for the
        # flashlight or the tape from the locked cabinet is refused with
        # the cabinet's own message, not "no such thing here".
        if loc == 10 and not self.cabinet_open and t in CABINET_CONTENTS:
            return "CABINET IS LOCKED"

        items = self._room_items.get(loc, [])
        if t not in items:
            return f"No {t} here."
        if carry_full(self.state, t):
            # Source printed 480: all seven carry slots are full, so the
            # GET finds no free slot, the item stays put, and the player
            # gets printed 1000.
            return CARRY_FULL_MESSAGE
        items.remove(t)
        self._in_cabinet.discard(t)
        self._room_items[loc] = items
        self.state.add_item(t)
        return "OK!"  # printed 480

    def _drop(self, noun):
        inv = getattr(self.state, "inventory", [])
        t = self._NOUN_ALIASES.get(noun)
        if not noun:
            return "Drop what?"
        if not t or t not in inv:
            return f"You're not carrying a {noun}."
        self.state.remove_item(t)
        self._room_items.setdefault(self.state.location, []).append(t)
        msg = f"You drop the {t}."
        # NOTE: the source has no "pill under the chair" event. SLEEPING
        # PILL is a floor-8 object (room 16) and lives only there.
        return msg

    # ------------------------------------------------------------------
    # DEATH
    # ------------------------------------------------------------------
    def _electrocution_death(self, message, extra=""):
        """GOTO7200 / GOTO7300 - the player is dead and the game is over.

        The source does not merely refuse to let you tape live wires:
        source line 830 jumps to 7200, which kills the player, and 7300
        then prints the restart text. Mirrors floor_6._vault_death.

        Returns the TEXT only; the caller wraps it in the (text, move)
        tuple the dispatcher expects.
        """
        try:
            self.state.alive = False
        except Exception:
            pass
        try:
            self.state.game_over = True
        except Exception:
            pass
        parts = [message]
        if extra:
            parts.append(extra)
        parts.append(ELECTROCUTION_DEATH_7300)
        return "\n".join(parts)

    # ------------------------------------------------------------------
    # USE
    # ------------------------------------------------------------------
    def _use(self, noun, verb_was_tape=False):
        loc = self.state.location
        inv = self.state.inventory
        norm = self._NOUN_ALIASES.get(noun, noun)

        # TAPE on the live wires (room 11) - the midnight puzzle core.
        #
        # The source dispatches on the WIRES noun (E$="RES" at printed
        # 830), so the noun matters: TAPE CHAIR must not be read as
        # "tape the live wires" and must certainly not electrocute the
        # player.  Only a wires noun (or bare TAPE, which the original
        # walkthroughs use) reaches the wire handler.
        wire_nouns = ("WIRES", "WIRE", "LIVE WIRES", "ENDS OF 2 LIVE WIRES",
                      "ENDS OF 2 'LIVE' WIRES",
                      "TAPED WIRES")
        tape_nouns = ("TAPE", "ELECTRIC TAPE", "ELECTRICAL TAPE", "ROLL OF TAPE")
        # The canonical inventory name is "ELECTRIC TAPE" (printed 461),
        # but the parser accepts the short "TAPE" too, so the inventory
        # check has to accept either spelling.
        # TAPE/TIE as a VERB: the noun decides what you are taping.
        # Only a wires noun (or bare "TAPE", which the original
        # walkthroughs use) reaches the wire handler.  A specific
        # non-wire noun is refused BEFORE the lethality test, so a
        # mistake like "TAPE CHAIR" can never electrocute the player.
        if verb_was_tape and noun and noun not in wire_nouns \
                and noun not in tape_nouns:
            if not self._has_tape():
                return "You don't have any tape."
            return f"You can't tape the {noun}."
        if norm == "TAPE" or noun in wire_nouns:
            # Source n=830 (audit/F15_SOURCE_LINES.json):
            #   IF D(B)<>9 THEN 850 ELSE IF A=11 IF E$="RES" IF TM<23 THEN
            #     PRINT"YOU'RE ELECTROCUTED!":GOTO7200 ELSE IF I(57)=1 THEN
            #     EF=1:A$(12)="TAPED WIRES":H$(12)=A$(12):GOTO4900 ELSE
            #     PRINT"WIRES FALL APART AGAIN":GOTO5000
            #
            # The lethality test comes FIRST - before the tape-inventory
            # check. Tapping live wires while they are energised kills
            # you whether or not you happen to be holding the tape.
            # The source never says "you don't have any tape"; it says
            # "WIRES FALL APART AGAIN" once the wires are dead and you
            # still have no tape.
            if loc == 11 and self.wires_live:
                return self._electrocution_death(
                    "YOU'RE ELECTROCUTED!", ELECTROCUTION_DEATH_7200)
            if not self._has_tape():
                if loc == 11 and not self.wires_live:
                    return "WIRES FALL APART AGAIN"
                return "You don't have any tape."
            if loc != 11:
                return "There are no live wires here to tape."
            if self.tape_used:
                return "The wires are already taped."
            self.tape_used = True
            self.elevator_fixed = True
            if hasattr(self.state, "elevator_fixed"):
                self.state.elevator_fixed = True
            # Source n=830: EF=1:A$(12)="TAPED WIRES":H$(12)=A$(12)
            # The room's wire noun is RENAMED, so from here on the
            # player sees "TAPED WIRES" rather than live wires.
            self._rename_room_item(11, "ENDS OF 2 'LIVE' WIRES",
                                   self.TAPED_WIRES_ITEM)
            if not getattr(self.state, "extras", False):
                return "OK!"  # printed 830 -> GOTO4900
            return ("You carefully wrap the electrical tape around the two "
                    "severed wires. The sparking stops. The elevator hums "
                    "to life - FIXED!")

        # KEY on the CABINET (room 10)
        if norm == "KEY ON KEY CHAIN":
            if loc == 10:
                return self._open_cabinet()
            return "Nothing here needs that key."

        if not getattr(self.state, "extras", False):
            # Faithful: only LIGHT FLASHLIGHT (printed 850) reaches here.
            # 850: IF A<13 IF E$="GHT" IF I(56)=1 ...DK=1:GOTO4900.
            # A failed test falls through to printed 1000.
            if norm == "FLASHLIGHT" and "FLASHLIGHT" in inv:
                self.state.flashlight_on = True
                return "OK!"
            return "YOU CAN'T DO THAT NOW."

        # FLASHLIGHT toggle
        if norm == "FLASHLIGHT":
            if "FLASHLIGHT" not in inv:
                return "You don't have a flashlight."
            self.state.flashlight_on = not getattr(self.state, "flashlight_on", False)
            if self.state.flashlight_on:
                return "Click. The flashlight cuts the darkness."
            return "Click. The flashlight clicks off."

        # LONG BROOM - its main use is fishing the key off the ledge
        if norm == "LONG BROOM":
            if "LONG BROOM" not in inv and loc != 3:
                return "You don't have a broom."
            if loc == 7:
                self._broom_used_for_key = True
                return ("You fish the LONG BROOM out the window and hook "
                        "the key chain toward you. It's within reach now - "
                        "try GET KEY.")
            return "You wave the LONG BROOM around. It doesn't help here."

        if norm == "CHAIR":
            return ("You set the CHAIR down. From here the TRAP DOOR IN "
                    "CEILING is just about within reach.")

        if not noun:
            return "Use what?"
        return f"Can't use the {noun}."

    def _open_cabinet(self):
        """Unlock the CABINET in room 10 and reveal its contents."""
        if "KEY ON KEY CHAIN" not in self.state.inventory:
            return "The cabinet is locked. You need a key."
        if self.cabinet_open:
            return "The cabinet is already open."
        self.cabinet_open = True
        self._add_cabinet_items()
        return "CABINET'S OPEN"  # printed 625, verbatim

    def _add_cabinet_items(self):
        """Reveal FLASHLIGHT and TAPE inside the cabinet in room 10."""
        room10 = self._room_items.setdefault(10, [])
        for it in CABINET_CONTENTS:
            if it not in room10:
                room10.append(it)
                self._in_cabinet.add(it)

    # ------------------------------------------------------------------
    # OPEN
    # ------------------------------------------------------------------
    def _open(self, noun):
        loc = self.state.location
        t = self._NOUN_ALIASES.get(noun, noun)
        if t == "CABINET":
            if loc != 10:
                return "No cabinet here."
            if self.cabinet_open:
                return "It's already open."
            return self._open_cabinet()
        if t == "OPEN WINDOW" and loc == 7:
            return "The window is already open."
        if t == "TRAP DOOR IN CEILING" and loc == 9:
            return ("The trap door is in the ceiling, above your head. "
                    "You'd need something to climb on.")
        return "You can't open that."

    # ------------------------------------------------------------------
    # EXAMINE
    # ------------------------------------------------------------------
    def _examine(self, noun):
        loc = self.state.location
        t = self._NOUN_ALIASES.get(noun, noun)
        if t == "PAPER NOTE":
            # Source n=660 (medium confidence):
            #   IF E$="OTE" IF I(1)=A OR I(1)=1 OR (A=2)X(I(1)=0)
            #     PRINT"NOTE SAYS:"CHR$(34)"IMPORTANT TV PROGRAM ON"CHR$(34):GOTO390
            #
            # I(1)=A  - the note is here (on the desk, room 2)
            # I(1)=1  - the note is in your inventory
            # (A=2)X(I(1)=0) - OR you are in room 2 and the note is not
            #                 anywhere else (i.e. it was dropped here)
            # So READ NOTE works whenever you are holding it or standing
            # over it, NOT only while it is still on the desk.
            carried = "PAPER NOTE" in getattr(self.state, "inventory", [])
            on_desk = (loc == 2 and "PAPER NOTE" in self._room_items.get(2, []))
            dropped_here = (loc == 2 and not carried)
            if carried or on_desk or dropped_here:
                return ('NOTE SAYS: "IMPORTANT TV PROGRAM ON"')
        if t == "GRAFFITI ON WALL" and loc == 6:
            # Source n=650:
            #   GRAFFITI: WATCH OUT FOR LIVE ONES  |  GRAFFITI: DO YOU HAVE A SPLIT PERSONALITY?
            # The corpus note records that the left-hand IF chain that
            # selects between the two texts was not read at high
            # magnification, so only the first is wired up here.
            return 'GRAFFITI: WATCH OUT FOR LIVE ONES'
        if t == "ENDS OF 2 'LIVE' WIRES" and loc == 11:
            if self.tape_used:
                return "The wires are wrapped in tape, no longer sparking."
            if self.wires_live:
                return ("Live wires, sparking dangerously. Don't touch them "
                        "while the power is on!")
            return "The wires are de-energized - the power is out. Safe to tape now."
        if t == "CLOCK" and loc == 5:
            # Source n=690:
            #   IFE$="OCK"IFA=5PRINT"TIME: ";:TI=INT(TM/2):IFTI>12THEN
            #     PRINT"PAST MIDNIGHT":GOTO5000ELSEPRINTTT"P.M.":GOTO5000
            return f"TIME: {self._current_time_str()}"
        if t == "TV SET" and loc == 5:
            # Source n=680:
            #   IF E$="TV" IF A=5 PRINT"BULLETIN: POWER WILL BE SHUT OFF AT MIDNIGHT":GOTO5000
            return "BULLETIN: POWER WILL BE SHUT OFF AT MIDNIGHT"
        if t == "KEY ON KEY CHAIN" and loc == 7 and self._key_on_ledge:
            return "A key on a key chain rests on the ledge outside the window."
        if t == "CABINET" and loc == 10:
            base = "A metal cabinet bolted to the wall."
            if self.cabinet_open:
                return base + " It is open, showing a FLASHLIGHT and TAPE."
            return base + " It is locked."
        if t == "LONG BROOM" and loc == 3:
            return "A long broom. Long enough to hook things out of windows."
        if t == "CHAIR" and loc == 2:
            return "A sturdy wooden chair."
        if t == "TRAP DOOR IN CEILING" and loc == 9:
            return ("A square hatch in the ceiling of the elevator car, "
                    "shut but not latched. Too high to reach on foot.")
        if t == "DOWN BUTTON" and loc == 9:
            return ("The elevator's DOWN BUTTON. Pressing it now will only "
                    "work if the elevator is repaired.")
        if t == "OPEN WINDOW" and loc == 7:
            return ("The window stands open onto the night. A narrow ledge "
                    "runs just outside it.")
        if t == "FLASHLIGHT":
            if "FLASHLIGHT" in self.state.inventory:
                on = getattr(self.state, "flashlight_on", False)
                return "A small flashlight. " + ("Currently on." if on else "Currently off.")
            return "You don't have a flashlight."
        if t == "ELECTRIC TAPE" and self._has_tape():
            return "A roll of electrical tape."
        if t == "DESK" and loc == 2:
            return "A desk with a pad of paper on it."
        if not noun:
            return "Examine what?"
        return f"You examine the {noun}."

    # ------------------------------------------------------------------
    # PUSH
    # ------------------------------------------------------------------
    def _push(self, noun):
        # Source printed 700 (PDF-verified 2026-12-22):
        #   IF D(B)<>6 THEN 830 ELSE IF E$<>"TON" THEN 1000 ELSE
        #   IF A=9 IF EF=1 THEN PRINT"ELEVATOR GOES DOWN!":A=13:GOTO8000
        # There is NO ELSE after GOTO8000.  A failed A=9/EF=1 test falls
        # through 710 (A=42 sprinkler) and 720 (A=46 click) - neither can
        # fire on floor 9 - to 730: PRINT"NOTHING HAPPENS":GOTO5000.
        loc = self.state.location
        n = (noun or "").upper().strip()
        if n[-3:] != "TON":
            return "YOU CAN'T DO THAT NOW.", False  # printed 1000
        if loc == 9 and self.elevator_fixed:
            # The source prints this BEFORE the GOTO8000 descent, so the
            # message is part of the transition and must not be swallowed
            # by the "TRANSITION:" marker convention.
            return self._descend_to_floor_8()
        return "NOTHING HAPPENS", False  # printed 730

    # ------------------------------------------------------------------
    # Bidirectional exit verification (static - used by tests)
    #
    # Directional exits must be bidirectionally consistent, with one
    # documented exception: room 11 -> room 9 (D) has no reverse U in
    # room 9, because the up-link is the CLIMB CHAIR verb transition.
    # ------------------------------------------------------------------
    @staticmethod
    def verify_exits():
        errors = []
        opp = {"N": "S", "S": "N", "E": "W", "W": "E", "U": "D", "D": "U"}
        for rid, r in ROOMS.items():
            for d, t in r["exits"].items():
                if not isinstance(t, int):
                    continue
                if t not in ROOMS:
                    errors.append(f"Room {rid} -> {d}={t}, but room {t} does not exist")
                    continue
                if (rid, t) in VERB_LINK_PAIRS:
                    # Verb-linked pair: the reverse direction is a verb
                    # transition, not a directional exit.
                    continue
                reverse = ROOMS[t]["exits"].get(opp[d])
                if reverse is None:
                    errors.append(f"Room {rid} -> {d}={t}, but {t} has no {opp[d]}")
                elif reverse != rid:
                    errors.append(
                        f"Room {rid} -> {d}={t}, but {t} -> {opp[d]}={reverse} "
                        f"(expected {rid})"
                    )
        return errors


if __name__ == "__main__":
    errs = Floor9Engine.verify_exits()
    if errs:
        print(f"❌ {len(errs)} errors:")
        for e in errs:
            print(f"  {e}")
    else:
        print(f"✅ All exits consistent ({len(ROOMS)} rooms)")


# GOTO7200 / GOTO7300 - the electrocution death and its restart text.
# Source printed 7200 (KIDNAPPED_SOURCE_CORRECTED.txt:103, native-pixel
# verified; audit/F15_SOURCE_LINES.json n=7200):
#   PRINT"YOU SEEM TO HAVE GOTTEN YOURSELF KILLED!"
# The earlier "TORN TO SCREDS" wording came from KIDNAPPED.BAS:168, which is a
# corrupt transcription. floors/floor_6.py already uses the correct text.
ELECTROCUTION_DEATH_7200 = (
    "YOU SEEM TO HAVE GOTTEN YOURSELF KILLED!")
ELECTROCUTION_DEATH_7300 = (
    "TO TRY AGAIN YOU'LL HAVE TO START OVER FROM THE 9TH FLOOR.")