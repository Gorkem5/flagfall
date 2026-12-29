import os
import tempfile
import unittest

from flagfall.players import load_players, PlayerFileError

DATA = os.path.join(os.path.dirname(__file__), "..", "data")


def write_tmp(text):
    f = tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, encoding="utf-8")
    f.write(text)
    f.close()
    return f.name


class PlayerTests(unittest.TestCase):
    def test_sample_files_load(self):
        self.assertEqual(len(load_players(os.path.join(DATA, "players_16.csv"))), 16)
        self.assertEqual(len(load_players(os.path.join(DATA, "players_21.csv"))), 21)

    def test_pace_defaults_to_one(self):
        path = write_tmp("name,rating\nA,1500\nB,1600\n")
        self.addCleanup(os.remove, path)
        self.assertEqual(load_players(path)[0].pace, 1.0)

    def test_bom_is_ok(self):
        path = write_tmp("\ufeffname,rating\nA,1500\nB,1600\n")
        self.addCleanup(os.remove, path)
        self.assertEqual(load_players(path)[0].name, "A")

    def test_duplicate_name(self):
        path = write_tmp("name,rating\nA,1500\nA,1600\n")
        self.addCleanup(os.remove, path)
        with self.assertRaises(PlayerFileError):
            load_players(path)

    def test_bad_rating(self):
        path = write_tmp("name,rating\nA,abc\nB,1600\n")
        self.addCleanup(os.remove, path)
        with self.assertRaises(PlayerFileError):
            load_players(path)

    def test_missing_column(self):
        path = write_tmp("name,elo\nA,1500\nB,1600\n")
        self.addCleanup(os.remove, path)
        with self.assertRaises(PlayerFileError):
            load_players(path)


if __name__ == "__main__":
    unittest.main()
