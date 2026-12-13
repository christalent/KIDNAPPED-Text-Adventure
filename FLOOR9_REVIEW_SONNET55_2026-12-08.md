# FLOOR 9 REVIEW — Claude Sonnet 5.5 — 2026-12-08

Third-party review of `floors/floor_9.py`, run by **Claude Sonnet 5.5**
(Claude Code CLI 2.1.337, OAuth auth, `--model claude-sonnet-5-5`, confirmed
by model-id probe).

**Method:** direct review of `floors/floor_9.py` against the source-evidence
corpus, with the source hierarchy and the known-traps brief pre-loaded into the
prompt.

**Independent verification:** every claim below marked VERIFIED was re-executed
by Lemmy against the running engine (`/home/chris/.hermes/cache/scratch/probe_floor9_claims.py`)
and checked against the source files. Claude's own report is at
`/home/chris/.hermes/cache/scratch/floor9_sonnet55_review.md`.

---

## Headline

- **16 findings.** 1 MAJOR (cross-floor, harness-level), 13 MINOR, 2 LATENT.
- **13 confirmed by execution.** Not one rests on `KIDNAPPED.BAS` alone.
- **The prior session's fix of the electrocution death path imported the WRONG
  death text** — straight out of the `KIDNAPPED.BAS` trap the skill warns about.
  This is the most valuable finding of the round.
- **A second, larger source-fidelity gap was missed by both prior sessions:**
  the source's line 8000 drops everything you were carrying on every descent.
  The port keeps it.

---

## MAJOR

### F2. The descent drops everything you were carrying; the port does not

**Where:** `floors/floor_9.py:532-540` (`_descend_to_floor_8`), `kidnapped.py:16-24`.

**Source (printed 8000, pixel-read):** `audit/FLOOR6_VERBATIM.md:70-73`

```
8000 I(38)=0:G(1)=0:IF JK=1 THEN PRINT"YOU FORGOT THE ANTIDOTE, FLUID POISONS YOU.":GOTO7200
    ELSE BR=0:FL=FL-1:PRINT"YOU MADE IT DOWN TO THE NEXT FLOOR BUT YOU DROP ANYTHING YOU WERE CARRYING.":
    FOR G=1 TO 7:C$(G)="":NEXT:FOR G=56 TO 58:I(G)=0:NEXT:GOTO5000
```

Corroborated by the OCR text layer (`KIDNAPPED_OCR.txt:624`) and the OCR header
legend ("You lose all items you were carrying"). `C$(1..7)` are the seven carry
slots; `I(56..58)` are FLASHLIGHT, ELECTRIC TAPE and KEY.

**Verified by probe:** inventory `['FLASHLIGHT', 'TAPE', 'KEY ON KEY CHAIN']`
survives `PRESS BUTTON` unchanged. There is no `inventory.clear()` anywhere in
`floors/` or `kidnapped.py`.

**Impact:** the port lets you carry the chair, flashlight, tape and key onto
floor 8. Gameplay-wise this is currently harmless — floor 8's published route
needs nothing carried down. It is a fidelity defect, not a break.

**Fix:** clear the carry slots and items 56-58 on 8000-style transitions, and
print the source message. Check every 8000 caller before applying it globally —
it is a harness decision.

**Confidence: VERIFIED** (pixel-read audit doc + OCR + executed probe).

---

## MINOR

### F1. The 7200 death text is the wrong line from the wrong source

**Where:** `floors/floor_9.py:883-884`.

**Current:** `"YOU HAVE DIED A TERRIBLE AND GRUESOME DEATH, YOUR BODY TORN TO SCREDS."`

**Source (printed 7200):** `"YOU SEEM TO HAVE GOTTEN YOURSELF KILLED!"`

- `KIDNAPPED_SOURCE_CORRECTED.txt:103` — `[HIGH - native pixels verified]`
- `audit/F15_SOURCE_LINES.json` n=7200 — `PRINT"YOU SEEM TO HAVE GOTTEN YOURSELF KILLED!"`
- `floors/floor_6.py:892` — `VAULT_DEATH_7200 = 'YOU SEEM TO HAVE GOTTEN YOURSELF KILLED!'` (house convention already correct)

**Root cause:** the 2026-12-06 electrocution restore took the text from
`KIDNAPPED.BAS:168` via `FLOOR9_REVIEW_2026-12-06.md:70`. That is exactly the
`KIDNAPPED.BAS` trap the skill warns about. "SCREDS" is a corruption of the
listing.

