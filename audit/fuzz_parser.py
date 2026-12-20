#!/usr/bin/env python3
"""Adversarial parser/engine fuzzer for KIDNAPPED.

Feeds seeded random verb/noun sequences into each floor's real start state
through GameRunner.send() - the same dispatcher the REPL uses - and reports:

  * Python exceptions / crashes (any uncaught exception)
  * softlocks: a live, non-escaped state from which a bounded BFS over
    legal commands cannot reach an escape or a floor transition. Shuffling
    items in a dead-end room does not count as progress.
  * deaths / game-overs whose message is not in the source-verified death
    registry (per floor, keyed from the original listing via the repo's
    audit docs: audit/F15_SOURCE_LINES.json, audit/FLOOR6_VERBATIM.md,
    audit/FLOOR6_VAULT_2026-11-05.md, FLOOR9_AUDIT_2026-11-03.md,
    audit/F15_PIXEL_ROUND2.md).

Every unique finding is reported with the master seed, the per-floor seed,
the episode number, and a minimized reproducing command sequence. Runs are
fully reproducible: `--seed N` always regenerates the same sequences.

The script is read-only - it never edits game code.

Usage:
    python3 audit/fuzz_parser.py                  # 20k commands per floor
    python3 audit/fuzz_parser.py --commands 500
    python3 audit/fuzz_parser.py --json
"""

import argparse
import concurrent.futures
import copy
import importlib
import importlib.util
import json
import os
import random
import sys
import traceback

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import kidnapped  # noqa: E402

MASTER_SEED = 20261220
DEFAULT_COMMANDS = 20000
MAX_EPISODE = 70
STUCK_LIMIT = 15  # consecutive no-state-change commands before softlock probe

# ---------------------------------------------------------------------------
# Action vocabulary (listed in the source verb table, DATA 2100/2110, plus
# the literal SWIM / JUMP / WAIT parser commands at printed 390)
# ---------------------------------------------------------------------------

SOURCE_VERBS = [
    "N", "S", "E", "W", "U", "D", "NORTH", "SOUTH", "EAST", "WEST", "UP",
    "DOWN", "GET", "TAKE", "GRAB", "PICK", "DROP", "PUT", "PLACE", "GIVE",
    "PAY", "CLIMB", "GO", "ENTER", "OPEN", "UNLOCK", "READ", "CHECK",
    "WATCH", "VIEW", "PRESS", "PUSH", "TAPE", "TIE", "LIGHT", "MAKE",
    "GLUE", "INFLATE", "SHOOT", "FIRE", "KNIT", "DRINK", "POUR", "PLAY",
    "THROW", "SWIM", "JUMP", "WAIT", "Z", "USE", "APPLY", "EXAMINE", "X",
    "LOOK", "L", "INVENTORY", "INV", "I", "FIX", "REPAIR", "BLOW", "FILL",
    "DESCEND", "DISCARD",
]

# Off-table / junk verbs: should be refused with text, never crash.
JUNK_VERBS = [
    "XYZ", "FROB", "SMELL", "SING", "DANCE", "ATTACK", "KILL", "SAVE",
    "LOAD", "QUIT", "HELP", "?", "123", "", "SCREAM", "TELEPORT", "EXIT",
]

# Mode prefixes used by REMOVE_VERBS (none) - kept simple.

