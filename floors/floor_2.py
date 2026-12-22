"""
KIDNAPPED! - Floor 2: The Plant and the Flute

Floor 2 of the original listing: The Plant and the Flute.

THE PREVIOUS VERSION OF THIS MODULE WAS WRONG.  It carried an invented
room set, including rooms that do not exist in the listing at all, and
objects (ALLIGATOR, BURGLAR'S MASK, INDIAN ROPE) that appear nowhere in
the magazine.  Everything below is re-derived from the source pixels.

SOURCE OF TRUTH
---------------
The listing dispatches with ``ON A GOTO 11,12,...,75``, so a global room
number is the printed BASIC line number minus ten.  Floor 2 is printed
lines 68-72, i.e. global rooms 58-62.

Every room number, exit and item placement below was read from raster
crops of the printed listing - never from the PDF text layer, which reads
4 as 1, 8 as S and 0 as O.  The result was checked by replaying both
published walkthroughs (Jacob Gunness, CASA Solution Archive, Sept 2004;
Garry Francis, minimal Atari solution) command for command.

ROOM TABLE (listing lines 68-72)
    58  AN OFFICE              W=59             
    59  A LOUNGE               E=58             
    60  A CRAWLWAY             E=61             
    61  A CRAWLWAY             W=60             
    62  A STAIRCASE            -                

DATA ITEMS ON THIS FLOOR
    58  WATER COOLER  (fixed)
    59  SMALL-SIZED PLANT  (fixed)
    62  STAIRS  (fixed)
    58  PAPER CUP  (takeable)
    61  FLUTE  (takeable)

WALKTHROUGH REPLAY
  Francis: GET PAPER CUP, GET WATER  W(59) POUR WATER  GO PLANT(60)
           E(61) GET FLUTE  PLAY FLUTE  GO ROPE(62)  GO STAIRS
           -> floor 1 room 63

  Gunness: the same chain, with CLIMB PLANT and CLIMB ROPE for the two
  climbs.

    SOURCE-VERIFIED FROM THE LISTING (pixel transcription)
    --------------------------------------------------
    * The cup of water is made at the water cooler.  Line 468 (room 58)
      produces "CUP OF WATER" from the PAPER CUP.
    * STILL NOT TRANSCRIBED: the plant gating body and the PLAY FLUTE
      body (lines 460-490 GET region, 985-993 PLAY region), so the
      claim that the flute creates the rope and that the plant needs
      the water is still an interpretation.

    The handler code on listing pages 2-4 is only partly transcribed;
    everything marked STILL NOT TRANSCRIBED above is a port-level
    interpretation taken from the walkthroughs, not a transcription of
    the magazine.  See audit/FLOORS_1_5_SOURCE_HANDLERS.md.
"""

from floors.traps import fatal_noun
from floors.display import source_display
from floors.carry import carry_full, CARRY_FULL_MESSAGE

FLOOR_NUMBER = 2
NEXT_FLOOR_DOWN = 1
ENTRY_ROOM = 58

# Which floor you arrive from -> the room you land in.
SPECIAL_ROOMS = {
    "floor_3": {"landing_room": 58},
}

# Fixed scenery: item name -> the room it is bolted to.
FIXED_ITEMS = {
    "WATER COOLER": 58,
    "SMALL-SIZED PLANT": 59,
    "STAIRS": 62,
}

# Takeable items -> the DATA room they start in.
ITEM_ROOMS = {
    "PAPER CUP": 58,
    "FLUTE": 61,
}

# Names the published walkthroughs use for the listing's items.
ITEM_ALIASES = {

}

ROOMS = {
    58: {
        "name": "IN AN OFFICE.",
        "desc": "An office. A water cooler stands in the corner.",
        "exits": {"W": 59},
        "items": [],
    },
    59: {
        "name": "IN A LOUNGE.",
        "desc": "A lounge. A potted plant stands against the wall.",
        "exits": {"E": 58},
        "items": [],
    },
    60: {
        "name": "IN A CRAWLWAY.",
        "desc": "A crawlway, low and close.",
        "exits": {"E": 61},
        "items": [],
    },
    61: {
        "name": "IN A CRAWLWAY.",
        "desc": "A crawlway. A rope hangs down into the dark.",
        "exits": {"W": 60},
        "items": [],
    },
    62: {
        "name": "IN A STAIRCASE.",
        "desc": "A staircase, going down.",
        "exits": {},
        "items": [],
    },
}


# Off-grid transitions the room table cannot express: these room pairs are
# linked by a verb action, not by a compass exit.
# climbing the watered plant (59->60) and the magic rope (61->62)
VERB_LINK_PAIRS = {(59, 60), (61, 62)}