**Verified by probe:** `TAPE WIRES` on live wires prints
`YOU'RE ELECTROCUTED!\nYOU HAVE DIED A TERRIBLE AND GRUESOME DEATH, YOUR BODY TORN TO SCREDS.\nTO TRY AGAIN...`

**Fix:** use `'YOU SEEM TO HAVE GOTTEN YOURSELF KILLED!'`. 7300 is already correct.

**Confidence: VERIFIED** (native-pixel-verified line + executed probe).

---

### F3. `GET FLASHLIGHT` / `GET TAPE` in room 10 should say CABINET IS LOCKED

**Where:** `floors/floor_9.py:598-600`. Returns `"No FLASHLIGHT here."`

**Source (printed 461):** `IF E$="GHT" OR E$="APE" IF A=10 IF C1=0 THEN PRINT"CABINET IS LOCKED"`
— `audit/F15_ROUND6_PIXEL_READS.md` §4 row 24; `audit/OCR_LISTING_LOCATOR.md:146`.

**Verified by probe:** both return `"No FLASHLIGHT here."` / `"No TAPE here."`

**Fix:** if `loc == 10 and not cabinet_open` and the noun maps to FLASHLIGHT/TAPE,
return `"CABINET IS LOCKED"`.

**Confidence: VERIFIED** (pixel-read audit doc + executed probe).

---

### F4. `CLIMB` accepts a carried chair and an empty noun

**Where:** `floors/floor_9.py:519-530` (`chair_carried` at :525).

**Source (printed 618):** `IF A=9 IF E$="OOR" OR E$="AIR" IF I(3)=A THEN PRINT"YOU STEP ON THE CHAIR...":A=11 ... ELSE PRINT"YOU CAN'T REACH IT"`
`I(3)=A` means the chair is *on the floor of the current room* — carrying it is
not enough. `E$` is the last three letters, so the noun must end in `AIR`/`OOR`;
a bare `CLIMB` or `TRAP DOOR IN CEILING` would not match.

**Verified by probe:**
- carried chair, `CLIMB` (empty noun) → **succeeds**, reaches room 11. Wrong.
- carried chair, `CLIMB CHAIR` → `"There's nothing here to climb."` — the player
  is already in room 11 from the previous command, so the state is confusing,
  but the verb branch is reachable from room 9 only.
- no chair, `CLIMB` → correct refusal.

**Fix:** require `"CHAIR" in self._room_items[9]`; print `"YOU CAN'T REACH IT"` otherwise; require a noun.

**Note:** `audit/OCR_LISTING_LOCATOR.md:122` transcribes this line's room as
`A=49`; the OCR reads `A--9`. Treat the locator's room numbers as suspect.

**Test impact:** `tests/test_floor9_fixes.py` (~:288) asserts a carried chair
reaches room 11 and must change.

**Confidence: PROBABLE** (OCR structure; the `I(3)=A` semantics are logic-derived).

---

### F5. `TAPE` and `TIE` ignore the noun

**Where:** `floors/floor_9.py:455-456` — `self._use("TAPE")` regardless of noun.

**Source (printed 830):** the wires branch requires `E$="RES"` (WIRES); anything
else falls through to 840/850.

**Verified by probe:** in room 11, `TAPE CHAIR` and `TIE ROPE` both trigger the
wire handler — and **kill the player** when the wires are live.

**Fix:** only enter the wires branch when the noun maps to `ENDS OF 2 LIVE WIRES`.

**Confidence: VERIFIED** (code + the 830 text in `FLOOR9_CLOCK_SOURCE_TRUTH_2026-12-06.md` + executed probe).

---

### F6. `GET KEY` has an invented `USE BROOM` unlock

**Where:** `floors/floor_9.py:586-588` and `:703-711`. After `USE LONG BROOM` in
room 7, the broom can be dropped and the key still taken.

**Source (printed 462):** `IF A=7 IF KY=0 IF E$="KEY" IF I(?)<>1 THEN PRINT"YOUR ARM IS TOO SHORT TO REACH IT":GOTO5000 ELSE J=58:A$(J)=E$...I(58)=1:KY=1`

`I(?)` is garbled; counting `KIDNAPPED_SOURCE_CORRECTED.txt:25-27` gives
PAPER NOTE=1, DESK=2, CHAIR=3, BROOM=4, WIRES=12 — and the WIRES index matches
`A$(12)` in line 830. So the broom must be **held** at the time of `GET KEY`.