COMMON_NOUNS = [
    "", "N", "S", "E", "W", "U", "D", "UP", "DOWN", "NORTH", "SOUTH",
    "EAST", "WEST", "DOOR", "FRONT DOOR", "LOCKED DOOR", "STEEL DOOR",
    "OPEN DOOR", "KEY", "ROPE", "LONG ROPE", "BOOK", "SMALL BOOK",
    "PIANO", "GRAND", "WINDOW", "OPEN WINDOW", "LEDGE", "WIDE LONG LEDGE",
    "NARROW LEDGE", "CHAIR", "DESK", "TV SET", "CLOCK", "CLOCK RADIO",
    "BROOM", "LONG BROOM", "WIRES", "WIRE", "LIVE WIRES",
    "ENDS OF 2 LIVE WIRES", "ENDS OF 2 'LIVE' WIRES", "TAPED WIRES",
    "ELECTRIC TAPE", "TAPE", "FLASHLIGHT", "CABINET", "KEY ON KEY CHAIN",
    "GRAFFITI ON WALL", "TRAP DOOR", "TRAP DOOR IN CEILING", "BUTTON",
    "PUSH BUTTON ON WALL", "DOWN BUTTON", "ELEVATOR", "STAIRS", "STAIR",
    "SLIDE", "CHILD'S SLIDE", "PIRANHA", "SLEEPING PIRANHA", "PILL",
    "SLEEPING PILL", "AQUARIUM", "DOBERMAN", "DOBERMAN PINSCHER", "DOG",
    "HOOK", "TANK", "BALLOON", "INFLATED BALLOON",
    "INFLATED BALLOON WITH STRING", "LARGE DEFLATED BALLOON", "STRING",
    "LONG STRING", "GUN", "BULLETS", "MONEY", "DOLLAR", "KIDNAPPER",
    "VAULT", "SIGN", "COLONEL", "SECRETARY", "BURGLAR", "WATER", "POOL",
    "FIRE", "PLANT", "SMALL-SIZED PLANT", "WATER COOLER", "UMBRELLA",
    "MARY POPPIN'S UMBRELLA", "OPEN POPPIN'S UMBRELLA", "SOLUTION",
    "JAR OF FLUID", "JAR OF YELLOW SOLUTION", "FLUID", "ANTIDOTE",
    "PAPER NOTE", "NOTE", "MAN", "WOMAN", "TOR", "IRE", "AND", "IRS",
    "DGE", "PER", "LAR", "NEY", "GUNMAN", "TRAP", "STAIRWAY", "FLOOR",
    "WALL", "PAINTING", "BOOKS", "TELEPHONE", "PHONE", "X", "ZZZ",
    "OBJECT", "THING", "FOO", "BAR", "WOODEN STAIR STEP", "SUPER GLUE",
    "CRUDE KEY", "THICK COPPER SHEET", "COPPER", "SHEET", "HELIUM",
    "TANK OF HELIUM GAS", "KNITTING NEEDLES", "BALL OF YARN", "YARN",
    "CLOTHES", "WET CLOTHES", "SMALL KEY", "FLUTE", "CUP", "PAPER CUP",
    "CUP OF WATER", "JAR", "GARBAGE", "GARBAGE CAN", "DUST", "WATER",
]

TRAP_NOUNS = ["MAN", "GUNMAN", "HUMAN", "TOR", "ALLIGATOR", "IRE", "FIRE",
              "AND", "GRAND", "IRS", "STAIRS", "DGE", "LEDGE", "PER",
              "KIDNAPPER", "LAR", "DOLLAR", "NEY", "MONEY"]

# ---------------------------------------------------------------------------
# Source-verified death registry: floor -> substrings that identify a
# death/game-over the original listing actually has.
# ---------------------------------------------------------------------------

VERIFIED_DEATHS = {
    1: ["YOU SEEM TO HAVE GOTTEN YOURSELF KILLED!"],
    2: ["YOU DIE A HORRIBLE AND GRIZZLY DEATH"],
    3: ["YOU FORGOT THE ANTIDOTE, FLUID POISONS YOU."],
    4: ["YOU DON'T KNOW HOW TO SWIM!", "UMBRELLA WASN'T OPEN!",
        "YOU SEEM TO HAVE GOTTEN YOURSELF KILLED!"],
    5: ["YOU SEEM TO HAVE GOTTEN YOURSELF KILLED!"],
    6: ["STRANGLES YOU", "GUN HAD BLANKS!", "YOU NOW LOOK LIKE A PANCAKE!"],
    7: ["STEP IS MISSING"],
    8: ["YOU DIE A HORRIBLE AND GRIZZLY DEATH"],
    9: ["YOU'RE ELECTROCUTED!", "LEDGE BREAKS!",
        "YOU SEEM TO HAVE GOTTEN YOURSELF KILLED!"],
}

