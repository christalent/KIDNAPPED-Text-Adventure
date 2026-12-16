"""Fatal-noun traps from the source's verb handlers (GOTO7000 -> 7200/7300).

E$ in the listing is the last three letters of the typed noun, so these
fire on nouns that are NOT in the item DATA (e.g. ALLIGATOR, DOBERMAN).

printed 466 (GET block, pixel-read 2026-12-10):
    IF((A=14)*(E$="NHA")*(PF=0))+((A=17)*(E$="MAN"))+((A=58)*(E$="TOR"))
    THEN7000
printed 600 (D(B)=3 = CLIMB / GO / ENTER, DATA 2110 code 3):
    IF D(B)<>3 THEN620 ELSE IF((A=16)*(E$="MAN"))+((A=58)*(E$="TOR"))
    THEN7000 ELSE IF((A=41)*(E$="IRE"))+((A=64)*(E$="AND"))THEN7200 ...
All four clauses are ported: MAN/TOR -> 7000, 41/IRE and 64/AND -> 7200.
Line 7000 prints a graphic banner, then (native-raster read, PDF page 5 /
SoftSide Dec 1980 p. 56; the banner ends the left column and the sentence
wraps, unnumbered, to the top of the right column, closing ":GOTO7300)
"YOU DIE A HORRIBLE AND GRIZZLY DEATH, YOUR BODY TORN TO SHREDS." and
GOTO7300 (skipping 7200).  7200 is the "KILLED!" line used by 41/IRE etc.
Absent from KIDNAPPED_SOURCE_CORRECTED.txt only because of the column wrap;
KIDNAPPED.BAS:168's "TORN TO SCREDS" is the known corruption.
"""
DEATH_7200 = "YOU SEEM TO HAVE GOTTEN YOURSELF KILLED!"
DEATH_7000 = "YOU DIE A HORRIBLE AND GRIZZLY DEATH, YOUR BODY TORN TO SHREDS."  # printed 7000 text, then GOTO7300
DEATH_7300 = "TO TRY AGAIN YOU'LL HAVE TO START OVER FROM THE 9TH FLOOR."

GET_VERBS = ("GET", "TAKE", "GRAB", "PICK")
MOVE_VERBS = ("CLIMB", "GO", "ENTER")   # D(B)=3
GET_TRAPS = ((17, "MAN"), (58, "TOR"))
MOVE_TRAPS = ((16, "MAN"), (58, "TOR"))
# printed 600 second clause -> 7200 (same death text): fire on floor 5 room 41
# (IRE = FIRE, "the fire roars"), room 64 on floor 1 (AND).
MOVE_TRAPS_7200 = ((41, "IRE"), (64, "AND"))
STAIR_FALL = "STEP IS MISSING! YOU FELL DOWN THE STAIRS"


def fatal_noun(state, verb, noun):
    """Return the death text if (room, last-3-of-noun) is a trap, else None."""
    verb = (verb or "").upper().strip()
    e = (noun or "").upper().strip()[-3:]
    a = state.location
    table = (GET_TRAPS if verb in GET_VERBS
             else MOVE_TRAPS + MOVE_TRAPS_7200 if verb in MOVE_VERBS else ())
    if (a, e) in table:
        text = DEATH_7200 if (a, e) in MOVE_TRAPS_7200 else DEATH_7000
        for attr, val in (("alive", False), ("game_over", True)):
            try:
                setattr(state, attr, val)
            except Exception:
                pass
        return text + "\n" + DEATH_7300
    return None


def stair_fall(state, verb, noun, stairs_fixed):
    """printed 600: A=25, E$="IRS", SC=0 -> STEP IS MISSING ... GOTO7200."""
    verb = (verb or "").upper().strip()
    if (verb in MOVE_VERBS and state.location == 25
            and (noun or "").upper().strip()[-3:] == "IRS"
            and not stairs_fixed):
        for attr, val in (("alive", False), ("game_over", True)):
            try:
                setattr(state, attr, val)
            except Exception:
                pass
        return STAIR_FALL + "\n" + DEATH_7200 + "\n" + DEATH_7300
    return None