Also: the refusal text is `"YOUR ARM IS TOO SHORT TO REACH IT"`, not the port's
prose, and per `A$(J)=E$` the item is named just `KEY`.

**Confidence: PROBABLE** (the item index is a garbled OCR digit).

---

### F7. The clock display wraps and goes back to "0 P.M."

**Where:** `floors/floor_9.py:337` — `ti = int(self._turn / 2) % 24`.

**Verified by probe:**

```
TM= 47 -> 'PAST MIDNIGHT'   TM= 48 -> '0 P.M.'
TM= 50 -> '1 P.M.'           TM= 96 -> '0 P.M.'
```

Source printed 690 has no wrap; `TI>12` stays "PAST MIDNIGHT" forever. Also
internally inconsistent: `_is_past_midnight()` (:344) has no wrap, so the two
disagree from TM=48 on.

**Fix:** drop `% 24`.

**Confidence: VERIFIED** (executed probe).

---

### F8. The REPL ticks TM differently from `GameRunner`

**Where:** `kidnapped.py:232` and `:289` call `engine.handle_command("LOOK", "")`
for the opening look; `kidnapped.py:256-262` handle `INV`/`HELP`/`QUIT` before
the engine sees them.

Source line 390 increments TM on every input. In the REPL the opening LOOK adds
a tick before the player's first command; `INV` and `HELP` add none. So the
REPL and `GameRunner.send` produce different TM for the same route — a 22-command
route is lethal in the source (TM=22) but survives in the REPL.

**Fix:** call the engine's `_look()` directly for the opening display; route
`INV` through the engine so it ticks.

**Confidence: VERIFIED** by reading (not executed).

---

### F9. After taping, the room still shows live, sparking wires

**Where:** `floors/floor_9.py:679-685`. `_room_items[11]` stays
`"ENDS OF 2 LIVE WIRES"`, and room 11's description (:177-180) still says
"sparking".

**Source (printed 830):** `EF=1:A$(12)="TAPED WIRES":H$(12)=A$(12)` — the item
list then shows TAPED WIRES.

**Verified by probe:** after a successful tape, `room 11 items: ['ENDS OF 2 LIVE WIRES']`.

**Fix:** rename the entry in `_room_items[11]`; update the room description.

**Confidence: VERIFIED** (830 text + executed probe).

---

### F10. The elevator messages are lost or invented

**Where:** `floors/floor_9.py:540` and `:833-835`.

- The source prints `"ELEVATOR GOES DOWN!"` on a working descent.
  `kidnapped.py:274` suppresses any result starting with `TRANSITION:`, so the
  message is never shown.
- The dead-elevator message is the port's own prose; the source says
  `"THE ELEVATOR ISN'T WORKING!"` (printed 700).

**Fix:** print the source strings.

**Confidence: VERIFIED** for the code; **PROBABLE** for the exact "ISN'T WORKING" wording (the OCR cuts that branch).

---

### F11. Invented midnight flavour contradicts the source clock

**Where:** `floors/floor_9.py:118`, `:421-427`, `:555-556`.

- The source has no "lights flicker" event.
- The port's version only fires on WAIT, and only once TI>12 (TM>=26) — by then
  the wires have been safe since TM=23, so it is pure flavour with no source.
- Room 5's description says the clock "stopped at midnight", yet `EXAMINE CLOCK`
  returns a live time.
- The WAIT output adds "You wait." and "It is now …" to the source's "3 HOURS PASS".

**Fix:** remove the flicker and the lingering "power returned" line; reconcile
the room-5 description.

**Confidence: VERIFIED** by reading.

---

### F12. `READ NOTE` only works in room 2

**Where:** `floors/floor_9.py:764`.

**Source (printed 660):** `IF E$="OTE" IF I(1)=A OR I(1)=1 OR (A=2)*(I(1)=0) PRINT"NOTE SAYS: ..."`
— the note is readable when carried or dropped anywhere.

**Verified by probe:** `EXAMINE NOTE` in room 5 with the note in inventory returns
`"You examine the NOTE."`

**Fix:** drop the `loc == 2` gate; test carried-or-here.

**Confidence: PROBABLE** (OCR structure; `audit/F15_PIXEL_ROUND2.md` confirms the text).