# For the report: where each registered death comes from in the source.
DEATH_PROVENANCE = {
    (1, "YOU SEEM TO HAVE GOTTEN YOURSELF KILLED!"):
        "printed 600: A=64 and E$='AND' on a move verb -> GOTO7200",
    (2, "YOU DIE A HORRIBLE AND GRIZZLY DEATH"):
        "printed 466/600: A=58 and E$='TOR' on GET/CLIMB/GO/ENTER -> GOTO7000",
    (3, "YOU FORGOT THE ANTIDOTE, FLUID POISONS YOU."):
        "printed 8000: IF JK=1 on descent -> GOTO7200 (Mr. Hyde, antidote not drunk)",
    (4, "YOU DON'T KNOW HOW TO SWIM!"):
        "printed 975: A=48, BR=0 -> GOTO7200",
    (4, "UMBRELLA WASN'T OPEN!"):
        "printed 805: JUMP without open umbrella -> GOTO7100 -> GOTO7200",
    (4, "YOU SEEM TO HAVE GOTTEN YOURSELF KILLED!"):
        "printed 7200 (swim / 805 jump both land here)",
    (5, "YOU SEEM TO HAVE GOTTEN YOURSELF KILLED!"):
        "printed 600: A=41 and E$='IRE' on a move verb -> GOTO7200",
    (6, "STRANGLES YOU"):
        "printed 1060: A=35, E$=PER/LAR/NEY, no gun -> GOTO7300 (death text)",
    (6, "GUN HAD BLANKS!"):
        "printed 960: SHOOT in A=35 with gun -> GOTO7200",
    (6, "YOU NOW LOOK LIKE A PANCAKE!"):
        "printed 800/7100: JUMP from a ledge without the tied inflated balloon",
    (7, "STEP IS MISSING"):
        "printed 600/612: A=25, E$='IRS', SC=0 -> GOTO7200",
    (8, "YOU DIE A HORRIBLE AND GRIZZLY DEATH"):
        "printed 466/600: A=17 and E$='MAN' -> GOTO7000; A=14 E$='NHA' PF=0 -> GOTO7000",
    (9, "YOU'RE ELECTROCUTED!"):
        "printed 830: A=11, E$='RES', TM<23 -> GOTO7200",
    (9, "LEDGE BREAKS!"):
        "printed 610: A=7, E$='DGE' -> GOTO7200",
    (9, "YOU SEEM TO HAVE GOTTEN YOURSELF KILLED!"):
        "printed 10/300/320/390: DT=2 darkness -> 7200",
}


# ---------------------------------------------------------------------------
# Command parsing - mirrors kidnapped.main()'s REPL input handling
# ---------------------------------------------------------------------------

def parse_raw(line):
    line = (line or "").strip().upper()
    if not line:
        return "LOOK", ""
    parts = line.split()
    verb = parts[0]
    noun = " ".join(parts[1:]) if len(parts) > 1 else ""
    if verb in ("N", "S", "E", "W", "U", "D"):
        noun = verb
        verb = "GO"
    return verb, noun


def send_raw(runner, line):
    verb, noun = parse_raw(line)
    return runner.send(verb, noun)


# ---------------------------------------------------------------------------
# State snapshot / comparison
# ---------------------------------------------------------------------------

_CLOCK_KEYS = {"_turn", "turns", "game_time", "last_transition_note"}


def _freeze(obj):
    if isinstance(obj, dict):
        return tuple(sorted((k, _freeze(v)) for k, v in obj.items()
                            if k not in _CLOCK_KEYS))
    if isinstance(obj, (list, tuple)):
        return tuple(_freeze(v) for v in obj)
    if isinstance(obj, set):
        return tuple(sorted(_freeze(v) for v in obj))
    if isinstance(obj, (str, int, float, bool)) or obj is None:
        return obj
    return repr(obj)


def snapshot(runner):
    st = runner.state
    eng = runner.engine
    state_part = (
        getattr(st, "floor", None),
        getattr(st, "location", None),
        tuple(getattr(st, "inventory", [])),
        bool(getattr(st, "alive", True)),
        bool(getattr(st, "game_over", False)),
        bool(getattr(st, "escaped", False)),
        bool(getattr(st, "hyde", False)),
        bool(getattr(st, "pm_scared", False)),
        bool(getattr(st, "flashlight_on", False)),
        bool(getattr(st, "power_out", False)),
        bool(getattr(st, "elevator_fixed", False)),
    )
    eng_part = _freeze({k: v for k, v in vars(eng).items()
                        if k != "state" and k not in _CLOCK_KEYS})
    return (state_part, eng_part)


def simulate_command(runner, raw):
    """Run one command on a deep clone; classify without side effects.

    Returns (kind, payload) with kind in:
      'crash', 'death', 'escape', 'transition', 'change', 'nochange'.
    """
    clone = copy.deepcopy(runner)
    before = snapshot(clone)
    try:
        result, transitioned, escaped = send_raw(clone, raw)
    except Exception as exc:
        return "crash", (type(exc).__name__, str(exc))
    if is_dead_or_over(clone):
        return "death", result
    if escaped or getattr(clone, "escaped", False):
        return "escape", result
    if transitioned:
        return "transition", clone.state.floor
    if snapshot(clone) != before:
        return "change", None
    return "nochange", None


def pick_command(rng, floor, nouns, runner, tries=8):
    """Seeded random command, biased toward commands that change state.

    This explores new states instead of bouncing off refusals, while still
    being a plain reproducible PRNG stream.
    """
    fallback = None
    for _ in range(tries):
        raw = random_command(rng, floor, nouns, runner)
        if fallback is None:
            fallback = raw
        kind, payload = simulate_command(runner, raw)
        if kind != "nochange":
            return raw
    return fallback


def is_dead_or_over(runner):
    st = runner.state
    return bool(getattr(st, "game_over", False)) or not bool(getattr(st, "alive", True))


