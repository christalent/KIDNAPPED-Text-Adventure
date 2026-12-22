"""
KIDNAPPED! - Floor 4: The Pool and the Umbrella

Floor 4 of the original listing: The Pool and the Umbrella.

THE PREVIOUS VERSION OF THIS MODULE WAS WRONG.  It carried an invented
room set, including rooms that do not exist in the listing at all, and
objects (ALLIGATOR, BURGLAR'S MASK, INDIAN ROPE) that appear nowhere in
the magazine.  Everything below is re-derived from the source pixels.

SOURCE OF TRUTH
---------------
The listing dispatches with ``ON A GOTO 11,12,...,75``, so a global room
number is the printed BASIC line number minus ten.  Floor 4 is printed
lines 55-61, i.e. global rooms 45-51.

Every room number, exit and item placement below was read from raster
crops of the printed listing - never from the PDF text layer, which reads
4 as 1, 8 as S and 0 as O.  The result was checked by replaying both
published walkthroughs (Jacob Gunness, CASA Solution Archive, Sept 2004;
Garry Francis, minimal Atari solution) command for command.

ROOM TABLE (listing lines 55-61)
    45  A HALLWAY              E=48 N=46 S=47   
    46  AN OFFICE              S=45             
    47  A LIBRARY              N=45             
    48  A SWIM ROOM            W=45             
    49  A SWIM ROOM            E=51 N=50        
    50  A LAUNDRY ROOM         S=49             
    51  A DINING ROOM          W=49             

DATA ITEMS ON THIS FLOOR
    46  PUSH BUTTON ON WALL  (fixed)
    51  OPEN WINDOW  (fixed)
    47  BOOK  (takeable)
    50  MARY POPPIN'S UMBRELLA  (takeable)

WALKTHROUGH REPLAY
  Francis: N(46) PRESS BUTTON  S(45) S(47) GET BOOK  READ BOOK  N(45)
           E(48) SWIM(49)  N(50) GET MARY POPPIN'S UMBRELLA  OPEN UMBRELLA
           S(49) E(51) JUMP -> floor 3 room 52

  Gunness stops at OPEN UMBRELLA and jumps from room 50; Francis walks
  on to 51 first.  The listing's room table has both routes open, so the
  jump is accepted from room 50 and from room 51.

    SOURCE-VERIFIED FROM THE LISTING (pixel transcription)
    --------------------------------------------------
    * SWIM AND JUMP ARE SOURCE COMMANDS.  The parser at line 390
      special-cases them before it ever consults the verb table:
      ...IF A$="LOOK" THEN 300 ELSE IF A$=" JUMP" THEN 800 ELSE
      IF A$="SWIM" THEN 975 ELSE IF A$="WAIT" THEN 1050...
      DATA 2100/2110 holds only the 27 ordinary verbs, so a search of
      the verb table cannot find SWIM or JUMP.  An earlier audit note
      claiming "there is no JUMP verb" was WRONG - it had read only the
      verb table and missed the parser's special cases.  The listing's
      own printed comment for lines 800-810 reads "JMP command.", a
      typo for JUMP.  See audit/F15_PIXEL_ROUND2.md section 1.
    * SWIM, line 975: IF SP=0 THEN 1000 (refusal, line 1000 prints
      "YOU CAN'T DO THAT NOW.") ELSE IF A=49 THEN A=48 (room 49 -> room
      48, no know-how needed) ELSE IF A=48 IF BR=0 THEN PRINT"YOU DON'T
      KNOW HOW TO SWIM!":GOTO7200 (death) ELSE A=49 (room 48 -> room 49
      requires BR=1, the know-how flag).  SP is set by the button in
      room 46 (line 720 prints "CLICK").
    * The descent to floor 3 is the UMBRELLA.  Line 805: with the
      umbrella in hand (I(39)=1) and open (UM=1) the game prints "YOU
      FLOAT DOWN ONE FLOOR" and sets A=52.
    * OPEN UMBRELLA, line 630: IF I(39)=1 IF E$="LLA" ... UM=1 - the
      flag is UM and the item is MARY POPPIN'S UMBRELLA.
    * The book in room 47 is the swimming chapter (line 474 prints
      "HOW TO " then "SWIM" for A=47); the same line prints "WALK A
      TIGHTROPE" for A=64 on floor 1.

    ONE FLOOR-4 CLAIM IS STILL AN INTERPRETATION: which rooms may be
    jumped from.  The parser's " JUMP" branch reaches 800, and the
    listed branch for floor-4 rooms is not yet pixel-confirmed, so
    "JUMP is accepted from room 50 and from room 51" remains a
    walkthrough-derived reading rather than a transcription.  See
    audit/FLOORS_1_5_SOURCE_HANDLERS.md and audit/F15_PIXEL_ROUND2.md.

    ROUND 4 (printed 970/975): FR is a THREE-state flag -- 0 pre-sprinkler,
    1 post-sprinkler (naked, WET CLOTHES item 57 at room 42), 2 wearing the
    knitted suit.  FR is not "naked" by itself and KNIT is not gated on
    having read a book.  BR (book read) is a separate flag, set at 696.
"""