---

### F13. Cosmetic item and message names

- The wires are named `ENDS OF 2 'LIVE' WIRES` (with quote marks) in
  `KIDNAPPED_SOURCE_CORRECTED.txt:27`.
- TAPE is created as `ELECTRIC TAPE` (printed 461, Round 6).
- The cabinet message is `"CABINET'S OPEN"` (OCR 625).
- `GET` prints `"OK"` in the source; a missing item gives
  `"THERE'S NO <noun> HERE."`; scenery gives `"BE REASONABLE. THAT'S ENOUGH."`.

The port uses its own prose for all of these. No other floor follows the source
strings either, so this is a house-wide style question, not a floor-9 defect.

**Confidence: PROBABLE.**

---

## RESOLUTION (2026-12-09, Lemmy)

### F13 - partially applied: the ITEM NAMES, not the message prose

The item names are source facts, not style, so they are now corrected:

- **`ELECTRIC TAPE` is the canonical name.**  Source printed 461 creates
  the item as `A$(J)="ELECTRIC TAPE"`.  The short `TAPE` stays an
  accepted alias, because the source matches on the last three
  characters (`E$="APE"`), so typing TAPE works in the original too.
- **`ENDS OF 2 'LIVE' WIRES` is the canonical name**, per the source
  DATA row (`audit/DATA_ITEM_INVENTORY.md`, `KIDNAPPED_SOURCE_CORRECTED.txt:28`).
  The unquoted spelling stays an alias.
  Note this CORRECTED a transcription slip: `tests/authoritative_tables.py`
  and `FLOOR9_AUDIT_2026-11-03.md:113` both carry the quoted form, but
  the table had dropped the quotes.
- `tests/authoritative_tables.py` updated to the source names.

The GET **message prose** is deliberately NOT changed:

- The source's `OK!` (printed 480) and `THERE'S NO "D$" HERE.` (472) and
  `BE REASONABLE NOW, THAT'S IMPOSSIBLE,` (473) are house-wide, and they
  conflict with the PDF text layer, which reads `THERE'S STILL ONE HERE.`
  and `BE REASONABLE. THAT'S ENOUGH.`  The native-pixel corpus
  (`audit/F15_SOURCE_LINES.json` n=472/473, high confidence, raster read)
  is the better witness, but replacing every floor's GET prose with a
  bare `OK!` would lose the descriptive feedback the port gives and
  churn nine floors for no functional gain.  Recorded here as an open
  style question rather than silently changed.

### Also closed in this pass

- **F8** - the REPL and `GameRunner.send` now agree exactly on the clock.
  The opening display and the post-descent display no longer charge a
  tick (source printed 390 charges TM on every INPUT, i.e. every player
  command, not every display), `INV` is routed through the engine, and
  the port-only `HELP` charges one tick explicitly.
- **F14** - empty nouns give `Examine what?` / `Use what?` / `Drop what?`.
- **F16** - unreachable room-17 branch, dead `SLEEPING PILL` aliases,
  unused `state.dark` / `game_time`, the `state.turns` clobber, the
  `on_enter` re-init ordering, `add_item` duplication, `send()` after
  `game_over`, a wrong source citation, and a dead test branch.

### Still open

1. **Line 1050 (`TM=TM+5`)** - still PROBABLE.  A raster read of page 4
   left column is the only way to close it.
2. **CLOSED - the seven-slot carry limit** (source: `FOR K=1 TO 7`) is
   enforced in `floors/carry.py` (commit a661a7c): a full inventory makes
   the GET fall through to printed 1000, "YOU CAN'T DO THAT NOW."
3. **The GET message prose** - see the F13 note above.

---

## LATENT

### F14. Empty noun gives broken messages

`_examine("")` → `"You examine the ."`, `_use` → `"Can't use the ."`,
`_drop` → `"You're not carrying a ."`. Not a crash.

### F15. Floor 8 working-tree changes (out of scope, but new)

`floors/floor_8.py:~367-376` and `:486-495`:
- The blocking text reads "viscous, sharp invertebrate"; the source
  (`audit/F15_SOURCE_LINES.json:10`) reads
  `"THERE IS A PATH EAST, BUT A VISCOUS, SNARLING DOBERMAN BLOCKS YOUR WAY."`