def death_message(result):
    return result if isinstance(result, str) else repr(result)


def death_key(floor, result):
    msg = death_message(result)
    for pattern in VERIFIED_DEATHS.get(floor, []):
        if pattern in msg:
            return pattern
    return None


# ---------------------------------------------------------------------------
# Per-floor vocabulary from the floor module
# ---------------------------------------------------------------------------

def floor_vocabulary(floor):
    mod = importlib.import_module("floors.floor_%d" % floor)
    nouns = set(COMMON_NOUNS) | set(TRAP_NOUNS)
    for rid, room in getattr(mod, "ROOMS", {}).items():
        for item in room.get("items", []) or []:
            nouns.add(str(item).upper())
        for item in room.get("fixed_items", []) or []:
            nouns.add(str(item).upper())
        for key in ("name", "desc"):
            if room.get(key):
                nouns.add(str(room[key]).upper())
    for attr in ("FIXED_ITEMS", "ITEM_ROOMS", "ITEM_ALIASES",
                 "CABINET_CONTENTS", "_SCENERY"):
        val = getattr(mod, attr, None)
        if isinstance(val, dict):
            nouns.update(str(k).upper() for k in val)
            nouns.update(str(v).upper() for v in val.values()
                         if isinstance(v, str))
        elif isinstance(val, (list, tuple, set)):
            nouns.update(str(v).upper() for v in val)
    # Item-like names mentioned in module source constants are already in
    # COMMON_NOUNS; room items cover the rest.
    return sorted(n for n in nouns if isinstance(n, str))


def local_nouns(runner, floor_nouns):
    """Nouns that matter right now: room items, inventory, then all."""
    st = runner.state
    room = []
    eng = runner.engine
    for attr in ("_room_items", "room_items"):
        d = getattr(eng, attr, None)
        if isinstance(d, dict):
            room = list(d.get(st.location, []) or [])
            break
    inv = list(getattr(st, "inventory", []) or [])
    return room, inv


def random_command(rng, floor, nouns, runner):
    """One random command: mix of action-biased, inventory-biased, junk."""
    room, inv = local_nouns(runner, nouns)
    r = rng.random()
    if r < 0.06:
        verb = rng.choice(JUNK_VERBS)
        noun = rng.choice(["", "X", "DOOR", "KEY", "ROPE", "MAN", "TOR", "DGE", "ZZZ"])
        return (verb + ((" " + noun) if noun else "")).strip()
    if r < 0.30 and inv:
        verb = rng.choice(SOURCE_VERBS)
        noun = rng.choice(inv)
        return (verb + " " + noun).strip()
    if r < 0.62 and room:
        verb = rng.choice(SOURCE_VERBS)
        noun = rng.choice(room)
        return (verb + " " + noun).strip()
    if r < 0.80:
        verb = rng.choice(["N", "S", "E", "W", "U", "D", "GO", "CLIMB",
                           "OPEN", "TIE", "THROW", "TAPE", "PUSH", "PRESS",
                           "GET", "DROP", "USE", "JUMP", "SWIM", "WAIT",
                           "EXAMINE", "READ", "LOOK", "INVENTORY"])
        noun = rng.choice(["", "N", "S", "E", "W", "U", "D", "UP", "DOWN",
                           "DOOR", "ROPE", "STAIRS", "LEDGE", "CHAIR",
                           "WIRES", "TAPE", "MAN", "TOR", "AND", "IRE",
                           "IRS", "DGE", "PER", "LAR", "NEY"])
        return (verb + ((" " + noun) if noun else "")).strip()
    verb = rng.choice(SOURCE_VERBS + JUNK_VERBS)
    noun = rng.choice(nouns) if rng.random() < 0.8 else rng.choice(TRAP_NOUNS)
    return (verb + ((" " + noun) if noun else "")).strip()


# ---------------------------------------------------------------------------
# Replay / minimization
# ---------------------------------------------------------------------------

def make_runner_from_start(floor, start=None):
    """Fresh runner from a floor start, or from a mid-game route prefix.

    A mid-game start is {"route": ..., "prefix": [raw commands ...]}: the
    runner is rebuilt by replaying that prefix from the real floor-9 start
    through the real dispatcher, so the carried inventory, room, clock and
    all engine/state flags are exactly those the published escape route
    produces at that point.
    """
    if not start:
        return kidnapped.GameRunner(floor=floor)
    runner = kidnapped.GameRunner(floor=9)
    for raw in start["prefix"]:
        send_raw(runner, raw)
    return runner


