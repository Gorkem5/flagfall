import json
import os
import tempfile
import unittest

from flagfall import export
from flagfall.cli import main
from flagfall.players import load_players
from flagfall.timecontrol import parse
from flagfall.tournament import run_tournament

DATA = os.path.join(os.path.dirname(__file__), "..", "data")
P21 = os.path.join(DATA, "players_21.csv")


class ExportTests(unittest.TestCase):
    def setUp(self):
        self.players = load_players(P21)

    def test_same_seed_same_bytes(self):
        a = export.dumps(run_tournament(self.players, parse("10+5"), 5, 8))
        b = export.dumps(run_tournament(self.players, parse("10+5"), 5, 8))
        self.assertEqual(a, b)

    def test_shape(self):
        d = json.loads(export.dumps(run_tournament(self.players, parse("10+5"), 4, 2)))
        self.assertEqual(d["seed"], 2)
        self.assertEqual(d["time_control"], "10+5")
        self.assertEqual(len(d["players"]), 21)
        self.assertEqual(len(d["games"]), 4 * 10)
        self.assertEqual(len(d["byes"]), 4)
        self.assertEqual(d["standings"][0]["rank"], 1)

    def test_cli_writes_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = os.path.join(tmp, "run.json")
            import contextlib
            import io
            with contextlib.redirect_stdout(io.StringIO()):
                code = main(["run", P21, "--rounds", "3", "--seed", "4", "--json", out])
            self.assertEqual(code, 0)
            with open(out, encoding="utf-8") as f:
                self.assertEqual(json.load(f)["rounds"], 3)


if __name__ == "__main__":
    unittest.main()