from floors.display import source_display
from floors.carry import carry_full, CARRY_FULL_MESSAGE

FLOOR_NUMBER = 4
NEXT_FLOOR_DOWN = 3
ENTRY_ROOM = 45

# Which floor you arrive from -> the room you land in.
SPECIAL_ROOMS = {
    "floor_5": {"landing_room": 45},
}

# Fixed scenery: item name -> the room it is bolted to.
FIXED_ITEMS = {
    "PUSH BUTTON ON WALL": 46,
    "OPEN WINDOW": 51,
}

# Takeable items -> the DATA room they start in.
ITEM_ROOMS = {
    "BOOK": 47,
    "MARY POPPIN'S UMBRELLA": 50,
}

# Names the published walkthroughs use for the listing's items.
ITEM_ALIASES = {

}

ROOMS = {
    45: {
        "name": "IN A HALLWAY.",
        "desc": "A hallway.",
        "exits": {"E": 48, "N": 46, "S": 47},
        "items": [],
    },
    46: {
        "name": "IN AN OFFICE.",
        "desc": "A small office. A button is set into the wall.",
        "exits": {"S": 45},
        "items": [],
    },
    47: {
        "name": "IN A LIBRARY.",
        "desc": "A library. Books line the walls.",
        "exits": {"N": 45},
        "items": [],
    },
    48: {
        "name": "IN THE SWIM ROOM.",
        "desc": "A LARGE SWIMMING POOL SPANS ACROSS THE ENTIRE ROOM, DIVIDING IT IN HALF. IT IS VERY DEEP AND IT IS EMPTY.",
        "exits": {"W": 45},
        "items": [],
    },
    49: {
        "name": "IN THE SWIM ROOM.",
        "desc": "A swim room. The pool is full of water.",
        "exits": {"E": 51, "N": 50},
        "items": [],
    },
    50: {
        "name": "IN A LAUNDRY ROOM.",
        "desc": "A laundry room, damp and echoing.",
        "exits": {"S": 49},
        "items": [],
    },
    51: {
        "name": "IN A DINING ROOM.",
        "desc": "A dining room. A window stands open to the night.",
        "exits": {"W": 49},
        "items": [],
    },
}


# Off-grid transitions the room table cannot express: these room pairs are
# linked by a verb action, not by a compass exit.
# swimming the pool (48->49)
VERB_LINK_PAIRS = {(48, 49)}

