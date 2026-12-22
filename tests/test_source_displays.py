"""Check the room screens against the independently transcribed 1980 listing."""
import csv
import re
import subprocess
import sys
import unittest
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from kidnapped import GameRunner


def play(game, commands):
    for cmd in commands.split(","):
        verb, _, noun = cmd.partition(" ")
        result, _, _ = game.send(verb, noun)
    return result


class Screens(unittest.TestCase):
    def test_all_initial_screens(self):
        # Use the printed room routines and DATA, independent of Python ROOMS.
        source = (ROOT / "KIDNAPPED_OCR_REVIEWED.txt").read_text(encoding="utf8")
        basic = {int(n): code for n, code in re.findall(r"^(\d+) (.+)$", source, re.M)}
        objects = defaultdict(list)
        for n in range(2000, 2050, 10):
            row = next(csv.reader([basic[n][4:]]))
            for name, loc in zip(row[::2], row[1::2]):
                objects[abs(int(loc))].append(name)
        self.assertEqual(sum(map(len, objects.values())), 55)
        directions = dict(zip("WNESUD", "WEST NORTH EAST SOUTH UP DOWN".split()))
        starts = (1, 13, 18, 26, 37, 45, 52, 58, 63, 66)
        count = 0
        for floor, (start, end) in enumerate(zip(starts, starts[1:])):
            game = GameRunner(9 - floor)
            for loc in range(start, end):
                if loc == 12:  # no map entry
                    continue
                count += 1
                with self.subTest(room=loc):
                    game.state.location = loc
                    screen = game.render_display()
                    code = basic[54 if loc == 62 else loc + 10]
                    name = code.split(":")[0][5:].strip('"')
                    name = {"J$": "IN A HALLWAY.", "N$": "IN AN OFFICE."}.get(name, name)
                    self.assertEqual(screen.splitlines()[0],
                                     ("YOU'RE " + name).ljust(50) + f"FLOOR {9 - floor}")
                    exits = [word for d, word in directions.items()
                             if f":{d}=" in code and (loc, d) not in ((16, "E"), (41, "N"))]
                    if exits:
                        self.assertEqual(screen.splitlines()[1], "SOME EXITS ARE:  " + " ".join(exits))
                    else:
                        self.assertNotIn("EXITS", screen)
                    items = screen.partition("THINGS YOU SEE HERE:\n")[2].split("\n\n")[0]
                    self.assertEqual(items.splitlines(), ["  " + n for n in objects[loc]])
                    game.extras = True
                    self.assertNotIn("YOU'RE ", game.render_display().splitlines()[0])
                    game.extras = False
        self.assertEqual(count, 64)

    def test_terminal_walkthroughs(self):
        from test_full_game_escape import FRANCIS, GUNNESS
        for name, sections in (("Francis", FRANCIS), ("Gunness", GUNNESS)):
            commands = []
            for _, steps, exit_step in sections:
                for verb, noun in steps + [exit_step[:2]]:
                    commands.append(f"{verb} {noun}".strip())
            for args in ([], ["--fixed"]):
                with self.subTest(route=name, args=args):
                    out = subprocess.run(
                        [sys.executable, str(ROOT / "kidnapped.py"), *args],
                        input="\n".join(commands) + "\n", text=True,
                        capture_output=True, check=True, timeout=30,
                    ).stdout
                    self.assertIn("CONGRATULATIONS! You escaped the building!", out)
                    for floor in range(1, 10):
                        self.assertEqual(f"FLOOR {floor}\n" in out, not args)

    def test_aquarium_and_window(self):
        g = GameRunner(8)
        self.assertIn("SNARLING DOBERMAN", play(g, "S"))
        self.assertIn("FULL OF PIRANHA FISH", play(g, "GET PILL,N,W"))
        tank = play(g, "W,GET ROPE,E,DROP PILL,LOOK")
        self.assertIn("SLEEPING PIRANHA", tank)
        self.assertNotIn("FULL OF PIRANHA FISH", tank)
        self.assertNotIn("PIRANHA", play(g, "GET PIRANHA,LOOK"))
        office = play(g, "E,S,DROP PIRANHA,LOOK")
        self.assertIn("NORTH EAST", office)
        self.assertIn("GLUTTONOUS DEAD PIRANHA", office)
        self.assertIn("EATEN DOBERMAN", office)
        self.assertIn("ROPE HANGING OUT WINDOW", play(g, "E,TIE ROPE,LOOK"))
        self.assertNotIn("ROPE", g.state.inventory)
        play(g, "CLIMB ROPE")
        self.assertEqual(g.state.location, 18)

    def test_door_and_stair(self):
        g = GameRunner(7)
        play(g, "W,GET GLUE,GET STEP,E,S,E,E,GET SHEET,W,W,N,N,MAKE KEY,GET KEY,S,E")
        self.assertIn("OPEN DOOR", play(g, "OPEN DOOR,LOOK"))
        self.assertIn("ONE WOODEN STEP IS MISSING", play(g, "GO DOOR"))
        self.assertNotIn("MISSING", play(g, "GLUE STEP,LOOK"))
        self.assertTrue(g.engine.stairs_fixed)

    def test_vault_and_ledge(self):
        g = GameRunner(6)
        self.assertIn("WIDE, LONG LEDGE", play(g, "S,GET GUN,N,W,W"))
        vault = play(g, "GO LEDGE,W,GO WINDOW")
        self.assertIn("COUNTING MONEY", vault)
        self.assertNotIn("DOLLAR", vault)
        self.assertIn("KIDNAPPER IS SCARED", play(g, "GET DOLLAR,LOOK"))
        self.assertEqual(play(g, "DROP DOLLAR,LOOK").count("DOLLAR"), 1)

    def test_fire_and_pool(self):
        g = GameRunner(5)
        self.assertIn("RAGING FIRE", play(g, "E"))
        self.assertIn("WET CLOTHES", play(g, "S,PRESS BUTTON,LOOK"))
        self.assertIn("WEST NORTH SOUTH", play(g, "N"))
        g = GameRunner(4)
        self.assertIn("IT IS EMPTY", play(g, "E"))
        self.assertIn("FULL OF WATER", play(g, "W,N,PRESS BUTTON,S,E"))

    def test_laboratory(self):
        g = GameRunner(3)
        self.assertIn("SOLUTION: ANTIDOTE", play(g, "E,E,N"))
        self.assertNotIn("LABELS", play(g, "GET FLUID,DRINK FLUID,LOOK"))
        self.assertIn("LABELS", play(g, "GET SOLUTION,DRINK SOLUTION,LOOK"))

    def test_plant_and_rope(self):
        g = GameRunner(2)
        self.assertIn("DROOLING ALLIGATOR", g.render_display())
        self.assertIn("TRAP DOOR ABOVE", play(g, "GET CUP,GET WATER,W"))
        self.assertIn("HUGE PLANT", play(g, "POUR WATER,LOOK"))
        self.assertIn("COILED ROPE", play(g, "GO PLANT,E"))
        self.assertIn("END OF ROPE", play(g, "GET FLUTE,PLAY FLUTE,LOOK"))

    def test_quicksand(self):
        g = GameRunner(1)
        self.assertIn("HUGE BOG", play(g, "GET KEY,GET ROPE,E"))
        self.assertIn("TIED TO STAKE", play(g, "GET BOOK,READ BOOK,TIE ROPE,LOOK"))
        self.assertNotIn("LONG ROPE", g.state.inventory)
        self.assertIn("STRETCHED ACROSS", play(g, "THROW ROPE,GO ROPE"))
        self.assertIn("OPEN DOOR", play(g, "OPEN DOOR,LOOK"))


if __name__ == "__main__":
    unittest.main()
