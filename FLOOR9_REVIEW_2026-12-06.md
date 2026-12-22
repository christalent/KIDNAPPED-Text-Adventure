# FLOOR 9 CONSOLIDATED REVIEW — 2026-12-06

Two independent reviews were run and cross-checked:

- **Option A** — direct review of `floors/floor_9.py` against
  `KIDNAPPED_SOURCE_CORRECTED.txt`, `KIDNAPPED.BAS`, `KIDNAPPED_OCR.txt`,
  `FLOOR9_GROUND_TRUTH.md`, and the sibling floors.
- **Option B** — an independent read-only review by a delegated subagent
  (25 API calls, 172 s). Note: the delegation ran on `minimax/MiniMax-M3`;
  the `MiniMax-M4` pin did not take effect, so Option B is *independent in
  method* but not in model family.

Every finding below was **re-verified against the source** before inclusion.

---

## VERDICT

Floor 9's **map and item topology are correct** — rooms 1–11, their exits,
and their item placements match the corrected DATA row exactly, and the
elevator puzzle chain (broom → key → cabinet → flashlight/tape → chair →
crawlspace → tape wires → descend) works end to end.

There is **one confirmed content bug**, **two confirmed source-fidelity
divergences** that change player-visible behaviour, and **one confirmed
test-suite defect** that makes the map-verification tests inert.

The prior `FLOOR9_AUDIT_2026-11-03.md` is **stale** — most of its complaints
describe a previous version of the file that has since been fixed.

---

## CONFIRMED DEFECTS

### 1. MAJOR — Invented `SLEEPING PILL` spawn in room 10

`floors/floor_9.py:577-581`

```python
if (t == "CHAIR" and self.state.location == 10
        and "SLEEPING PILL" not in self._room_items[10]):
    self._room_items[10].append("SLEEPING PILL")
    msg += (" As the chair settles, a SLEEPING PILL rolls out from "
            "underneath it.")
```

**Wrong.** `SLEEPING PILL` is a floor-8 object. `KIDNAPPED_SOURCE_CORRECTED.txt:29`
places it at **room 16**, and `floors/floor_8.py:119` already lists it there.
Floor 9's rooms 1–11 match the source's room 1–11 inventory exactly, so this
pill is an unauthorised second copy.

**Impact.** A player can obtain a sleeping pill on floor 9 without solving
floor 8, and the pill becomes renewable (take it on floor 8, drop the chair
on floor 9 for another) — which undermines floor 8's aquarium/piranha puzzle,
where the pill must be consumed exactly once.

**Fix.** Delete the branch. The alias-table entries at lines 244–245 are
harmless and can stay (they let `GET PILL` resolve to the floor-8 object).

---

### 2. MAJOR — Source electrocution is a DEATH; the port refuses instead

`floors/floor_9.py` (live-wires refusal, around the `wires_live` handler)

The source is unambiguous:

```
KIDNAPPED.BAS:125  4015 IFA=11 AND E$="RES" THEN IF TI<23 THEN PRINT"YOU'RE ELECTROCUTED!":GOTO7200
KIDNAPPED.BAS:168  7200 PRINT"YOU HAVE DIED A TERRIBLE AND GRUESOME DEATH, YOUR BODY TORN TO SCREDS.":GOTO7300
KIDNAPPED_SOURCE_CORRECTED.txt:103  7200 PRINT"YOU SEEM TO HAVE GOTTEN YOURSELF KILLED!"
```

`GOTO7200` is the death routine, then `GOTO7300` restarts from the 9th floor.
The port prints *"The wires are live! You can't tape them safely."* and the
player continues playing.

**This is a divergence on a lethal puzzle, and it is undocumented.** The
module header at `floor_9.py:196-197` explicitly claims the code
"Mirrors the BASIC check `IF TH<23 THEN ELECTROCUTED`" — it does not.

**Fix.** Either reproduce the death path, or record the softening as a
deliberate, documented divergence in the module header.

---

### 3. MAJOR — The source's room-5 CLOCK lever was removed

`floors/floor_9.py` — `MINUTES_PER_TURN = 10` (line ~204); CLOCK handler
at lines 703-705.

```
KIDNAPPED.BAS:162  6010 IFA=5 AND E$="OCK" THEN PRINT"TIME: ";:TI=INT(TI/2):IF TI<23 THEN PRINT"IT'S NOT YET MIDNIGHT":GOTO5000ELSE PRINT"PM,":GOTO5000
```

In the source, **examining the clock in room 5 doubles the hour** (`TI=INT(TI/2)`).
That is the player's explicit lever for reaching the `TI >= 23` safe window —
you look at the clock repeatedly to accelerate time. The source's pacing is a
deliberate puzzle beat.

The port replaces this with a flat 10 minutes per turn and a CLOCK handler that
only *reports* the time. The lever is gone, and the puzzle collapses to
"six turns and wait".

**This is undocumented divergence** — the header does not say the source's
clock-doubling is deliberately not implemented.

