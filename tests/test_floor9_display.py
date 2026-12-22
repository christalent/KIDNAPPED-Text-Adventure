"""Floor 9 screen checks against SoftSide pp. 52-53, lines 11-21 and 300-387."""
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from kidnapped import GameRunner


def command(game, text):
    verb, _, noun = text.partition(" ")
    return game.send(verb, noun)[0]


class Floor9Display(unittest.TestCase):
    def test_opening_in_both_terminal_modes(self):
        for args in ([], ["--fixed"]):
            out = subprocess.run(
                [sys.executable, str(ROOT / "kidnapped.py"), *args],
                input="LOOK\nQUIT\n", text=True, capture_output=True, check=True,
            ).stdout
            if args:
                self.assertEqual(out.count("A bare corridor"), 2)
                self.assertNotIn("YOU AWAKEN", out)
            else:
                self.assertEqual(out.count("YOU AWAKEN ON THE 9TH FLOOR"), 1)
                self.assertEqual(out.count("YOU'RE IN A HALLWAY."), 2)
                self.assertNotIn("A bare corridor", out)
                self.assertNotIn("You wake up", out)

    def test_room_screens_cost_no_turn(self):
        game = GameRunner()
        before = game.engine._turn
        exits = ["WEST NORTH EAST SOUTH", "NORTH SOUTH", "SOUTH",
                 "NORTH EAST SOUTH", "SOUTH", "NORTH", "NORTH",
                 "WEST NORTH SOUTH", "SOUTH", "NORTH", "DOWN"]
        for room, expected in enumerate(exits, 1):
            game.state.location = room
            screen = game.render_display()
            heading, directions = screen.splitlines()[:2]
            self.assertTrue(heading.startswith("YOU'RE "))
            self.assertEqual(heading[50:], "FLOOR 9")
            self.assertEqual(directions, "SOME EXITS ARE:  " + expected)
            self.assertEqual("THINGS YOU SEE HERE:" in screen, room not in (1, 4, 8))
            self.assertNotIn("**", screen)
        self.assertEqual(game.engine._turn, before)

    def test_window_after_retrieving_key(self):
        for fixed in (False, True):
            game = GameRunner()
            game.extras = fixed
            for step in ("N", "N", "GET BROOM", "S", "S", "S"):
                window = command(game, step)
            self.assertIn("KEY", window.upper())
            result = command(game, "GET KEY")
            if not fixed:
                self.assertEqual(result, "OK!")
            after = command(game, "LOOK").upper()
            self.assertIn("LEDGE", after)
            self.assertNotIn("KEY", after)

    def test_cabinet_and_dropped_items(self):
        game = GameRunner()
        for step in ("N", "N", "GET BROOM", "S", "S", "S", "GET KEY", "N", "E", "S"):
            locked = command(game, step)
        self.assertTrue(locked.endswith("THINGS YOU SEE HERE:\n  CABINET"))
        command(game, "OPEN CABINET")
        opened = command(game, "LOOK")
        self.assertTrue(opened.endswith("A FLASHLIGHT IS THERE\nELECTRICAL TAPE IS THERE"))
        command(game, "GET FLASHLIGHT")
        self.assertNotIn("FLASHLIGHT", command(game, "LOOK"))
        command(game, "DROP FLASHLIGHT")
        dropped = command(game, "LOOK")
        self.assertIn("  CABINET\n  FLASHLIGHT", dropped)
        self.assertEqual(dropped.count("FLASHLIGHT"), 1)
        command(game, "GET TAPE")
        self.assertNotIn("TAPE", command(game, "LOOK"))


if __name__ == "__main__":
    unittest.main()
