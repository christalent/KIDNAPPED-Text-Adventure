"""
KIDNAPPED! - Floor 5: The Fire and the Knitting

Floor 5 of the original listing: The Fire and the Knitting.

THE PREVIOUS VERSION OF THIS MODULE WAS WRONG.  It carried an invented
room set, including rooms that do not exist in the listing at all, and
objects (ALLIGATOR, BURGLAR'S MASK, INDIAN ROPE) that appear nowhere in
the magazine.  Everything below is re-derived from the source pixels.

SOURCE OF TRUTH
---------------
The listing dispatches with ``ON A GOTO 11,12,...,75``, so a global room
number is the printed BASIC line number minus ten.  Floor 5 is printed
lines 47-54, i.e. global rooms 37-44.

Every room number, exit and item placement below was read from raster
crops of the printed listing - never from the PDF text layer, which reads
4 as 1, 8 as S and 0 as O.  The result was checked by replaying both
published walkthroughs (Jacob Gunness, CASA Solution Archive, Sept 2004;
Garry Francis, minimal Atari solution) command for command.

ROOM TABLE (listing lines 47-54)
    37  AN OFFICE              S=41             SEXY, YOUNG GIRL OFFICE WORKERS
    38  A HALLWAY              E=43 N=39 S=40   
    39  AN OFFICE              S=38             
    40  AN OFFICE              N=38             
    41  A HALLWAY              N=37 S=42 W=43   
    42  AN OFFICE              N=41             
    43  A HALLWAY              E=41 W=38        
    44  A STAIRCASE            -                

DATA ITEMS ON THIS FLOOR
    37  SEXY, YOUNG GIRL OFFICE WORKERS  (fixed)
    42  PUSH BUTTON ON WALL  (fixed)
    43  LOCKED DOOR  (fixed)
    44  STAIRS  (fixed)
    37  SMALL KEY  (takeable)
    39  BALL OF YARN  (takeable)
    40  KNITTING NEEDLES  (takeable)

WALKTHROUGH REPLAY
Both published solutions take different routes through the same rooms and
both land on the right object at every step.  Francis (Atari) starts at
room 43 and Gunness at the same room, then they diverge and rejoin.

  Francis: E(41) S(42) PRESS BUTTON  N(41) W(43) W(38) S(40) GET KNITTING
           NEEDLES  N(38) N(39) GET BALL OF YARN  KNIT CLOTHES  S(38)
           E(43) E(41) N(37) GET SMALL KEY  S(41) W(43) OPEN DOOR
           GO DOOR(44) GO STAIRS -> floor 4 room 45

  Gunness: W(38) S(40) GET NEEDLES  N(38) N(39) GET YARN  S(38) E(43)
           E(41) S(42) PRESS BUTTON  KNIT CLOTHES  N(41) N(37) GET KEY
           S(41) W(43) OPEN DOOR  GO DOOR(44) CLIMB STAIRS -> floor 4 room 45

    SOURCE-VERIFIED FROM THE LISTING (pixel transcription)
    --------------------------------------------------
    * The fire blocks the way north out of room 41, and only until the
      sprinkler is triggered.  Line 361 skips the "NORTH" exit while
      (A=41) AND (FR=0), and line 1520 prints "THERE IS A PATH NORTH,
      BUT A RAGING FIRE BLOCKS YOUR WAY."
    * The button in room 42 (line 710) turns the sprinkler on, puts the
      fire out, soaks your clothes and leaves you naked (FR=1).
    * KNIT replaces the clothes.  Line 970 (KNIT) needs I(32)=1 and
      I(33)=1 - needles and yarn - and R=1, prints "YOU HAVE KNITTED
      A FINE SUIT AND ARE WEARING IT" and sets FR=2.
    * STILL NOT TRANSCRIBED: the STAIRS refusal for a naked player, so
      that claim stays an interpretation.

    The handler code on listing pages 2-4 is only partly transcribed;
    everything marked STILL NOT TRANSCRIBED above is a port-level
    interpretation taken from the walkthroughs, not a transcription of
    the magazine.  See audit/FLOORS_1_5_SOURCE_HANDLERS.md.

    ROUND 4 (printed 970): KNIT is gated on FR=1 (the sprinkler has run and
    you are naked), plus yarn (32) and needles (33) -- not on having read a
    book.  FR=2 afterwards means the knitted suit is being worn.
"""