---

### 4. MAJOR — `TIE` is a cross-floor verb collision

`floors/floor_9.py:416-417`

```python
if verb in ("TIE", "TAPE"):
    return self._use("TAPE"), False
```

`TIE` is floor 8's rope-tying verb:

```
floors/floor_8.py:38   TIE ROPE CLIMB ROPE
floors/floor_8.py:44  * In 17 the rope is tied to the open window frame: TIE ROPE, then
floors/floor_8.py:239 if verb == "TIE":
```

On floor 9, typing `TIE ROPE` silently tapes the live wires instead. Since
`TIE` is a source-global verb (`E$` dispatch), hijacking it on one floor to
mean something else is a genuine collision, and it can succeed at fixing the
elevator.

**Fix.** Remove `TIE` from the floor-9 alias; let it fall through to the
"You can't do that." path.

---

### 5. MAJOR (test suite) — `test_floor9_map.py` cannot fail

`tests/test_floor9_map.py` — lines 69, 79, 99, 108, 113, 126, 150, 164, 204

Nine test functions compute an error list and `return` it instead of asserting:

```python
def test_room_id_set():
    errors = []
    ...
    return errors          # <- pytest ignores the return value
```

A pytest test that returns a non-`None` value **always passes** — the list is
discarded and pytest raises `PytestReturnNotNoneWarning`.

**Proof.** Running the file with the warning promoted to an error fails all
nine:

```
$ /usr/bin/python3 -m pytest tests/test_floor9_map.py -q -W error::pytest.PytestReturnNotNoneWarning
FFFFFFFFF                                                                [100%]
```

Before that flag, the suite reported `108 passed` — those nine passes were
meaningless. This is the same "grade a guess against itself" failure mode the
2026-11-03 audit warned about, reintroduced in a new form.

**Fix.** Replace each `return errors` with `assert not errors, errors`.

---

## MINOR

### 6. `CLIMB` accepts an empty noun and accepts a carried chair

`floors/floor_9.py:479-489`

The empty-noun guard is skipped when the noun is empty, and `chair_carried`
lets the player climb while still holding the chair — leaving the chair in
inventory in room 11 rather than standing in the elevator. The source
(`KIDNAPPED.BAS:123`, `4005 IFA=10 AND E$="CHAIR"`) requires the chair as an
explicit noun.

### 7. `DROP` can duplicate room items

`floors/floor_9.py:573` — `append()` with no duplicate check. Dropping the
broom in room 3 yields `['LONG BROOM', 'LONG BROOM']`; `_look()` prints it
twice. This matches the house-wide idiom in floors 6 and 8, so it is a
convention issue rather than a floor-9 deviation.

### 8. `EXAMINE <noun>` falls through to a generic response for absent objects

`floors/floor_9.py:696` guards on `loc == 11`, but the fallback at line 738
returns *"You examine the WIRES."* in a room with no wires.

### 9. Source citation in the module header names a variable that does not exist

`floors/floor_9.py:196` and `:327` cite `IF TH<23 THEN ELECTROCUTED`. The
BASIC listing uses **`TI`**, and there is no `TH` variable anywhere in
`KIDNAPPED.BAS`. The behaviour is right; the citation will mislead the next
auditor.

### 10. `TAPE` vs the source's `ELECTRIC TAPE`

`floors/floor_9.py:241-243` — the source creates the item as `ELECTRIC TAPE`
(`KIDNAPPED.BAS:71`, `1020 ... A$(J)="ELECTRIC TAPE"`). The port makes `TAPE`
canonical and `ELECTRIC TAPE` an alias. Cosmetic; undocumented.

---

## LATENT (currently unreachable)

### 11. `on_enter()` resets all floor-9 state

`floors/floor_9.py:363` — `on_enter()` calls `self.__init__(self.state)`,
resetting the clock, cabinet state, tape state, elevator repair, and the
room-item tables.

**Not exploitable today:** floor 8 has no up-link to floor 9 (the descent is
one-way), so `on_enter()` only ever runs at game start. It becomes a
gameplay-breaking reset if bidirectional travel is ever restored. Confirmed by
probe — after re-entry, `elevator_fixed` and `tape_used` both revert to
`False`, and the cabinet's `FLASHLIGHT`/`TAPE` vanish from room 10 if the
player left them there.

### 12. Global turn counter is clobbered by the floor-local counter

`floors/floor_9.py:351-356` — `_advance_time()` writes the floor-local turn
count into `state.turns`, replacing the game-wide counter. Probe: with
`state.turns = 137`, one floor-9 action leaves `state.turns == 1`.

### 13. Unreachable branch: `loc == 17`

`floors/floor_9.py:679` — `if t == "OPEN WINDOW" and loc == 17`. Floor 9
contains rooms 1–11 only.

---

## SOURCE-ACCURATE — CONFIRMED AND CLEARED