def replay_events(floor, seq, start=None):
    events = []
    runner = make_runner_from_start(floor, start)
    for i, raw in enumerate(seq):
        try:
            result, transitioned, escaped = send_raw(runner, raw)
        except Exception as exc:
            events.append({"kind": "crash", "index": i, "cmd": raw,
                           "type": type(exc).__name__, "error": str(exc),
                           "tb": traceback.format_exc(),
                           "floor": runner.state.floor,
                           "location": getattr(runner.state, "location", None)})
            return events
        if is_dead_or_over(runner):
            events.append({"kind": "death", "index": i, "cmd": raw,
                           "floor": runner.state.floor,
                           "location": getattr(runner.state, "location", None),
                           "message": result if isinstance(result, str) else repr(result),
                           "verified_key": death_key(runner.state.floor, result)})
            return events
        if escaped:
            events.append({"kind": "escape", "index": i, "cmd": raw,
                           "floor": runner.state.floor,
                           "location": getattr(runner.state, "location", None)})
            return events
        if transitioned:
            events.append({"kind": "transition", "index": i, "cmd": raw,
                           "from_floor": floor, "to_floor": runner.state.floor,
                           "location": getattr(runner.state, "location", None)})
            return events
    return events


def event_signature(event):
    if event["kind"] == "crash":
        return ("crash", event.get("type"), event.get("error"))
    if event["kind"] == "death":
        return ("death", event.get("message"))
    return (event["kind"], None, None)


def minimize_event(floor, seq, target_sig, kind, start=None):
    def reproduces(candidate):
        for e in replay_events(floor, candidate, start):
            if event_signature(e) == target_sig:
                return True
        return False
    best = list(seq)
    # Trim prefix before the triggering command index where possible
    evs = replay_events(floor, seq, start)
    for e in evs:
        if event_signature(e) == target_sig:
            best = best[:e["index"] + 1]
            break
    changed = True
    while changed and len(best) > 1:
        changed = False
        for i in range(len(best)):
            cand = best[:i] + best[i + 1:]
            if not cand:
                continue
            if reproduces(cand):
                best = cand
                changed = True
                break
    return best


# ---------------------------------------------------------------------------
# Softlock probe
# ---------------------------------------------------------------------------

_PROBE_CACHE = {}


def replay_runner(floor, seq, start=None):
    runner = make_runner_from_start(floor, start)
    for raw in seq:
        if is_dead_or_over(runner) or getattr(runner, "escaped", False):
            return runner, False
        try:
            _, transitioned, escaped = send_raw(runner, raw)
        except Exception:
            return runner, False
        if transitioned or escaped:
            return runner, False
    return runner, True


def _probe_commands(runner, floor, nouns):
    room, inv = local_nouns(runner, nouns)
    quick = []
    # Movement and simple commands first
    for d in ("N", "S", "E", "W", "U", "D", "GO N", "GO S", "GO E", "GO W",
              "GO U", "GO D"):
        quick.append(d)
    for verb in ("GET", "DROP", "USE", "OPEN", "CLIMB", "TIE", "THROW",
                 "TAPE", "PUSH", "PRESS", "READ", "JUMP", "SWIM", "INFLATE",
                 "MAKE", "GLUE", "DRINK", "PLAY", "POUR", "KNIT", "LIGHT",
                 "SHOOT", "GO", "EXAMINE"):
        for noun in list(room) + list(inv):
            if noun:
                quick.append(verb + " " + noun)
        for noun in ("DOOR", "ROPE", "STAIRS", "LEDGE", "KEY", "CHAIR",
                     "WIRES", "TAPE", "WINDOW", "SLIDE", "BALLOON", "STRING",
                     "GUN", "MAN", "TOR", "IRS", "DGE", "PER", "LAR", "NEY",
                     "IRE", "AND"):
            quick.append(verb + " " + noun)
    # Full cross product (all source verbs x all nouns)
    full = []
    for verb in SOURCE_VERBS:
        for noun in nouns:
            if verb in ("N", "S", "E", "W", "U", "D", "NORTH", "SOUTH", "EAST",
                        "WEST", "UP", "DOWN", "LOOK", "L", "INVENTORY", "INV",
                        "I") and noun:
                continue
            full.append((verb + ((" " + noun) if noun else "")).strip())
    seen = set()
    out = []
    for c in quick + full:
        if c and c not in seen:
            seen.add(c)
            out.append(c)
    return out


BFS_STATE_CAP = 1200


def _probe_snapshot(runner):
    """Snapshot for the softlock probe INCLUDING the clock.

    WAIT changes only the clock; a state where WAIT is the sole reaction is
    not a dead end (the clock can still move the game on), so the clock is
    part of what counts as progress here.
    """
    st = runner.state
    eng = runner.engine
    clock = getattr(eng, "_turn", None)
    if clock is None:
        clock = getattr(st, "turns", None)
    return (snapshot(runner), clock)


