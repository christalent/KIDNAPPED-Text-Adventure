"""The source's carry limit, shared by every floor.

The listing gives the player exactly seven carry slots.  The carry array
is C$(1..7):

    printed 480  PRINT"OK!":FOR K=1 TO 7:IF C$(K)="" THEN C$(K)=A$(J)
                 :GOSUB3500::H(K)=J:A$(J)="":A(J)=0:GOTO5000 ELSE NEXT
    printed 394  PRINT"YOU ARE CARRYING:":FOR K=1 TO 7:PRINT...C$(K)

WHAT HAPPENS WHEN ALL SEVEN ARE FULL - the important part:

Printed 480 has NO overflow branch.  The FOR loop's ELSE arm is just
NEXT, so when every slot is occupied the loop simply runs out and
execution falls through to the next statement, which is the DROP
handler's entry point:

    printed 490  IFD(B)<>2THEN600

GET and TAKE are verb code 1; DROP/PUT/GIVE/PAY are verb code 2 (see the
verb table, DATA 2100/2110).  So for a GET, D(B)=1, the test 1<>2 is
TRUE, and the GET jumps to printed 600 - the ordinary verb dispatch
chain - with no message printed at all.

The nearby

    printed 510  NEXT:PRINT"YOU'RE NOT CARRYING IT.":GOTO390

is NOT the overflow message.  It belongs to the DROP handler
(printed 500: FOR J=1 TO 7:IF E$<>RIGHT$(C$(J),3)ELSE520), and it means
"you are not carrying that item" - the refusal when you try to drop
something you do not hold.

So: a full inventory makes the GET fail.  The item stays in the room,
and the GET falls out of printed 480 into the ordinary verb dispatch
chain (printed 490 onwards), which has no GET branch of its own, so it
runs all the way to the end and lands on:

    printed 1000  PRINT"YOU CAN'T DO THAT NOW.":GOTO390

That is the message the player sees.  The port reproduces it.

Read from the page-2 raster at 400 dpi.  The PDF text layer and the OCR
garble printed 510 as "YOU'RE TOO MUCH CARRYING IT."; the pixels say
"YOU'RE NOT CARRYING IT." - which is the DROP refusal, not a capacity
message.  The listing's own prose annotation under 480 ("Lines 480-590:
DROP command") is misaligned with respect to the code it sits under, so
the code itself is the authority.

This module exists so the floors and the engine can share one
implementation without a circular import - the floors are loaded BY
kidnapped.py, so they cannot import from it.
"""

CARRY_SLOTS = 7

# What the player sees when all seven carry slots are full.  The GET
# falls out of printed 480 into the dispatch chain and lands on
# printed 1000.
CARRY_FULL_MESSAGE = "YOU CAN'T DO THAT NOW."


def carry_full(state, item=None):
    """True if a new item cannot be taken.

    The source's GET at printed 480 scans the seven carry slots and,
    when it finds no free one, fails SILENTLY - the item stays in the
    room and nothing is printed.  See the module docstring.

    Works with a real GameState and with the plain test doubles the
    floors accept, so the check does not depend on the state class.

    Re-taking something already carried is never blocked: the source's
    C$(K) scan finds the existing slot first, so it never needs a free
    one.
    """
    inv = getattr(state, "inventory", None)
    if inv is None:
        return False
    if item is not None and item in inv:
        return False
    return len(inv) >= CARRY_SLOTS