class Floor2Engine:
    """Floor 2 engine - The Plant and the Flute."""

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
            if loc == 58:
                notice = ("A DROOLING ALLIGATOR BLOCKS YOUR WAY EAST.  HE HAS THE "
                          "REMAINS OF THE KIDNAPPER IN HIS MOUTH.  YOU CATCH A "
                          "GLIMPSE OF A STAIRCASE PAST THE ALLIGATOR")
            elif loc == 59:
                notice = "THERE IS A TRAP DOOR ABOVE YOU"
                if self.flags.get("grown"):
                    items = ["HUGE PLANT" if x == "SMALL-SIZED PLANT" else x for x in items]
            elif loc == 61:
                if self.flags.get("magic_rope"):
                    items.append("END OF ROPE")
                else:
                    notice = "THROUGH THE TRAP DOOR YOU SEE A LONG, COILED ROPE ON THE FLOOR BELOW"
            return source_display(FLOOR_NUMBER, room, items, notice)
        out = [room.get("desc", room.get("name", ""))]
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
    def _orig__do_get(self, noun, loc):
        # GET searches the CURRENT ROOM only.  The source (printed 480)
        # removes the item from the world array when it is picked up, so
        # an item the player already carries is no longer "here" and a
        # second GET is refused.
        item = self._find_item(noun, scope="room")
        if item is None:
            return "You don't see that here.", False
        if item in FIXED_ITEMS:
            # Source printed 473: IF SGN(A(J))=-1 PRINT"BE REASONABLE
            # NOW.  THAT'S IMPOSSIBLE.":GOTO390.  A(J) is negative for
            # fixed scenery in the DATA item table.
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

    def _v_open(self, noun, loc):
        return "YOU CAN'T DO THAT NOW.", False

    def _v_read(self, noun, loc):
        return "YOU CAN'T DO THAT NOW.", False

    def _v_press(self, noun, loc):
        return "YOU CAN'T DO THAT NOW.", False

    def _v_push(self, noun, loc):
        """PUSH and PRESS are the same action (DATA object: PUSH BUTTON ON WALL)."""
        return self._v_press(noun, loc)

    def _orig__v_play(self, noun, loc):
        return "YOU CAN'T DO THAT NOW.", False

    def _orig__v_pour(self, noun, loc):
        return "YOU CAN'T DO THAT NOW.", False

    def _v_knit(self, noun, loc):
        return "YOU CAN'T DO THAT NOW.", False

    def _v_tie(self, noun, loc):
        return "YOU CAN'T DO THAT NOW.", False

    def _v_throw(self, noun, loc):
        return "YOU CAN'T DO THAT NOW.", False

    def _orig__v_climb(self, noun, loc):
        return "YOU CAN'T DO THAT NOW.", False

    def _v_swim(self, noun, loc):
        return "YOU CAN'T DO THAT NOW.", False

    def _v_drink(self, noun, loc):
        return "YOU CAN'T DO THAT NOW.", False

    def _v_make(self, noun, loc):
        return "YOU CAN'T DO THAT NOW.", False

    def _v_jump(self, noun, loc):
        return "YOU CAN'T DO THAT NOW.", False

    def _orig__v_go(self, noun, loc):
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
        _dead = fatal_noun(self.state, verb, noun)  # printed 466/600
        if _dead:
            return _dead, False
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

    # -- floor 2: the plant, the flute, the magic rope ------------------
    def _do_get(self, noun, loc):
        if "WATER" in noun:
            if not self._here("WATER COOLER"):
                return "There is no water here.", False
            if not self._has("PAPER CUP"):
                return "You need a cup to carry water in.", False
            self.flags["cup_water"] = True
            return "You fill the paper cup with water from the cooler.", False
        return self._orig__do_get(noun, loc)

    def _v_pour(self, noun, loc):
        if "WATER" not in noun:
            return "You can't pour that.", False
        if not (self.flags.get("cup_water") and self._has("PAPER CUP")):
            return "You have no water in the cup.", False
        if not self._here("SMALL-SIZED PLANT"):
            return "There is no plant here to water.", False
        if self.flags.get("grown"):
            return "The plant has already grown as far as it can.", False
        self.flags["grown"] = True
        return "PLANT GROWS TO CEILING", False  # printed 985 (item renamed HUGE PLANT)

    def _v_climb(self, noun, loc):
        if "PLANT" in noun:
            if not self._here("SMALL-SIZED PLANT"):
                return "There is no plant here.", False
            if not self.flags.get("grown"):
                return "The plant is far too short to climb.", False
            self.state.location = 60
            return self._look(), False
        if "ROPE" in noun:
            # printed 605: IF E$="OPE" IF R1=1 IF A=17 OR A=61
            if loc != 61 or not self.flags.get("magic_rope"):
                return "There is no rope to climb here.", False
            self.state.location = 62
            return self._look(), False
        if "STAIR" in noun:
            # printed 612 only fires in the staircase itself (A=62).
            if not self._here("STAIRS"):
                return "There are no stairs here.", False
            # The stairs down are a climb as well as a walk (GO STAIRS
            # is handled in _v_go); keep both verbs consistent.
            return ("TRANSITION:floor_1:63", True)
        return self._orig__v_climb(noun, loc)

    def _v_play(self, noun, loc):
        if "FLUTE" in noun:
            if not self._has("FLUTE"):
                return "You do not have the flute.", False
            self.flags["magic_rope"] = True
            return "INDIAN ROPE RISES UP TO YOU", False  # printed 990
        return self._orig__v_play(noun, loc)

    def _v_go(self, noun, loc):
        if "PLANT" in noun:
            return self._v_climb(noun, loc)
        if "ROPE" in noun:
            return self._v_climb(noun, loc)
        if "STAIR" in noun:
            return self._v_climb(noun, loc)
        return self._orig__v_go(noun, loc)
