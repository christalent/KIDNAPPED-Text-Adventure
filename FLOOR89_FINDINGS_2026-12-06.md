# Floors 8 & 9 — source-fidelity findings (2026-12-06)

## Source hierarchy (authoritative, in order)

1. **Native raster pages** — `/home/chris/projects/kidnap-decoder/work3000/native/pg1.jpeg`–`pg5.jpeg`.
   The 600-dpi pages are exact 2× enlargements. These are the ground truth.
2. **`FLOOR9_AUDIT_2026-11-03.md`** (repo root) — pixel-derived, cross-checked against both
   published walkthroughs. Line 9: the PDF is "authoritative — read from 300/500 dpi pixels,
   not the OCR layer". Line 12: `KIDNAPPED.BAS` is "third-hand transcription — **item DATA is
   corrupt**". Lines 190–197 (§5) enumerate the corrupt items.
3. **`audit/F15_PIXEL_ROUND2.md`**, **`audit/F15_ROUND4_LISTING_FINDINGS.md`** — pixel-round audits
   of specific handler lines. Authoritative.
4. **`KIDNAPPED_SOURCE_CORRECTED.txt`** — corrected transcription. Agrees with (2) and (3).
5. **`KIDNAPPED_OCR.txt`** — PDF *text layer*. Useful for locating lines, **noisy** in the
   character layer (`PIRANHA`→`PIRAtfJIl`, `DP`→`OP`, `MIDNIGHT`→`HlDNIGHT`, `INT`→`IHT`).
   Never cite OCR characters as fact without pixel confirmation.
6. **`KIDNAPPED.BAS`** — **third-hand transcription; item DATA and several handlers are corrupt.**
   Do not use as a review baseline. Specific known errors:
   - `:196` `"ADMISSION",-11` → really `"AQUARIUM",-14`
   - `:196` `"CHAIR",3` → really `"CHAIR",2`
   - `:24` `IF A=16 AND DP=0 THEN363ELSEIF N>0 THEN PRINT "NORTH"` → really
     `IF(A=16)AND(DP=0)THEN1500 ELSEIF(E>0)THEN PRINT"EAST"` (direction is **EAST**)
   - `:89` is a corrupt splice of source lines 510/515
   - `:162` clock message says "IT'S NOT YET MIDNIGHT"; the real line says "PAST MIDNIGHT"

**Correction to earlier notes in this session:** several findings initially reported against
floors 8 and 9 were derived from `KIDNAPPED.BAS` and were wrong. They are retracted below.
The floor-8 module header (`floors/floor_8.py:5-21`) was *correct* to name the audit as ground
truth and to call `KIDNAPPED.BAS` a guess.

## Corrections to the source (global room numbers)

- Room 16's east path is gated on `DP` (piranha-alive flag), **not** north.
  - OCR `:195` — `362 IF(A=16)AND(DP=0)THEN366 ELSEIF(E>0)PRINT"EAST"`
  - OCR `:237` — `388 IF(A=16)AND(DP=0)THEN1500 ELSEIF(A=11)AND(PF=0)THEN1505 ...`
  - OCR `:510` — `1500 PRINT"THERE IS A PATH EAST, BUT A VISCOUS, SHARP, INVERMIN... BLOCKS YOUR WAY."`
  - OCR `:513` — `1505 PRINT"AQUARIUM IS FULL OF PIRANHA FISH."`
- `DP=1` is set when the piranha is dropped in room 16.
  - `audit/F15_PIXEL_ROUND2.md:161` — "545 | the piranha devours Doberman Pinchen → dead piranha (`DP=1`)"
  - OCR `:322-325` — `515 IF A=16 AND OP=0 AND E$="..." PRINT"PIRANHA ... DOES 5000 DAMAGE TO YOU"`
    … `OP=1:K3=15:R$="GLUTTONOUS IS DEAD PIRANHA":GOSUB1200:K1=15:A(57)=-16:
    A$(57)="EATEN DOBERMAN PINCHER":H$(57)=A$(57):GOTO590`
    (OCR renders `DP` as `OP`; the pixel audit resolves it as `DP`.)
