import contextlib
import io
import os
import unittest

from flagfall.cli import main

DATA = os.path.join(os.path.dirname(__file__), "..", "data")
P16 = os.path.join(DATA, "players_16.csv")
P21 = os.path.join(DATA, "players_21.csv")


def run(*argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = main(list(argv))
    return code, out.getvalue(), err.getvalue()


class CliTests(unittest.TestCase):
    def test_tc(self):
        code, out, _ = run("tc", "40/90+30,30+30")
        self.assertEqual(code, 0)
        self.assertIn("stage 2", out)

    def test_run_same_seed_same_output(self):
        a = run("run", P16, "--tc", "10+5", "--rounds", "4", "--seed", "9")
        b = run("run", P16, "--tc", "10+5", "--rounds", "4", "--seed", "9")
        self.assertEqual(a, b)
        self.assertEqual(a[0], 0)
        self.assertIn("Round 4", a[1])

    def test_run_quiet_skips_rounds(self):
        _, out, _ = run("run", P21, "--rounds", "3", "--quiet")
        self.assertNotIn("Round 1", out)
        self.assertIn("Sonneborn", out)

    def test_bad_tc_is_an_error_not_a_traceback(self):
        code, _, err = run("run", P16, "--tc", "oops")
        self.assertEqual(code, 2)
        self.assertIn("error", err)

    def test_missing_file(self):
        code, _, err = run("run", "nope.csv")
        self.assertEqual(code, 2)
        self.assertIn("error", err)

    def test_game_trace(self):
        code, out, _ = run("game", P16, "Gus Tillerman", "Ilse Vandermeer", "--tc", "3+0", "--seed", "5")
        self.assertEqual(code, 0)
        self.assertIn("W left", out)

    def test_every_zero_rejected(self):
        with self.assertRaises(SystemExit) as cm:
            run("game", P16, "Gus Tillerman", "Ilse Vandermeer", "--every", "0")
        self.assertEqual(cm.exception.code, 2)

    def test_game_unknown_player(self):
        code, _, err = run("game", P16, "Nobody", "Ilse Vandermeer")
        self.assertEqual(code, 2)
        self.assertIn("no such player", err)


if __name__ == "__main__":
    unittest.main()