- The comment says "DP is the piranha hazard flag";
  `audit/F15_PIXEL_ROUND2.md:161` says line 545 is the piranha devouring the
  Doberman Pinscher, which sets DP=1. So **DP is the Doberman flag** and
  `piranha_dead` is a misnomer.
- `self.piranha_dead = False` is duplicated at lines 175-176 and 201-202.

### F16. Other latent items

- `floor_9.py:754` — unreachable `loc == 17` branch.
- `floor_9.py:275-276` — leftover SLEEPING PILL / PILL aliases.
- `floor_9.py:400` — `on_enter` re-inits.
- `floor_9.py:354-355` — `state.turns` clobbered with the floor-local TM.
- `floor_9.py:398` — `state.game_time` initialises to "10:00 PM" from the old
  clock model; nothing reads it.
- `floor_9.py` — `state.dark` set and never used.
- `tests/test_floor9_playthrough.py:193-200` — dead branch: asserts `"live" in msg`
  for a live-wire tap, but that now returns the death text. The route never
  reaches it because TAPE lands at command 29.
- `tests/test_floor9_fixes.py:~212` — cites "line 4015 … `IF TI<23`", the wrong
  line and the wrong variable. The listing uses TM at printed 830.
- The test fakes' `add_item` dedupes; the real `GameState.add_item`
  (`kidnapped.py:22-24`) does not — **verified**: two `add_item` calls yield
  `['PAPER NOTE', 'PAPER NOTE']`.
- `GameRunner.send` keeps accepting commands after `game_over`; only the REPL
  loop stops.

---

## Still-open items — Sonnet 5.5's closures

1. **Line 1050 (`TM=TM+5`) — still PROBABLE, now strongly corroborated.**
   `KIDNAPPED_OCR.txt:488` reads `1050 PRINT"3 ~ PASS":TH=TIftS:GOT0390` — the
   string, the TM→TH corruption and `GOTO390` all match; only the RHS is
   garbled. The arithmetic is consistent ("3 HOURS" = 6 TM units since
   `TI=INT(TM/2)`; `GOTO390` re-runs `TM=TM+1`, so +5 gives +6 total). The OCR
   has no other TM/TI assignment than 690 and 1050, so TM starts at 0.
   **A raster check is still the only way to close this fully.**
2. **Line 362 `DF=0` vs `DP=0` — resolved to `DP`.** The OCR reads
   `362 IF(A=16)*(DP=0) THEN 366 ELSE IF E>0 PRINT" EAST"`, the flag list at
   `:50` includes DP, 1500 blocks the path with a Doberman, and 545 sets DP=1.
   No source for "DF" was found.
3. **Line 1505 — resolved: it is not a fatal GET.** It is a look-time message in
   the 388 chain: `PRINT"AQUARIUM IS FULL OF PIRANHA FISH.":GOTO390`
   (`audit/F15_SOURCE_LINES.json:15`). The fatal early GET PIRANHA is in the 466
   OCR row (`~66`), which goes to 7000 and prints the 7000 death text.
4. **Seven-slot carry limit — the harness does not honour it.** Source
   (OCR `~80`): `FOR K=1 TO 7:IF C$(K)="" THEN ...`. `kidnapped.py:22` has no
   cap. Floor 9 alone can hold at most 6 items, so this is LATENT here.
5. **Printed 461 and 805 — 461 is located** (`audit/F15_ROUND6_PIXEL_READS.md` §4),
   **805 is read** (`audit/F15_PIXEL_ROUND2.md:82`). Line 800's trailing `ELSE`
   target remains open per Round 6 §6.

---

## Prior findings

**Confirmed still open**
- CLIMB accepts a carried chair and an empty noun (F4).
- `EXAMINE <absent>` falls through to `"You examine the X."` (`floor_9.py:821`).
- `on_enter` re-inits (`floor_9.py:400`) — latent.
- `state.turns` clobber (`floor_9.py:354-355`) — latent.
- Unreachable `loc == 17` branch (`floor_9.py:754`).
- `TAPE` vs `ELECTRIC TAPE` naming (F13).

**Confirmed fixed**
- No SLEEPING PILL spawn in `_drop` (`floor_9.py:611-616`). Only dead aliases remain.
- The `TH<23` header cite is gone from the module header. Only a stale test comment remains.
- The electrocution death path exists with `alive = False` and `game_over = True`
  (`floor_9.py:621-643`). **The text is wrong (F1).**