- Legend: `KIDNAPPED_OCR.txt:50` — `PM,FR,DP,PF,SC = Monster or hazard flags (0 = active, 1 = absent)`
- `K3` is an **inventory slot index**, not a room.
  - OCR `:501` — `1200 FOR K2=1 TO 58: IF A$(K2)=H$(K3) THEN A$(K2)=M: H$(K3)=M: IF H$<>"" THEN RETURN ELSE A(K2)=0: I(K3)=0`
  - So `GOSUB1200` is the *item-mutation* routine: it renames the world item whose description
    matches `H$(K3)` to the new name `M`. Dropping the pill renames the aquarium's piranha to
    "SLEEPING PIRANHA"; dropping the piranha renames it to "GLUTTONOUS IS DEAD PIRANHA".
- `TI`/`TM` is a **9th-floor-only** variable: `KIDNAPPED_OCR.txt:44` — `TI = Current time (9th floor only).`

## Published floor-8 route (the proof)

`archive/solutions/sol_gunness.txt:71-73`
```
Floor 8: S, GET PILL, N, W, W, GET ROPE, E, DROP PILL (into the
aquarium), GET PIRANHA, E, S, DROP PIRANHA (it devours the poor
dog!!), E, TIE ROPE, CLIMB ROPE
```
`archive/solutions/sol_atari.txt:90-105`
```
[Floor 8]  S  GET SLEEPING PILL  N  W  DROP SLEEPING PILL
GET SLEEPING PIRANHA  W  GET ROPE  E  E  S  DROP SLEEPING PIRANHA
E  TIE ROPE  GO ROPE
```
Order matters: **drop the piranha in room 16 *before* going east.** The audit's compressed replay
(`FLOOR9_AUDIT_2026-11-03.md:61-62`) has the same order.

## Fixed this session

### `floors/floor_8.py` — room 16 east path now gated on the piranha