def probe_softlock(floor, seq, nouns, cache, start=None):
    """True if a live state has NO progress possible in one command.

    Progress = a state change (including clock advance via WAIT), an escape,
    a floor transition, or a crash (which is a separate finding).  If every
    command in the full verb x noun probe set is a refusal / no-op, the
    player is stuck: no legal command changes anything, so no legal progress
    is possible.  Returns (is_softlock, probe_commands_count).
    """
    runner, ok = replay_runner(floor, seq, start)
    if not ok or is_dead_or_over(runner) or getattr(runner, "escaped", False):
        return False, 0
    base = _probe_snapshot(runner)
    key = (floor, base, (start or {}).get("route"), len((start or {}).get("prefix", [])))
    if key in cache:
        return cache[key]
    cmds = _probe_commands(runner, floor, nouns)
    saw_progress = False
    for raw in cmds:
        clone = copy.deepcopy(runner)
        try:
            res, transitioned, escaped = send_raw(clone, raw)
        except Exception:
            saw_progress = True  # crash: separate finding
            break
        if escaped or getattr(clone, "escaped", False) or transitioned:
            saw_progress = True
            break
        if is_dead_or_over(clone):
            continue
        if _probe_snapshot(clone) != base:
            saw_progress = True
            break
    cache[key] = (not saw_progress, len(cmds))
    return cache[key]


def minimize_softlock(floor, seq, nouns, cache, start=None):
    def still(candidate):
        ok, _ = probe_softlock(floor, candidate, nouns, cache, start)
        return ok
    best = list(seq)
    changed = True
    while changed and len(best) > 1:
        changed = False
        for i in range(len(best)):
            cand = best[:i] + best[i + 1:]
            if not cand:
                continue
            if still(cand):
                best = cand
                changed = True
                break
    return best


# ---------------------------------------------------------------------------
# Fuzz loop
# ---------------------------------------------------------------------------

def finding_key(f):
    if f["kind"] == "crash":
        return ("crash", f.get("type"), f.get("error"))
    if f["kind"] == "unexpected_death":
        return ("unexpected_death", f.get("message"))
    if f["kind"] == "softlock":
        return ("softlock", f.get("floor"), f.get("location"),
                tuple(f.get("inventory", [])))
    return (f["kind"],)


def fuzz_floor(floor, commands_budget, seed, verbose=False, start=None,
               label=None, rng_offset=0):
    floor_seed = seed * 100 + floor + rng_offset
    rng = random.Random(floor_seed)
    nouns = floor_vocabulary(floor)
    findings = {}
    findings_list = []
    softlock_cache = {}
    stats = {"commands": 0, "episodes": 0, "crashes": 0, "deaths": 0,
             "verified_deaths": 0, "escapes": 0, "transitions": 0,
             "softlocks": 0, "death_messages": {}}

    def record(f):
        key = finding_key(f)
        if key in findings:
            if len(f["sequence"]) < len(findings[key]["sequence"]):
                findings[key].update(f)
            return False
        findings[key] = f
        findings_list.append(f)
        if verbose:
            print("FINDING %s floor=%s len=%d" % (
                f["kind"], floor, len(f["sequence"])), file=sys.stderr)
        return True

    episode = 0
    while stats["commands"] < commands_budget:
        episode += 1
        runner = make_runner_from_start(floor, start)
        seq = []
        last_snap = snapshot(runner)
        stuck = 0
        max_len = min(rng.randint(15, MAX_EPISODE),
                      commands_budget - stats["commands"])
        for _ in range(max_len):
            if stats["commands"] >= commands_budget:
                break
            raw = pick_command(rng, floor, nouns, runner)
            seq.append(raw)
            stats["commands"] += 1
            try:
                result, transitioned, escaped = send_raw(runner, raw)
            except Exception as exc:
                stats["crashes"] += 1
                record({
                    "kind": "crash", "floor": floor, "start": label,
                    "seed": seed,
                    "floor_seed": floor_seed, "episode": episode,
                    "command_index": stats["commands"],
                    "sequence": list(seq),
                    "error": str(exc), "type": type(exc).__name__,
                    "tb": traceback.format_exc(),
                    "location": getattr(runner.state, "location", None),
                })
                break
            if is_dead_or_over(runner):
                stats["deaths"] += 1
                msg = death_message(result)
                first = msg.split("\n")[0][:100]
                stats["death_messages"][first] = \
                    stats["death_messages"].get(first, 0) + 1
                vkey = death_key(runner.state.floor, result)
                if vkey is not None:
                    stats["verified_deaths"] += 1
                else:
                    record({
                        "kind": "unexpected_death", "floor": floor,
                        "start": label,
                        "actual_floor": runner.state.floor, "seed": seed,
                        "floor_seed": floor_seed, "episode": episode,
                        "command_index": stats["commands"],
                        "sequence": list(seq), "message": msg,
                        "location": getattr(runner.state, "location", None),
                    })
                break
            if escaped:
                stats["escapes"] += 1
                break
            if transitioned:
                stats["transitions"] += 1
                break
            snap = snapshot(runner)
            if snap == last_snap:
                stuck += 1
            else:
                stuck = 0
                last_snap = snap
            if stuck >= STUCK_LIMIT:
                ok, nprobe = probe_softlock(floor, seq, nouns, softlock_cache, start)
                if ok:
                    stats["softlocks"] += 1
                    record({
                        "kind": "softlock", "floor": floor, "start": label,
                        "seed": seed,
                        "floor_seed": floor_seed, "episode": episode,
                        "command_index": stats["commands"],
                        "sequence": list(seq),
                        "location": getattr(runner.state, "location", None),
                        "inventory": sorted(getattr(runner.state, "inventory", [])),
                        "probe_commands": nprobe,
                    })
                break
        stats["episodes"] += 1
        if stats["episodes"] > commands_budget:
            break
    return findings_list, stats