from floors.traps import fatal_noun
from floors.display import source_display
from floors.carry import carry_full, CARRY_FULL_MESSAGE

FLOOR_NUMBER = 5
NEXT_FLOOR_DOWN = 4
ENTRY_ROOM = 43

# Which floor you arrive from -> the room you land in.
SPECIAL_ROOMS = {
    "floor_6": {"landing_room": 43},
}

# Fixed scenery: item name -> the room it is bolted to.
FIXED_ITEMS = {
    "SEXY, YOUNG GIRL OFFICE WORKERS": 37,
    "PUSH BUTTON ON WALL": 42,
    "LOCKED DOOR": 43,
    "STAIRS": 44,
}

# Takeable items -> the DATA room they start in.
ITEM_ROOMS = {
    "SMALL KEY": 37,
    "BALL OF YARN": 39,
    "KNITTING NEEDLES": 40,
}

# Names the published walkthroughs use for the listing's items.
ITEM_ALIASES = {

    "VIAL OF YELLOW SOLUTION": "JAR OF YELLOW SOLUTION"
}

ROOMS = {
    37: {
        "name": "IN AN OFFICE.",
        "desc": "An office. Smoke rolls along the ceiling and the fire is raging in here.",
        "exits": {"S": 41},
        "items": ["SEXY, YOUNG GIRL OFFICE WORKERS"],
    },
    38: {
        "name": "IN A HALLWAY.",
        "desc": "A hallway, hot with smoke.",
        "exits": {"E": 43, "N": 39, "S": 40},
        "items": [],
    },
    39: {
        "name": "IN AN OFFICE.",
        "desc": "A small office. A ball of yarn sits on the desk.",
        "exits": {"S": 38},
        "items": [],
    },
    40: {
        "name": "IN AN OFFICE.",
        "desc": "A small office. Knitting needles lie on the desk.",
        "exits": {"N": 38},
        "items": [],
    },
    41: {
        "name": "IN A HALLWAY.",
        "desc": "A hallway. To the north the fire roars.",
        "exits": {"N": 37, "S": 42, "W": 43},
        "items": [],
    },
    42: {
        "name": "IN AN OFFICE.",
        "desc": "A small office. A button is set into the wall.",
        "exits": {"N": 41},
        "items": [],
    },
    43: {
        "name": "IN A HALLWAY.",
        "desc": "A hallway. A locked door blocks the way east.",
        "exits": {"E": 41, "W": 38},
        "items": [],
    },
    44: {
        "name": "IN A STAIRCASE.",
        "desc": "A staircase, going down.",
        "exits": {},
        "items": [],
    },
}


# Off-grid transitions the room table cannot express: these room pairs are
# linked by a verb action, not by a compass exit.
# the locked door (43->44) to the staircase
VERB_LINK_PAIRS = {(43, 44)}