Source: OCR `:237` (`IF(A=16)AND(DP=0)THEN1500`) + OCR `:510` (the "viscous, sharp
invertebrate" message) + `audit/F15_PIXEL_ROUND2.md:161` (`DP=1` on the piranha's death).

- Added `self.piranha_dead` flag (both `__init__`/`on_enter` reset sites).
- `_go()` (`:354`) now refuses `E`/`EAST` from room 16 while the piranha lives, printing the
  source's message and leaving the player in room 16.
- `_do_drop()` sets `piranha_dead = True` when the piranha is dropped in room 16.

### `tests/test_floor8.py`

- `test_rope_crossing_is_a_verb_transition` — the route was **wrong**: it went
  `S(16) GET PILL ... S(16) E(17)` without ever dropping the piranha in room 16, then expected
  east to work. Corrected to the published route (drop the pill in 14, get the piranha, drop it
  in 16, then east).
- Added `test_east_path_from_16_is_blocked_until_the_piranha_is_dead`.

### `floors/floor_9.py` (earlier this session)

- Removed the unauthorized chair-drop `SLEEPING PILL` spawn. There is no source room-10 chair
  event; the chair is in room 2 (`KIDNAPPED_SOURCE_CORRECTED.txt:48`, OCR `:540`
  `DATA"PAPER NOTE",2,"DESK",-2,"CHAIR",2,...`), on floor 1.
- Restored source-lethal live-wire electrocution
  (OCR `:417` `830 IF D(B)<>9 THEN 850 ELSE IF A=11 IF E$="RES" IF TI<23 THEN PRINT"YOU'RE ELECTROCUTED!":GOTO7200`).

### `tests/test_floor9_fixes.py`
- Live-wire test now asserts `ELECTROCUTED`, the restart text, and `game_over=True`.

## Resolved this session (continued)

### 6. RESOLVED — floor-9 clock model corrected to the source

The clock is **not** a wall clock and **not** a raw turn counter. Native-pixel evidence:

- **Line 390** (corpus `n=390`) — `...C=0:TM=TM+1:PRINT:PRINT"WHAT DO YOU WANT TO DO";...`
  TM advances by 1 per command.
- **Line 1050** (native pixels, page 4 left column; **not in the audit corpus**) —
  `1050 PRINT"3 HOURS PASS":TM=TM+5:GOTO390`
  A WAIT adds 5 more (so +6 in total for that command).
- **Line 690** (corpus `n=690`) — `TI=INT(TM/2)`, so TI is the hour of day.
- **Line 830** (native pixels) — `IFTM<23` gates the electrocution.
- TM is **never initialised** anywhere: a full-raster OCR sweep of every listing row on
  pages 2-5 (both columns) for `TM\s*=` returns exactly one hit — line 1050. BASIC
  therefore starts TM at **0**.

This is what makes both published solutions work:

| Route | TAPE WIRES at | TM | Live? |
|---|---|---|---|
| Francis (one WAIT) | cmd 21 | 26 | no |
| Francis (no WAIT) | cmd 21 | 21 | **yes - fatal** |
| Gunness (no WAIT) | cmd 29 | 29 | no |

Francis's WAIT is a **mechanical step**, not flavour: without it he is electrocuted.

Implementation in `floors/floor_9.py`: `WAIT_TM_BONUS = 5`, `WAIT_MESSAGE = "3 HOURS PASS"`,
`_advance_time(bonus=0)` does `self._turn += 1 + bonus`. The WAIT handler passes the bonus.

### 7. RESOLVED — floor-9 `TIE` is NOT a hijack; both verbs map to D=9

Retracted. The source verb table maps **both** `TAPE` and `TIE` to `D=9`; the handler at
line 830 dispatches on the noun (`E$="RES"` for WIRES) and the magazine itself annotates
the block *"Lines 830-845: TIE command."* (handwritten editorial note on the native page).
Floor 9's `TIE` is source-correct.

### 8. RESOLVED — floor-9 map tests were vacuous

All nine `tests/test_floor9_map.py` functions returned an error list instead of asserting.
Rewritten to real assertions; `9 passed`.

### 9. RESOLVED — floor-9 playthrough collected zero tests

`tests/test_floor9_playthrough.py` now has four collected, passing tests:
`test_solve_floor_9`, `test_get_key_needs_broom`, `test_live_wires_electrocute`,
`test_wires_dead_after_tm_23`, plus `test_wait_advances_tm_by_six` added with the clock fix.

### 10. RESOLVED — floor-9 escape assertions were vacuous

`tests/test_full_game_escape.py` used `return failures` / `return 1` / `return 0` instead of
assertions, so a broken route passed silently. Converting them to real assertions exposed
a genuine bug: Francis was electrocuted before reaching the button, because the old model
counted a WAIT as +1 instead of +6. With the source-accurate clock both published routes
escape cleanly.

## Confirmed still-open

1. **OPEN — `TI`/`TM` is documented as a 9th-floor-only variable** (`KIDNAPPED_OCR.txt:44`).
   Consistent with the fixes above, but the line-1050 reading has not been cross-checked
   against a second raster or the corrected transcription.
2. **RESOLVED 2026-12-10 — line 362 is `IF (A=16)*(DP=0) THEN 366 ELSE IF E>0 PRINT" EAST"...` (pixel-read) and printed 545 is `IF A=16 IF DP=0 IF E$="NHA"`: DP (doberman-dead) throughout, never DF.** Original note: The `DF`/`DP` piranha-dead lifecycle is not
   established; the floor-8 `piranha_dead` flag is a reasonable model but unproven.
3. **RESOLVED 2026-12-10 — line 1505 is a room-14 notice; the fatal early GET is printed 466 (`IF((A=14)*(E$="NHA")*(PF=0))+((A=17)*(E$="MAN"))+((A=58)*(E$="TOR"))THEN7000`) - ported in floor_8.py; the A=17/MAN and A=58/TOR clauses are read but UNPORTED (target items unidentified).** Pixel-read: `388 IF(A=16)*(DP=0)THEN1500ELSEIF(A=14)*(PF=0)THEN1505ELSEIF(A=25)*(SC=0)THEN1510ELSEIF(A=35)*(PM=0)THEN1515...` (A=14, NOT 11 - the OCR was wrong) and `1505 PRINT"AQUARIUM IS FULL OF PIRANHA FISH.":GOTO390`. It is a room-14 notice shown while PF=0. The port has no equivalent text; PF's setter is unread (port gap, see follow-up).
4. **RESOLVED 2026-12-10 — carry cap = 7 (printed 480, pixel-read); commits a661a7c, 3e1e58f.** Original note: Unverified whether
   the harness honours it.
5. **461 RESOLVED 2026-12-10 (pixel-read 600 dpi).** 461 = `IFE$="GHT"ORE$="APE"IFA=10IFC1=0THENPRINT"CABINET IS LOCKED":GOTO5000ELSE...` (flashlight/tape spawn in room 10, CF/CT once); 462 = `IFA=7IFKY=0IFE$="KEY"IFI(4)<>1THENPRINT"YOUR ARM IS TOO SHORT TO REACH IT.":GOTO5000...`.  Port matched except the missing final period (fixed).  Also independently confirmed 466 `A=17,MAN` (resolves the earlier 16-vs-17 doubt).  805 still unlocated.
6. **OPEN — transcription queue Q1, Q2, Q4** (`/home/chris/projects/kidnap-decoder/audit/OPEN_REGION_QUEUE.json`).

## Test status

`/usr/bin/python3 -m pytest tests/ -q -W error::pytest.PytestReturnNotNoneWarning`
→ **114 passed, 1 error**
(the error is pre-existing and unrelated: `tests/test_navigation.py::test_floor` — missing
`floor_num` fixture).

## Delegation routing notes

- Delegation model is selected in `~/.hermes/config.yaml` → `delegation.model` (flat string).
- For MiniMax, use the **bare** model id: `MiniMax-M4`, `MiniMax-M3.1-Flash`.
  - `minimax/MiniMax-M4` → provider-resolution failure.
  - `{'default': 'minimax/MiniMax-M4'}` → `unknown model "{'default': ...}"`.
- Task-level `model` pins do **not** control the effective child route.
- Known-good config shape:
  ```yaml
  delegation:
    backend: m4
    model: 'MiniMax-M4'
    provider: 'minimax'
  ```

## 2026-12-10 addendum - fatal-noun traps (printed 466 / 600)

* `E$` = last 3 letters of the typed noun, so the traps fire on nouns that are not in the item DATA.
* **466 (GET):** `(A=14,NHA,PF=0)+(A=17,MAN)+(A=58,TOR) -> 7000`.  A=17 read by vision x3 + OCR ("l7"); not independently pixel-verified against 16.
* **600 (D(B)=3 = CLIMB/GO/ENTER):** `(A=16,MAN)+(A=58,TOR) -> 7000`, `(A=41,IRE)+(A=64,AND) -> 7200`, `A=25,IRS,SC=0 -> "STEP IS MISSING"` (pixel-read, 800 dpi).
* Ported in `floors/traps.py` (wired into floor 2 and floor 8 `handle_command`); tests in `tests/test_fatal_noun_traps.py`.
* **Inference, not source:** TOR@58 = ALLIGATOR (Gunness walkthrough), MAN = DOBERMAN.  The source only gives the 3-letter tail, so ANY noun ending MAN/TOR in those rooms kills, as in the original.
* **Also ported (cae50c4+1):** 41/IRE (floor 5, "the fire roars" - inferred FIRE) and 64/AND (floor 1) -> 7200; room 25 `IRS` + SC=0 -> "STEP IS MISSING! YOU FELL DOWN THE STAIRS" + 7200 (floor 7). Floor-to-room mapping is from the port's room tables, noun targets are inferred (source gives only the 3-letter tail).

## 2026-12-10 floor 6 review

* **JUMP (printed 800)** was too lenient: the port let you jump from ledge 34 with no balloon and refused ledge 36.  Source: from A=34 or A=36 you survive only with `I(25)=1 AND BO=2` (inflated balloon tied to string, carried); otherwise 7100 `YOU LOOK LIKE A PANCAKE!` (death).  Fixed in `Floor6Engine._jump`; both ledges land on floor 5 room 43.  7100's follow-up is read as the 7300 restart text - not pixel-confirmed.
* **PUT/DROP/GIVE DOLLAR at room 32 (printed 550)** is in verb-code-2 (DROP, PUT, GIVE, PAY).  kidnapped.py folds PUT->DROP before the engine, so the string purchase was unreachable by `PUT DOLLAR`; the Gunness replay only passed because JUMP was lax.  Fixed: noun ending LAR in the store room buys the string for any of PUT/DROP/GIVE/PAY.
* Port extension kept, not in source: `GO DOWN` from a ledge (608 is `E$="DOW"` = WINDOW, not a direction).
* Floor 6 vault, balloon inflate/tie (950/835), ledge climbing (610) and gun (960) already matched the source.

## 2026-12-10 floor 8 second pass (printed 540 / 545, pixel-read 700 dpi)

* 540: `A=14, E$="ILL"` -> `YOU DROP PILL IN THE AQUARIUM`, PF=1, pill vanishes (K3=15), tank piranha renamed `SLEEPING PIRANHA`.  Port logic matched; prose was invented - now the source text.
* 545: `A=16, DP=0, E$="NHA"` -> `PIRANHA DEVOURS DOBERMAN PINCHER THEN DIES OF OVEREATING`, DP=1, piranha renamed `GLUTTONOUS DEAD PIRANHA`, item 57 `EATEN DOBERMAN` becomes fixed scenery in room 16.  Port logic matched (DP=1); prose now source text.  NOT ported: the item renames and the EATEN DOBERMAN scenery (cosmetic).  Note the spelling is PINCHER (earlier comments said PINCHEN).

## 2026-12-10 floor 9 time/darkness (pixel-read 600-700 dpi)

* **220:** `A=1:G=1:FL=9:TM=-2` - the clock starts at **-2**, not 0.  Port started at 0 (wires went dead 2 commands early).  Fixed; `TI=INT(TM/2)` now floors for negatives.
* **300:** `...IF DK=0 AND TM>24 THEN DT=1`; **320:** `PRINT CHR$(29)"POWER FAILURE! IT'S TOO DARK TO SEE!":DT=2:GOTO390`; **390** (pixel-read) `IF DT=2 THEN 7200` per the existing kidnapped.py comment.  The port had NO darkness mechanic.  Added: with the flashlight off and TM>24, the command prints POWER FAILURE and the next command is fatal (7200/7300).  Both published solutions light the flashlight, so they still replay.
* **1050:** `3 HOURS PASS`, TM=TM+5 (+1 from 390 = +6) - matched.  **830:** `IF TM<23 -> ELECTROCUTED` - matched; with TM from -2 the wires die after command 25 not 23.
* Not verified: exactly when 390 tests DT=2 relative to the command (I modelled it as "next command"); whether 24 vs 29 digits misread (24 read once by vision, not cross-checked).

* **Floor 5 line 710 (room 42 sprinkler):** logic already ported; message text was invented, now verbatim ("SPRINKLER TURNED ON. FIRE OUT. BUT YOUR CLOTHES ARE VERY WET. YOU TAKE THEM OFF. YOU ARE NOW NAKED.").  Item 57 rename to WET CLOTHES not ported.

* **Floor 5 stairs (printed 612):** `IF E$="IRS" IF A=25/44/62 THEN A=A+1:GOTO8000` - no FR/clothing test.  The port's naked-player stairs refusal had no source line (only the walkthroughs, which knit anyway); removed 2026-12-10 at Chris's direction.  Walkthroughs (Gunness/Atari) both KNIT CLOTHES before CLIMB STAIRS, so published routes are unchanged.

## 2026-12-10 message sweep, pages 4-5 (pixel-read)

* **7000** is NOT graphics-only: it prints the banner, then `YOU DIE A HORRIBLE AND GRIZZLY DEATH, YOUR BODY TORN TO SHREDS.` and `GOTO7300` (skips 7200).  MAN/TOR traps and the early GET PIRANHA now use this text; 41/IRE, 64/AND and the stair fall (-> 7200) keep "KILLED!".
* **7100** = `YOU NOW LOOK LIKE A PANCAKE!` (no GOTO; falls into 7200/7300).  Port had "YOU LOOK LIKE...".
* **1500** spells it `VISCIOUS` (source misspelling) - port had VISCOUS.
* Subagent (MiniMax Flash, Tesseract-assisted) transcribed pages 4-5; port strings still to be diffed: floor 3 Hyde text, 985/990/993/995 rope/plant texts, 1530/1540 pool texts, 5000 YOU NEED A KEY, 6000 OUT. YOU'VE MADE IT.

## 2026-12-10 verbatim sweep, page 3 handlers 605-618 (800 dpi pixel reads)
* 607 (`E$="OPE"` rope, floor 1): else-branch `YOU DON'T KNOW HOW TO WALK A TIGHTROPE`.  Port had "There is no rope to climb." -> fixed.
* 610 (`DGE`, A=7): `LEDGE BREAKS!` -> 7200 (floor 9 room 7).  Port had none -> added fatal.
* 612/615: 612 matches (done earlier).  615 `IFE$="OOR" IF A=24/43/30/65 ... IF G(...)=0 THEN PRINT"THE DOOR'S LOCKED":GOTO5000 ELSE A=A+1` - NOT ported/checked.
* 616 (`IT'S STUCK! YOU'RE NOT STRONG ENOUGH TO OPEN IT!`, floor 3 steel door) -> fixed text.  Source tests A=55 and a flag then goes A=57 (GO DOOR, no OPEN needed); port still requires OPEN first - logic not changed.
* 617 `YOU SLIDE THROUGH HOLE IN FLOOR` (A=58 transition): port's TRANSITION protocol can't carry text; not printed.
* 618 chair text -> fixed (prefix before room look).  Failure `YOU CAN'T REACH IT` already matched.
* Still to read: 620-630 OPEN handlers, 800-850 handlers (805 = `UMBRELLA WASN'T OPEN!`), 975-1050 and 1500-1540 texts, pages 1-2.

## 2026-12-10 verbatim sweep, 620-650 (800 dpi pixel reads)
* **620** OPEN door: A=55 (floor 3 steel door) needs JK=1 (Hyde) else 616 "stuck"; success is GOSUB4000, G(1)=1, SD=1, GOTO4900 -> prints "OK!".  A=43/24/65 etc with key item: `DOOR'S OPEN`, else `YOU NEED A KEY`.  Port texts replaced (floor 1 front door, floor 3 steel door "OK!"). Other doors' key-item test (I(56)/I(42)) not compared.
* **625** cabinet (floor 9 room 10, I(58)=1 key): prints only `CABINET'S OPEN`.  Port's extra "Inside: flashlight and tape" removed; items still spawn in the room.  Locked message on missing key in the port ("The cabinet is locked. You need a key.") has no read source; 461 says `CABINET IS LOCKED` for GET - not unified.
* **630** OPEN umbrella: `IF I(39)=1 IF E$="LLA"  K3=39:R$="OPEN POPPIN'S UMBRELLA":GOSUB11` (GOSUB11 = standard item-update, no message line read; port's "You open the umbrella..." is invented, not yet replaced).
* **650** graffiti: A=6 `GRAFFITI: WATCH OUT FOR LIVE ONES`, A=53 `GRAFFITI: DO YOU HAVE A SPLIT PERSONALITY?` - port matches both.
* 830 line partially cropped; next crops: 660-696 READ, 700-850.

## 2026-12-10 verbatim sweep, 660-830 (800 dpi pixel reads)
* **660** note text, **670** `SIGN: STRING COSTS $1.00`, **650** graffiti, **720** `CLICK`, **730** `NOTHING HAPPENS`: match the port.
* **805** (JUMP, floor 4): `IF I(39)=1 IF UM=1 THEN "YOU FLOAT DOWN ONE FLOOR":A=52:GOTO8000 ELSE "UMBRELLA WASN'T OPEN!":GOTO7100`.  Port refused politely without dying; now fatal (message + 7100 pancake text + 7200/7300).  Also dropped the port's room 50/51-only restriction: the source read shows no room test on 805 (800 sends other rooms to 7100).  UNVERIFIED: 800's tail may be `ELSE805` not `ELSE7100` (digits misread-prone); if so 805 is reached from every non-ledge room.  "YOU FLOAT DOWN ONE FLOOR" is not printed (TRANSITION protocol cannot carry text).
* **710** `A$(57)="WET CLOTHES"` etc. confirmed (not ported, cosmetic).
* **830** TIE (A=11 floor 9, noun tail `RES` e.g. WIRES, TM<23): message starts `YOU'RE` - crop cut off; line still to read.
* **630** umbrella OPEN prints nothing itself (GOSUB11); the port's "You open the umbrella..." text is invented and unchanged.

## 2026-12-10 verbatim sweep, 830-845 TIE (800 dpi)
* **830** (floor 9 wires, `RES`): `YOU'RE ELECTROCUTED!` (TM<23) / tape I(57)=1 -> EF=1, `A$(12)="TAPED WIRES "`, GOTO4900 / else `WIRES FALL APART AGAIN`.  Port matches.
* **835** balloon+string -> `INFLATED BALLOON WITH STRING`, BO=2: matches floor 6.
* **840** (floor 1, `OPE`=ROPE, A=64, I(54)=1): sets RS=1, renames item `END OF ROPE TIED TO STAKE`, GOTO4900 -> `OK!`.  No book test: port's `know_rope` gate removed; success text now `OK!`.
* **845** (floor 8, A=17, I(14)=1): `ROPE TIED TO DESK`, item renamed `ROPE HANGING OUT WINDOW` (rename not ported).  Port text replaced.

## 2026-12-10 verbatim sweep, 980-993 (800 dpi)
* **980** DRINK (verb 18) `ION`+I(44) with JK=1 -> `YOU'VE CHANGED BACK!` JK=0.  **982** `UID`+I(45) -> `YOU'VE CHANGED INTO MR. HYDE! YOU ARE VERY STRONG!` JK=1.  Port prose replaced (floor 3).  Port still lets you drink solution when not Hyde (980's JK=1 gate not ported).
* **985** POUR (verb 19) `TER`, A=59, I(57)=1 -> `PLANT GROWS TO CEILING`, item 49 renamed `HUGE PLANT`.  Replaced (floor 2); rename not ported.
* **990** PLAY (verb 20) `UTE`, A=61, I(50)=1, R1=0 -> `INDIAN ROPE RISES UP TO YOU`, item 56 = `END OF ROPE` placed in room 61.  Text replaced (floor 2); port's rope still lives in room 62 - not re-modelled.
* **993** `AND`, A=63 -> `LIBERACE YOU'RE NOT!` (floor 1).  Added PLAY handler; noun matched on last-3 `AND` (GRAND?) - exact noun not pinned; PLAY PIANO will NOT trigger it.
* Still open: 995 THROW text, 1000, 1050, 1500-1540, pages 1-2.

## 2026-12-10 verbatim sweep, 995-1540 (800 dpi pixel reads)
* **995** (floor 1, `OPE`, A=64): RS=0 -> `TIE THE OTHER END FIRST`; RS=1 -> `HOOK ON ROPE CATCHES HOOK NEAR ENTRANCE AND STRETCHES TIGHT`, RS=2.  Port THROW rewritten to this (rope noun must end OPE, room 64).
* **1000** `YOU CAN'T DO THAT NOW.` is the universal fall-through; port's "You can't do that here." replaced everywhere.  **1050** matches.
* **1500** VISCIOUS (done). **1505** matches. **1510** floor 7 stairs text replaced. **1515/1516** floor 6 vault desc: period after MONEY (not comma), `KIDNAPPER IS SCARED` (no period). **1520** floor 5 fire text replaced.
* **1530/1540** (floor 4 pool room, A=49): `A LARGE SWIMMING POOL SPANS ACROSS THE ENTIRE ROOM, DIVIDING IT IN HALF. IT IS VERY DEEP AND IT IS EMPTY.` / `SWIMMING POOL IS FULL OF WATER.`  NOT ported: port's room 49 has a static "A swim room..." desc and the button message is invented.  (Subagent's comma after HALF was wrong; pixel read has a period.)
* 1515/1516 sit in the source's description path; the port still prefixes its own vault prose - cosmetic.
* Still open: pool-room dynamic desc, pages 1-2 (room descriptions, 1-69 and 200-590 handlers).

## 2026-12-20 open-region queue closed (Q1-Q6)

`audit/OPEN_REGION_QUEUE.json` Q1-Q6 are all resolved; evidence in
`audit/F15_ROUND6_PIXEL_READS.md` section 8. Fresh reads closed Q4's 800 tail
as `ELSE 7100` (not 805), Q1's 616 E$ token as `OOR` with `JK=1`, and confirmed
the 7100/7200/7300 texts. Port discrepancies reported, not patched:
`floors/floor_6.py:692-699` (JUMP from non-ledge rooms should hit 7100),
`floors/floor_3.py:452-464` (616 is GO DOOR, not OPEN-first), and 7300's
comma-vs-period in the raster crop.