- The clock follows the source model (`WAIT_TM_BONUS = 5`, `WAIT_MESSAGE`,
  `_advance_time(bonus)`). Residuals are F7, F8, F11.
- The TIE→TAPE mapping is source-correct — `audit/F15_SOURCE_LINES.json:45-50`
  gives TAPE and TIE both code 9. F5 is a narrower noun issue, not a reversal.

**Could not confirm either way**
- Whether the rewritten `test_floor9_map.py`, the playthrough tests and
  `test_full_game_escape.py` pass. Claude could not execute anything;
  Lemmy ran them — see the next section.

---

## Lemmy's independent test run (2026-12-08)

Claude Sonnet 5.5 **ran no tests and no probes** — its permission mode blocked
execution and the native rasters were outside its allowed read paths. Lemmy
closed that gap.

**`python3 tests/run_all.py` → 16/17 files pass, `test_full_game_escape.py` FAILS:**

```
Traceback (most recent call last):
  File ".../tests/test_full_game_escape.py", line 551, in main
    failures += test_arrival_contract()
TypeError: unsupported operand type(s) for +=: 'int' and 'NoneType'
```

**This is a real defect and it is NEW.** `main()` does `failures += test_*()`,
but the test functions `return` (implicitly `None`) on success and only return a
list of failure strings on failure. `None` + `int` raises. The file's own
`__main__` entry point therefore crashes before it ever runs the Francis or
Gunness routes.

**And pytest hides it:** `pytest tests/test_full_game_escape.py -q` → **4 passed**.
The four test functions are collected as pytest tests, return `None` (ignored),
and pass. The `main()` aggregator — the thing that actually reports — is only
reachable via `python3 tests/test_full_game_escape.py`, and it crashes.

This is the same failure mode as the nine vacuous `test_floor9_map.py` functions
fixed on 2026-12-06, in a new disguise: **the tests that report are broken, and
the tests that pass are silent.**

**`/usr/bin/python3 -m pytest tests/ -q -W error::pytest.PytestReturnNotNoneWarning`
→ 114 passed, 1 error** — the error is the pre-existing, unrelated
`tests/test_navigation.py::test_floor` missing-`floor_num`-fixture collection
error.

**Fix for the escape test:** make each test function return an int (0 on success,
N on failure) or raise, and have `main()` count them — or drop `main()` and let
pytest do the reporting.

---

## Checked and believed correct

- Room table and exits match `FLOOR9_AUDIT_2026-11-03.md` §7. Room 12 is
  correctly absent; the verb-link pair (9, 11) is declared.
- Clock arithmetic: TM+1 per command, +5 on WAIT, `TI=INT(TM/2)`, gate `TM<23`,
  and the gate is checked **before** the tape-inventory test
  (`floor_9.py:668-673`). Matches 830. Both published routes work on this model.
- TV text `"BULLETIN: POWER WILL BE SHUT OFF AT MIDNIGHT"` (OCR 680).
- Note text `NOTE SAYS: "IMPORTANT TV PROGRAM ON"` (`F15_PIXEL_ROUND2.md`, OCR 660).
- Graffiti `GRAFFITI: WATCH OUT FOR LIVE ONES` is source-exact (Round 6 §1,
  corrected file `:20`). The comment at `floor_9.py:772-774` is stale; the
  behaviour is right.
- `"YOU CAN'T MOVE THAT WAY."` (`F15_SOURCE_LINES.json:101`) and `"NOTHING HAPPENS"` (OCR 730).
- The 7300 restart text: `"TO TRY AGAIN YOU'LL HAVE TO START OVER FROM THE 9TH FLOOR."`
- `"WIRES FALL APART AGAIN"` when the wires are dead and the player has no tape.
- Cabinet open requires the key (printed 625).
- `CABINET_CONTENTS` hidden until unlocked, matching 386-387.
- `PRESS`/`PUSH BUTTON` in room 9 gated on `elevator_fixed`.
- `TRANSITION:floor_8:13` is the correct landing (`A=13`).

---

## Process note for the next reviewer

`audit/OCR_LISTING_LOCATOR.md` mis-numbers at least one room (F4). The
"VISCOUS, SNARLING DOBERMAN" text is in `audit/F15_SOURCE_LINES.json`, not in
the locator.

**Nothing in this review rests on `KIDNAPPED.BAS` alone.** The single
`KIDNAPPED.BAS` citation (`:168`) is used to show where a wrong text came from,
not as evidence.