class Floor5Engine:
    """Floor 5 engine - The Fire and the Knitting."""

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
    def _orig__go(self, direction, loc):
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
            blocked = ()
            if loc == 41 and not self.flags.get("doused"):
                blocked = ("N",)
                notice = "THERE IS A PATH NORTH, BUT A RAGING FIRE BLOCKS YOUR WAY."
            elif loc == 42 and self.flags.get("doused"):
                items.append("WET CLOTHES")
            elif loc == 43 and self.flags.get("door_open"):
                items = ["OPEN DOOR" if x == "LOCKED DOOR" else x for x in items]
            return source_display(FLOOR_NUMBER, room, items, notice, blocked)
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

    def _v_read(self, noun, loc):
        return "YOU CAN'T DO THAT NOW.", False

    def _orig__v_press(self, noun, loc):
        return "YOU CAN'T DO THAT NOW.", False

    def _v_play(self, noun, loc):
        return "YOU CAN'T DO THAT NOW.", False

    def _v_pour(self, noun, loc):
        return "YOU CAN'T DO THAT NOW.", False

    def _orig__v_knit(self, noun, loc):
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

    # -- floor 5: the fire, the knitting, the locked door --------------
    def _v_press(self, noun, loc):
        if "BUTTON" not in noun:
            return "YOU CAN'T DO THAT NOW.", False
        if not self._here("PUSH BUTTON ON WALL"):
            return "There is no button here.", False
        if self.flags.get("doused"):
            return "The sprinklers have already doused the fire.", False
        self.flags["doused"] = True
        self.flags["soaked"] = True
        self.flags.pop("clothed", None)
        # printed 710 (pixel-read 700 dpi), verbatim:
        return ("SPRINKLER TURNED ON. FIRE OUT. BUT YOUR CLOTHES ARE VERY WET.\n"
                "YOU TAKE THEM OFF. YOU ARE NOW NAKED."), False

    def _v_push(self, noun, loc):
        """PUSH and PRESS are the same action (DATA object: PUSH BUTTON ON WALL)."""
        return self._v_press(noun, loc)

    def _v_knit(self, noun, loc):
        # Source 970, pixel read (audit/F15_ROUND5_PIXEL_READS.md):
        #     IF E$="HES"
        # E$ is the last three characters of the object, so the source
        # accepts CLOTHES and rejects CLOTH / CLOTHS.  FR=1 is tested
        # further down, in source order.
        if not noun.upper().rstrip().endswith("HES"):
            return "You can't knit that.", False
        if not self._has("KNITTING NEEDLES"):
            return "You need something to knit with.", False
        if not self._has("BALL OF YARN"):
            return "You need yarn to knit with.", False
        # Source 970: KNIT requires FR=1 -- the sprinkler has already run
        # (FR=0 pre-sprinkler, FR=1 naked/wet, FR=2 wearing the suit).
        # It does NOT require having read a book (that is BR=1).
        if not (self.flags.get("doused") or self.flags.get("soaked")):
            return ("You are dry and dressed. There is nothing to knit yet.", False)
        if self.flags.get("clothed"):
            return "You are already dressed.", False
        self.flags["clothed"] = True
        # Source printed 970: PRINT"YOU HAVE KNITTED A FINE SUIT AND ARE
        # WEARING IT":FR=2:GOTO5000
        return "YOU HAVE KNITTED A FINE SUIT AND ARE WEARING IT", False

    def _v_open(self, noun, loc):
        if "DOOR" in noun:
            if self._here("LOCKED DOOR"):
                if not self._has("SMALL KEY"):
                    return "The door is locked. You need a key.", False
                self.flags["door_open"] = True
                return "The small key turns in the lock. The door swings open.", False
        return self._orig__v_open(noun, loc)

    def _v_go(self, noun, loc):
        if "DOOR" in noun:
            if self._here("LOCKED DOOR"):
                if not self.flags.get("door_open"):
                    return "The door is locked.", False
                self.state.location = 44
                return self._look(), False
        if "STAIR" in noun:
            return self._v_climb(noun, loc)
        return self._orig__v_go(noun, loc)

    def _v_climb(self, noun, loc):
        if "STAIR" in noun:
            if not self._here("STAIRS"):
                return "There are no stairs here.", False
            # printed 612: IF E$="IRS" IF A=25 OR A=44 OR A=62 THEN A=A+1:
            # GOTO8000 - no clothing (FR) test.  The old "naked" refusal was a
            # walkthrough interpretation with no source line; removed.
            return ("TRANSITION:floor_4:45", True)
        return self._orig__v_climb(noun, loc)

    def _go(self, direction, loc):
        if direction == "N" and loc == 41 and not self.flags.get("doused"):
            return "THERE IS A PATH NORTH, BUT A RAGING FIRE BLOCKS YOUR WAY."  # printed 1520
        # 374 returns the player to the hall while FR=1. Show the
        # office (including the key) first, then redraw the hall.
        if (loc == 41 and direction == "N" and not self.flags.get("clothed")
                and not getattr(self.state, "extras", False)):
            office = self._orig__go(direction, loc)
            self.state.location = 41
            return (office + "\n\nYOU FORGOT YOU WERE NAKED\n"
                    "YOU BLUSH AND RUN OUT\n\n" + self._look())
        return self._orig__go(direction, loc)