class Floor4Engine:
    """Floor 4 engine - The Pool and the Umbrella."""

    def __init__(self, state):
        self.state = state
        self.flags = {}
        self._init_items()

    # -- setup ---------------------------------------------------------
    def _init_items(self):
        """Per-instance item state.

        Module-level ROOMS is never mutated: each game instance keeps its
        own copy of the room item lists, so two engines running in the
        same process cannot see each other's pickups.
        """
        self._room_items = {rid: list(r.get("items", [])) for rid, r in ROOMS.items()}
        self._room_fixed = {rid: list(r.get("fixed_items", [])) for rid, r in ROOMS.items()}
        for item, room in FIXED_ITEMS.items():
            if room in self._room_fixed and item not in self._room_fixed[room]:
                self._room_fixed[room].append(item)
        for item, room in ITEM_ROOMS.items():
            if room in self._room_items and item not in self._room_items[room]:
                self._room_items[room].append(item)
        return self._room_items
    def on_enter(self):
        self.state.floor = FLOOR_NUMBER
        if self.state.location not in ROOMS:
            self.state.location = ENTRY_ROOM

    def on_leave(self):
        pass

    # -- queries -------------------------------------------------------
    def get_room(self, room_id):
        return ROOMS.get(room_id)

    def get_current_room(self):
        return ROOMS.get(self.state.location)

    def _room(self):
        return ROOMS.get(self.state.location, {})

    def _here(self, item):
        """Is this object present in the current room?

        Fixed scenery lives in _room_fixed (or FIXED_ITEMS), takeable
        objects in _room_items.  Both count as here: the listing puts
        PUSH BUTTON ON WALL, LOCKED DOOR, STEEL DOOR, FRONT DOOR, PIANO,
        WATER COOLER, SMALL-SIZED PLANT and CHILD'S SLIDE in the room
        description, not in the takeable list.
        """
        loc = self.state.location
        if item in self._room_items.get(loc, []):
            return True
        if item in getattr(self, "_room_fixed", {}).get(loc, []):
            return True
        return FIXED_ITEMS.get(item) == loc
    def _has(self, item):
        return item in self.state.inventory

    def _take(self, item):
        """Take an item.  Returns False if the player is already
        carrying seven things, in which case the item stays put.

        Source printed 480 scans seven carry slots and, if none is
        free, the loop falls out into the verb dispatch chain and lands
        on printed 1000:
        PRINT"YOU CAN'T DO THAT NOW."
        """
        if carry_full(self.state, item):
            return False
        items = self._room_items.setdefault(self.state.location, [])
        if item in items:
            items.remove(item)
        if item not in self.state.inventory:
            self.state.inventory.append(item)
        return True
    def _drop(self, item):
        if item in self.state.inventory:
            self.state.inventory.remove(item)
        self._room_items.setdefault(self.state.location, []).append(item)
    def _find_item(self, noun, scope="any"):
        """Match a typed noun against the listing's item names.

        The original matches on the first three letters for GET and DROP
        and the last three for everything else; the published walkthroughs
        also use short forms such as GET BOOK for SMALL BOOK, so both
        conventions and whole-word matches are accepted here.

        scope says which pool is searched:

          "any"       - the room's items plus what the player carries
                        (the default; EXAMINE and the other soft verbs
                        use it)
          "room"      - only the current room's items.  GET uses this:
                        the source's GET (printed 480) takes the item
                        out of the world array when it is picked up, so a
                        carried item is no longer "here" and a second GET
                        is refused.
          "inventory" - only what the player carries.  DROP uses this:
                        the source's DROP handler (printed 500) scans the
                        seven carry slots C$(1..7) and nothing else.
        """
        n = (noun or "").strip().upper()
        if not n:
            return None
        n = ITEM_ALIASES.get(n, n)
        if scope == "room":
            pool = list(self._room_items.get(self.state.location, []))
        elif scope == "inventory":
            pool = list(self.state.inventory)
        else:
            pool = (list(self._room_items.get(self.state.location, []))
                    + list(self.state.inventory))
        for item in pool:
            if item == n:
                return item
        for item in pool:
            words = item.split()
            if n in words:
                return item
        if len(n) >= 3:
            for item in pool:
                words = item.split()
                if item.startswith(n[:3]) or item.endswith(n[-3:]):
                    return item
                if any(w.startswith(n[:3]) or w.endswith(n[-3:]) for w in words):
                    return item
        return None

    # -- movement ------------------------------------------------------
    def _go(self, direction, loc):
        target = self._room().get("exits", {}).get(direction)
        if target is None:
            return "YOU CAN'T MOVE THAT WAY."
        self.state.location = target
        return self._look()

    def _go_up(self, loc):
        return "YOU CAN'T MOVE THAT WAY."

    def _look(self):
        room = self._room()
        if not room:
            return "You are nowhere."
        if not getattr(self.state, "extras", False):
            loc = self.state.location
            items = list(dict.fromkeys(self._room_fixed[loc] + self._room_items[loc]))
            notice = ""
            if loc == 48:
                if self.flags.get("filled"):
                    notice = "SWIMMING POOL IS FULL OF WATER."
                else:
                    notice = ("A LARGE SWIMMING POOL SPANS ACROSS THE ENTIRE ROOM, "
                              "DIVIDING IT IN HALF. IT IS VERY DEEP AND IT IS EMPTY.")
            return source_display(FLOOR_NUMBER, room, items, notice)
        desc = room.get("desc", room.get("name", ""))
        if self.state.location == 48 and self.flags.get("filled"):
            desc = "SWIMMING POOL IS FULL OF WATER."  # source line 1540
        out = [desc]
        exits = room.get("exits", {})
        dirs = [d for d in ("N", "S", "E", "W") if d in exits]
        out.append("Exits: " + ", ".join(f"{d} to {exits[d]}" for d in dirs)
                   if dirs else "No way out that you can see.")
        stuff = list(self._room_items.get(self.state.location, []))
        if stuff:
            out.append("You can see: " + ", ".join(stuff))
        return "\n".join(out)

    def _do_inventory(self):
        if not self.state.inventory:
            return "You are carrying nothing."
        return "You are carrying:\n" + "\n".join(f"  - {i}" for i in self.state.inventory)

    def _examine(self, noun, loc):
        item = self._find_item(noun)
        if item:
            return f"You look at the {item}."
        return "You see nothing like that here."

    # -- items ---------------------------------------------------------
    def _do_get(self, noun, loc):
        # GET searches the CURRENT ROOM only.  The source (printed 480)
        # removes the item from the world array when it is picked up, so
        # an item the player already carries is no longer "here" and a
        # second GET is refused.
        item = self._find_item(noun, scope="room")
        if item is None:
            return "You don't see that here.", False
        if item in FIXED_ITEMS:
            # Source printed 473: IF SGN(A(J))=-1 PRINT"BE REASONABLE
            # NOW.  THAT'S IMPOSSIBLE.":GOTO390.
            return "BE REASONABLE NOW.  THAT'S IMPOSSIBLE.", False
        if not self._take(item):
            # Source printed 480: all seven carry slots are full, so the
            # GET finds no free slot.  The loop falls out into the verb
            # dispatch chain and lands on printed 1000:
            # PRINT"YOU CAN'T DO THAT NOW."
            return CARRY_FULL_MESSAGE, False
        # Source printed 480: PRINT"OK!" then the carry-slot scan.
        return "OK!", False

    def _do_drop(self, noun, loc):
        # DROP searches the CARRY SLOTS only: the source's DROP handler
        # (printed 500) scans C$(1..7) and nothing else, so an item that
        # is not carried cannot be dropped.
        item = self._find_item(noun, scope="inventory")
        if item is None:
            return "YOU'RE NOT CARRYING IT.", False
        self._drop(item)
        return f"You drop the {item}.", False

    def _do_use(self, noun, loc):
        return self._dispatch("USE", noun, loc)

    # -- generic verbs (overridden per floor) --------------------------
    def _v_use(self, noun, loc):
        return "YOU CAN'T DO THAT NOW.", False

    def _orig__v_open(self, noun, loc):
        return "YOU CAN'T DO THAT NOW.", False

    def _orig__v_read(self, noun, loc):
        return "YOU CAN'T DO THAT NOW.", False

    def _orig__v_press(self, noun, loc):
        return "YOU CAN'T DO THAT NOW.", False

    def _v_play(self, noun, loc):
        return "YOU CAN'T DO THAT NOW.", False

    def _v_pour(self, noun, loc):
        return "YOU CAN'T DO THAT NOW.", False

    def _v_knit(self, noun, loc):
        return "YOU CAN'T DO THAT NOW.", False

    def _v_tie(self, noun, loc):
        return "YOU CAN'T DO THAT NOW.", False

    def _v_throw(self, noun, loc):
        return "YOU CAN'T DO THAT NOW.", False

    def _v_climb(self, noun, loc):
        return "YOU CAN'T DO THAT NOW.", False

    def _orig__v_swim(self, noun, loc):
        return "YOU CAN'T DO THAT NOW.", False

    def _v_drink(self, noun, loc):
        return "YOU CAN'T DO THAT NOW.", False

    def _v_make(self, noun, loc):
        return "YOU CAN'T DO THAT NOW.", False

    def _orig__v_jump(self, noun, loc):
        return "YOU CAN'T DO THAT NOW.", False

    def _v_go(self, noun, loc):
        return "YOU CAN'T DO THAT NOW.", False

    # -- dispatch ------------------------------------------------------
    def _dispatch(self, verb, noun, loc):
        handler = getattr(self, "_v_" + verb.lower(), None)
        if handler is None:
            return "YOU CAN'T DO THAT NOW.", False
        return handler(noun, loc)

    def handle_command(self, verb, noun):
        verb = (verb or "").upper()
        noun = (noun or "").upper()
        if verb in ("LOOK", "L"):
            return self._look(), False
        if verb in ("INVENTORY", "INV", "I"):
            return self._do_inventory(), False
        if verb in ("N", "S", "E", "W"):
            return self._go(verb, self.state.location), False
        if verb == "GO":
            target = noun.strip()
            if target in ("N", "S", "E", "W"):
                return self._go(target, self.state.location), False
            if target in ("UP", "U"):
                return self._go_up(self.state.location), False
            if target in ("DOWN", "D"):
                return self._v_go("DOWN", self.state.location)
            return self._v_go(target, self.state.location)
        if verb == "GET":
            return self._do_get(noun, self.state.location)
        if verb == "DROP":
            return self._do_drop(noun, self.state.location)
        if verb in ("EXAMINE", "X"):
            return self._examine(noun, self.state.location), False
        if verb in ("USE", "OPEN", "READ", "PRESS", "PUSH", "PLAY", "POUR",
                    "KNIT", "TIE", "THROW", "CLIMB", "SWIM", "DRINK", "MAKE",
                    "JUMP", "PUT", "PAY", "LIGHT", "TAPE", "INFLATE"):
            return self._dispatch(verb, noun, self.state.location)
        return "YOU CAN'T DO THAT NOW.", False

    # -- floor 4: fill the pool, learn to swim, jump with the umbrella --
    def _v_press(self, noun, loc):
        if "BUTTON" not in noun:
            return "YOU CAN'T DO THAT NOW.", False
        if not self._here("PUSH BUTTON ON WALL"):
            return "There is no button here.", False
        if self.flags.get("filled"):
            return "The pool is already full.", False
        self.flags["filled"] = True
        # Source printed 720: IF A=46 IF SP=0 PRINT"CLICK":SP=1:GOTO5000
        return ("CLICK", False)

    def _v_push(self, noun, loc):
        """PUSH and PRESS are the same action (DATA object: PUSH BUTTON ON WALL)."""
        return self._v_press(noun, loc)

    def _v_read(self, noun, loc):
        if "BOOK" in noun:
            if not self._has("BOOK"):
                return "You don't have the book.", False
            self.flags["can_swim"] = True
            # Source printed 474: PRINT"TITLE OF BOOK: HOW TO ";:
            # IF A=47 THEN PRINT"SWIM" ELSE IF A=64 PRINT"WALK A TIGHTROPE"
            # Colon after "BOOK" settled from the native raster:
            # audit/PUNCT_RESOLUTION_2026-12-20.md (b).
            return "TITLE OF BOOK: HOW TO SWIM", False
        return self._orig__v_read(noun, loc)


    def _swim_death(self, message, extra=""):
        """Printed GOTO7200 / GOTO7300 from line 975.

        The source does not merely refuse: failing the swim check prints
        "YOU DON'T KNOW HOW TO SWIM!" and jumps to 7200, which kills the
        player, then to 7300 for the restart text.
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
        parts.append("YOU SEEM TO HAVE GOTTEN YOURSELF KILLED!")
        parts.append("TO TRY AGAIN YOU'LL HAVE TO START OVER FROM THE 9TH FLOOR.")
        return "\n".join(parts)
    def _v_swim(self, noun, loc):
        """Source: printed line 975 and line 1000.

        975  IF SP=0 THEN 1000 ELSE IF A=49 THEN A=48:GOTO300 ELSE
             IF A=48 IF BR=0 THEN PRINT"YOU DON'T KNOW HOW TO SWIM!":
             GOTO7200 ELSE A=49:GOTO4900
        1000 PRINT"YOU CAN'T DO THAT NOW.":GOTO390

        Swimming from 49 to 48 is unconditional.  Swimming from 48 back to
        49 needs BR=1 (the book read); without it the source does not
        merely refuse, it jumps to 7200 and kills the player.
        """
        if loc not in (48, 49):
            return "There is no water here.", False
        if not self.flags.get("filled"):
            return "You can't do that now.", False
        if loc == 49:
            self.state.location = 48
            return ("You swim across to the shallow end of the pool.", False)
        if not self.flags.get("can_swim"):
            return (self._swim_death("YOU DON'T KNOW HOW TO SWIM!"), False)
        self.state.location = 49
        return ("You swim out into the deep end of the pool.", False)

    def _v_open(self, noun, loc):
        if "UMBREL" in noun:
            if not self._has("MARY POPPIN'S UMBRELLA"):
                return "You do not have the umbrella.", False
            self.flags["umbrella_open"] = True
            return "You open the umbrella. It is a ridiculous thing to do indoors.", False
        if "WINDOW" in noun:
            return "The window is already open.", False
        return self._orig__v_open(noun, loc)

    def _v_jump(self, noun, loc):
        # printed 805 (pixel-read 800 dpi):
        #   IF I(39)=1 IF UM=1 THEN PRINT"YOU FLOAT DOWN ONE FLOOR":A=52:GOTO8000
        #   ELSE PRINT"UMBRELLA WASN'T OPEN!":GOTO7100   (7100 -> 7200/7300)
        if self._has("MARY POPPIN'S UMBRELLA") and self.flags.get("umbrella_open"):
            self.last_transition_note = "YOU FLOAT DOWN ONE FLOOR"  # printed 805
            return ("TRANSITION:floor_3:52", True)
        from floors.traps import DEATH_7200, DEATH_7300
        for attr in ("alive",):
            try:
                setattr(self.state, attr, False)
            except Exception:
                pass
        try:
            self.state.game_over = True
        except Exception:
            pass
        return ("UMBRELLA WASN'T OPEN!\nYOU NOW LOOK LIKE A PANCAKE!\n"
                + DEATH_7200 + "\n" + DEATH_7300), False
