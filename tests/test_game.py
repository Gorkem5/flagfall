import unittest
from collections import Counter

from flagfall.game import simulate_game, game_rng, natural_result
from flagfall.players import Player
from flagfall.timecontrol import parse

A = Player("Aino", 2000, 1.0)
B = Player("Bruno", 1900, 1.0)


class GameTests(unittest.TestCase):
    def test_same_rng_same_game(self):
        tc = parse("10+5")
        g1 = simulate_game(A, B, tc, game_rng(7, 1, "Aino", "Bruno"), trace=True)
        g2 = simulate_game(A, B, tc, game_rng(7, 1, "Aino", "Bruno"), trace=True)
        self.assertEqual(g1, g2)

    def test_game_independent_of_other_games(self):
        tc = parse("10+5")
        first = simulate_game(A, B, tc, game_rng(7, 1, "Aino", "Bruno"))
        for i in range(5):  # play some unrelated games in between
            simulate_game(B, A, tc, game_rng(7, 2 + i, "Bruno", "Aino"))
        again = simulate_game(A, B, tc, game_rng(7, 1, "Aino", "Bruno"))
        self.assertEqual(first, again)

    def test_pipe_in_name_does_not_collide(self):
        self.assertNotEqual(game_rng(1, 1, "a|b", "c").random(), game_rng(1, 1, "a", "b|c").random())

    def test_rng_depends_on_inputs(self):
        a = game_rng(1, 1, "x", "y").random()
        self.assertNotEqual(a, game_rng(2, 1, "x", "y").random())
        self.assertNotEqual(a, game_rng(1, 2, "x", "y").random())
        self.assertNotEqual(a, game_rng(1, 1, "y", "x").random())

    def test_results_are_valid(self):
        tc = parse("5+0")
        for i in range(200):
            g = simulate_game(A, B, tc, game_rng(3, i, "Aino", "Bruno"))
            self.assertIn(g.result, ("1-0", "0-1", "1/2-1/2"))
            self.assertAlmostEqual(sum(g.points), 1.0)
            if g.reason == "flag":
                self.assertIn(g.flagged, ("Aino", "Bruno"))
                loser_points = g.points[0] if g.flagged == "Aino" else g.points[1]
                self.assertEqual(loser_points, 0.0)

    def test_bullet_produces_flags_and_classical_hardly_any(self):
        def flags(spec):
            tc = parse(spec)
            n = 0
            for i in range(300):
                g = simulate_game(A, B, tc, game_rng(5, i, "Aino", "Bruno"))
                n += g.flagged is not None
            return n

        self.assertGreater(flags("1+0"), 60)
        self.assertLess(flags("40/90+30,30+30"), 10)

    def test_stronger_player_scores_more(self):
        tc = parse("15+10")
        pts = 0.0
        for i in range(400):
            g = simulate_game(A, B, tc, game_rng(9, i, "Aino", "Bruno"))
            pts += g.points[0]
        self.assertGreater(pts, 200)

    def test_natural_result_extremes(self):
        strong = Player("S", 2800)
        weak = Player("W", 1000)
        c = Counter(natural_result(strong, weak, game_rng(1, i, "S", "W")) for i in range(200))
        self.assertGreater(c["1-0"], 170)
        self.assertEqual(c["0-1"], 0)

    def test_trace_has_every_ply(self):
        g = simulate_game(A, B, parse("10+5"), game_rng(1, 1, "Aino", "Bruno"), trace=True)
        self.assertEqual(len(g.trace), g.moves * 2)


if __name__ == "__main__":
    unittest.main()