- Room topology: rooms 1–11, exits, and item lists match
  `KIDNAPPED_SOURCE_CORRECTED.txt` and the pixel audit.
  `Floor9Engine.verify_exits()` → `✅ All exits consistent (11 rooms)`.
- Item placements: `PAPER NOTE`/`DESK`/`CHAIR` (2), `LONG BROOM` (3),
  `TV SET`/`CLOCK` (5), `GRAFFITI ON WALL` (6), `OPEN WINDOW` (7),
  `TRAP DOOR IN CEILING`/`DOWN BUTTON` (9), `CABINET` (10),
  `ENDS OF 2 LIVE WIRES` (11). Matches the corrected DATA row exactly.
- Room 12 correctly absent — not in `ROOMS`, no exit targets it,
  `get_room(12)` returns `None`.
- Runtime item creation: `FLASHLIGHT` and `TAPE` are held back from room 10
  until the cabinet opens; the key is held back from room 7 until fished with
  the broom. Matches `KIDNAPPED.BAS:1020` / `:1030` in substance.
- Key-on-ledge gate and cabinet gate both behave correctly.
- The 23:00 threshold itself is source-exact in value
  (`wires_live = total < 23 * 60` ⇔ `TI<23`).
- Verb-linked crossings (9↔11 via `CLIMB CHAIR`, 11 `D=9`) match the house
  convention used by floor 8's rope crossing.
- `PRESS BUTTON` in room 9 with the elevator fixed returns
  `("TRANSITION:floor_8:13", True)` — the established marker format.
- `GO DOWN` in room 9 is correctly refused.
- No `KeyError` paths: all `_NOUN_ALIASES` lookups use `.get()`;
  `_room_items` uses `.get()`/`.setdefault()`. ~40 command paths probed
  without an exception.
- No dangling verb handlers — every verb in `handle_command` resolves to an
  existing method returning a `(text, transition)` 2-tuple.
- The port uses *global* room numbers, consistent with `ON A GOTO 11..75`.

---

## PRIOR AUDIT CLAIMS THAT ARE NOW STALE

`FLOOR9_AUDIT_2026-11-03.md` describes a previous version of the file. These
are **no longer present** and should not be re-applied:

1. "The old port had rooms 1–11 and 13–17" — current code has rooms 1–11 only;
   floor 8 owns 13–17. `test_forbidden_rooms_absent` / `test_no_room_12` pass.
2. "Rewrite Floor 9 with rooms 1–12" — stale. Room 12 has no exits, no items,
   and is absent from both walkthroughs; excluding it is the evidence-supported
   choice.
3. "An invented 11→13→14→15→11 cycle" — not present; room 11 has `{"D": 9}`.
4. "Invented vertical links room 3 U=4 and room 4 D=3" — not present.
5. "`SMALL KEY` in room 16 instead of `SLEEPING PILL`" — not present; room 16
   is floor 8 and holds `SLEEPING PILL`.
6. "Missing room-7 and room-10 items" — not present.
7. "Circular `test_all_floors_map.py::SOURCE_PAIRS` comparison" — the floor-9
   map test was rewritten to compare against
   `tests/authoritative_tables.py::FLOOR9_ROOMS`. Still test-local rather
   than pixel-derived, and see finding 5 — the comparison is correct but
   unenforced.

**One item the prior audit missed entirely:** the `SLEEPING PILL` spawn
(finding 1). The audit focused on map/room drift and missed an item-level
content bug.

---

## TEST RUN

```
$ /usr/bin/python3 -m pytest tests/ -q
108 passed, 13 warnings, 1 error
```

- **`pytest` is not in the default `python3` on PATH** (that is the Hermes
  venv). `/usr/bin/python3` has pytest 8.x/9.x and was used here. The repo has
  no `.venv`.
- **The 1 error is not floor-9 related:**
  ```
  tests/test_navigation.py:4: def test_floor(floor_num):
  E       fixture 'floor_num' not found
  ```
  `tests/test_navigation.py` is a helper module whose plain function pytest
  mistakenly collects. It should be renamed or given `@pytest.mark.parametrize`.
  As it stands the suite's exit code is non-zero on a clean tree.
- **13 `PytestReturnNotNoneWarning`s** — see finding 5. Nine of these are
  floor-9 map tests that cannot fail.

---

## SUGGESTED ORDER OF WORK

1. Fix finding 5 (assert instead of return) — cheap, and it un-arms nine
   tests so any real map regression starts failing.
2. Fix finding 1 (delete the sleeping-pill spawn).
3. Decide finding 2 and finding 3 (death path and clock lever) — both are
   player-visible behaviour changes, so they are design calls, not just
   code fixes. If the softening is intentional, document it in the header.
4. Fix finding 4 (`TIE` collision) — one-line removal.
5. Then the minors, then the latent ones.

---

*Review performed 2026-12-06. Option A direct; Option B delegated
(independent method, same model family — M3, not M4). All findings
re-verified against the source before inclusion. No files were modified.*