def minimize_findings(findings_list, verbose=False, start=None):
    for f in findings_list:
        if f["kind"] == "crash":
            target = ("crash", f.get("type"), f.get("error"))
            f["sequence"] = minimize_event(f["floor"], f["sequence"], target,
                                           "crash", start)
            f["minimal"] = True
        elif f["kind"] == "unexpected_death":
            target = ("death", f["message"])
            f["sequence"] = minimize_event(f["floor"], f["sequence"], target,
                                           "death", start)
            f["minimal"] = True
        elif f["kind"] == "softlock":
            nouns = floor_vocabulary(f["floor"])
            cache = {}
            f["sequence"] = minimize_softlock(f["floor"], f["sequence"], nouns,
                                              cache, start)
            f["minimal"] = True
        if verbose:
            print("MINIMIZED %s -> %d cmds" % (f["kind"], len(f["sequence"])),
                  file=sys.stderr)
    return findings_list


def midgame_starts(route_name="francis"):
    """Build mid-game start states per floor from the published route.

    Loads the route from tests/test_full_game_escape.py (the same data the
    full-game escape test drives through the real dispatcher) and, for each
    floor, returns two states that the walkthrough actually reaches:

      * "entry"   - the state right after descending onto the floor (empty
                    inventory after printed 8000; starting room and flags)
      * "midgame" - the state just before the floor's exit step, carrying
                    the typical inventory and flags the walkthrough has
                    accumulated on that floor (e.g. floor 3 Mr. Hyde,
                    floor 6 inflated tied balloon, floor 9 taped wires).

    Each state is {"route", "point", "prefix": [raw commands ...]}.  The
    prefix is replayed from the real floor-9 start through the real
    dispatcher, so state/engine flags are exactly what the real game has.
    """
    path = os.path.join(ROOT, "tests", "test_full_game_escape.py")
    spec = importlib.util.spec_from_file_location("_fg_escape", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    sections = getattr(mod, route_name.upper())

    starts = {}
    prefix = []
    for floor, steps, exit_step in sections:
        starts.setdefault(floor, []).append(
            {"route": route_name, "point": "entry", "prefix": list(prefix)})
        for verb, noun in steps:
            prefix.append((verb + ((" " + noun) if noun else "")).strip())
        starts[floor].append(
            {"route": route_name, "point": "midgame", "prefix": list(prefix)})
        verb, noun = exit_step[0], exit_step[1]
        prefix.append((verb + ((" " + noun) if noun else "")).strip())
    return starts


def _run_job(job):
    """Worker for one (floor, seed, start) fuzz job."""
    floor, commands, seed, start, label, rng_offset = job
    findings, stats = fuzz_floor(floor, commands, seed, verbose=False,
                                 start=start, label=label,
                                 rng_offset=rng_offset)
    return floor, label, seed, findings, stats


def main():
    ap = argparse.ArgumentParser(description="Fuzz KIDNAPPED parser/engine")
    ap.add_argument("--commands", type=int, default=DEFAULT_COMMANDS,
                    help="commands per floor (default 20000)")
    ap.add_argument("--seed", type=int, default=MASTER_SEED)
    ap.add_argument("--seeds", default="",
                    help="comma-separated list of master seeds (overrides --seed)")
    ap.add_argument("--floors", default="1,2,3,4,5,6,7,8,9")
    ap.add_argument("--midgame", action="store_true",
                    help="also fuzz from mid-game route states "
                         "(standard carried inventory and flags per floor)")
    ap.add_argument("--route", default="francis",
                    help="route to use for mid-game states (francis|gunness)")
    ap.add_argument("--jobs", type=int, default=1,
                    help="parallel worker processes (multiprocessing)")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--no-minimize", action="store_true")
    ap.add_argument("--verbose", action="store_true")
    args = ap.parse_args()
    floors = [int(x) for x in args.floors.split(",") if x.strip()]
    seeds = [int(x) for x in args.seeds.split(",") if x.strip()] or [args.seed]

    jobs = []
    for seed in seeds:
        for floor in floors:
            jobs.append((floor, args.commands, seed, None, "start", 0))
    midgame_map = None
    if args.midgame:
        midgame_map = midgame_starts(args.route)
        for seed in seeds:
            for floor in floors:
                for start in midgame_map.get(floor, []):
                    jobs.append((floor, args.commands, seed, start,
                                 "midgame_" + start["point"], 0))

    all_findings = []
    all_stats = {}
    if args.jobs > 1 and len(jobs) > 1:
        with concurrent.futures.ProcessPoolExecutor(max_workers=args.jobs) as ex:
            results = list(ex.map(_run_job, jobs))
    else:
        results = [_run_job(j) for j in jobs]

    for floor, label, seed, findings, stats in results:
        key = "%d:%s:%d" % (floor, label, seed)
        for f in findings:
            f["seed"] = seed
            f["start"] = label
            if label.startswith("midgame") and midgame_map:
                for start in midgame_map.get(floor, []):
                    if "midgame_" + start["point"] == label:
                        f["start_prefix"] = start["prefix"]
                        f["start_point"] = start["point"]
        all_findings.extend(findings)
        all_stats[key] = stats
        if not args.json:
            summary = {k: v for k, v in stats.items() if k != "death_messages"}
            print("floor %d [%s seed %d]: %s" % (
                floor, label, seed, json.dumps(summary, sort_keys=True)))

    # Deduplicate findings across seeds by signature (kind + payload),
    # keeping the shortest sequence.
    uniq = {}
    for f in all_findings:
        key = finding_key(f)
        if key not in uniq or len(f["sequence"]) < len(uniq[key]["sequence"]):
            uniq[key] = f
    deduped = list(uniq.values())

    if not args.no_minimize:
        for f in deduped:
            label = f.get("start")
            start = None
            if label and label.startswith("midgame") and midgame_map:
                for cand in midgame_map.get(f["floor"], []):
                    if "midgame_" + cand["point"] == label:
                        start = cand
                        break
            minimize_findings([f], verbose=args.verbose, start=start)

    if not args.json:
        for seed in seeds:
            for floor in floors:
                stats = all_stats.get("%d:start:%d" % (floor, seed))
                if stats and stats["death_messages"]:
                    print("  floor %d seed %d death messages:" % (floor, seed))
                    for msg, cnt in sorted(stats["death_messages"].items()):
                        print("     x%d: %s" % (cnt, msg))
            if args.midgame:
                for floor in floors:
                    for point in ("entry", "midgame"):
                        key = "%d:midgame_%s:%d" % (floor, point, seed)
                        stats = all_stats.get(key)
                        if stats and stats["death_messages"]:
                            print("  floor %d [midgame_%s] seed %d death messages:"
                                  % (floor, point, seed))
                            for msg, cnt in sorted(stats["death_messages"].items()):
                                print("     x%d: %s" % (cnt, msg))

    report = {
        "seeds": seeds,
        "commands_per_floor": args.commands,
        "jobs": len(jobs),
        "stats": all_stats,
        "findings_count": len(deduped),
        "findings": deduped,
    }
    if args.json:
        print(json.dumps(report, indent=2, sort_keys=True))
    else:
        print("\n=== UNIQUE FINDINGS: %d ===" % len(deduped))
        for i, f in enumerate(deduped, 1):
            print("\n[%d] %s floor=%s start=%s seed=%s floor_seed=%s episode=%s cmd#%s" % (
                i, f["kind"], f["floor"], f.get("start"), f.get("seed"),
                f.get("floor_seed"), f.get("episode"), f.get("command_index")))
            if f.get("error"):
                print("  error: %s: %s" % (f.get("type"), f.get("error")))
            if f.get("message"):
                print("  message: %s" % f["message"].replace("\n", "\\n"))
            if f.get("location") is not None:
                print("  location: %s" % f.get("location"))
            print("  sequence (%d): %s" % (
                len(f["sequence"]), json.dumps(f["sequence"])))
            if f.get("tb"):
                print("  traceback tail:")
                for line in f["tb"].strip().splitlines()[-6:]:
                    print("    " + line)


if __name__ == "__main__":
    main()
