import os
import unittest

from flagfall.game import GameResult
from flagfall.players import Player, load_players
from flagfall.standings import standings
from flagfall.timecontrol import parse
from flagfall.tournament import Round, run_tournament

DATA = os.path.join(os.path.dirname(__file__), "..", "data")
TC = parse("15+10")


def g(w, b, result, reason="mate"):
    return GameResult(w, b, result, reason, 30)


class RunTests(unittest.TestCase):
    def setUp(self):
        self.p16 = load_players(os.path.join(DATA, "players_16.csv"))
        self.p21 = load_players(os.path.join(DATA, "players_21.csv"))

    def test_deterministic(self):
        a = run_tournament(self.p16, TC, 5, seed=11)
        b = run_tournament(self.p16, TC, 5, seed=11)
        self.assertEqual(a.rounds, b.rounds)

    def test_different_seed_differs(self):
        a = run_tournament(self.p16, TC, 5, seed=11)
        b = run_tournament(self.p16, TC, 5, seed=12)
        self.assertNotEqual(a.rounds, b.rounds)

    def test_everyone_plays_every_round_no_rematches(self):
        t = run_tournament(self.p21, TC, 7, seed=3)
        met = set()
        for r in t.rounds:
            seen = [n for gm in r.games for n in (gm.white, gm.black)]
            if r.bye:
                seen.append(r.bye)
            self.assertEqual(sorted(seen), sorted(p.name for p in self.p21))
            for gm in r.games:
                pair = frozenset((gm.white, gm.black))
                self.assertNotIn(pair, met)
                met.add(pair)

    def test_one_bye_per_player_at_most(self):
        t = run_tournament(self.p21, TC, 7, seed=4)
        byes = [r.bye for r in t.rounds]
        self.assertEqual(len(byes), len(set(byes)))

    def test_no_three_same_colours_in_a_row(self):
        t = run_tournament(self.p16, TC, 7, seed=5)
        hist = {}
        for r in t.rounds:
            for gm in r.games:
                hist.setdefault(gm.white, []).append("W")
                hist.setdefault(gm.black, []).append("B")
        for name, cols in hist.items():
            s = "".join(cols)
            self.assertNotIn("WWW", s, name)
            self.assertNotIn("BBB", s, name)

    def test_too_many_rounds(self):
        with self.assertRaises(ValueError):
            run_tournament(self.p16[:4], TC, 4, seed=1)


class StandingsTests(unittest.TestCase):
    def setUp(self):
        self.players = [Player(n, 1500) for n in "ABCD"]
        self.rounds = [
            Round(1, [g("A", "C", "1-0"), g("B", "D", "1/2-1/2")]),
            Round(2, [g("A", "B", "1-0"), g("C", "D", "0-1")]),
        ]

    def test_scores_and_order(self):
        rows = standings(self.players, self.rounds)
        self.assertEqual([r.name for r in rows], ["A", "D", "B", "C"])
        self.assertEqual([r.score for r in rows], [2.0, 1.5, 0.5, 0.0])
        self.assertEqual([r.rank for r in rows], [1, 2, 3, 4])

    def test_buchholz(self):
        rows = {r.name: r for r in standings(self.players, self.rounds)}
        # A met C (0) and B (0.5)
        self.assertEqual(rows["A"].buchholz, 0.5)
        self.assertEqual(rows["A"].buchholz_cut1, 0.5)
        # D met B (0.5) and C (0)
        self.assertEqual(rows["D"].buchholz, 0.5)

    def test_sonneborn_berger(self):
        rows = {r.name: r for r in standings(self.players, self.rounds)}
        # A beat C (0) and B (0.5)
        self.assertEqual(rows["A"].sonneborn_berger, 0.5)
        # D drew B (0.5*0.5) and beat C (0)
        self.assertEqual(rows["D"].sonneborn_berger, 0.25)

    def test_progressive(self):
        rows = {r.name: r for r in standings(self.players, self.rounds)}
        self.assertEqual(rows["A"].progressive, 1 + 2)
        self.assertEqual(rows["D"].progressive, 0.5 + 1.5)

    def test_bye_is_a_point_but_not_a_win(self):
        players = [Player(n, 1500) for n in "ABC"]
        rounds = [Round(1, [g("A", "B", "1-0")], bye="C")]
        rows = {r.name: r for r in standings(players, rounds)}
        self.assertEqual(rows["C"].score, 1.0)
        self.assertEqual(rows["C"].wins, 0)
        self.assertEqual(rows["A"].wins, 1)

    def test_buchholz_uses_virtual_opponent_for_bye(self):
        players = [Player(n, 1500) for n in "ABCD"]
        # 3 rounds total; A has the bye in round 2 after drawing in round 1
        rounds = [
            Round(1, [g("A", "B", "1/2-1/2"), g("C", "D", "1-0")]),
            Round(2, [g("B", "C", "1-0")], bye="A"),
        ]
        rows = {r.name: r for r in standings(players, rounds, total_rounds=3)}
        # final scores: A 1.5, B 1.5, C 1, D 0
        # A: opp B (1.5) + virtual (0.5 + 1 + 0.5*1) = 1.5 + 2.0
        self.assertEqual(rows["A"].buchholz, 3.5)
        # without a total the virtual opponent gets no future draws
        rows = {r.name: r for r in standings(players, rounds)}
        self.assertEqual(rows["A"].buchholz, 3.0)

    def test_flag_counts(self):
        rounds = [Round(1, [g("A", "B", "0-1", "flag"), g("C", "D", "1-0")])]
        rounds[0].games[0].flagged = "A"
        rows = {r.name: r for r in standings(self.players, rounds)}
        self.assertEqual(rows["A"].lost_on_time, 1)
        self.assertEqual(rows["B"].won_on_time, 1)
        self.assertEqual(rows["C"].lost_on_time, 0)


if __name__ == "__main__":
    unittest.main()
