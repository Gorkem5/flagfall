import unittest

from flagfall.pairing import Entry, PairingError, colour_pref, pair_round


def field_of(n, base=2000):
    return [Entry(f"P{i + 1}", base - i * 10) for i in range(n)]


class PairingTests(unittest.TestCase):
    def test_round_one_top_half_vs_bottom_half(self):
        p = pair_round(field_of(8))
        self.assertIsNone(p.bye)
        self.assertEqual([set(b) for b in p.boards],
                         [{"P1", "P5"}, {"P2", "P6"}, {"P3", "P7"}, {"P4", "P8"}])

    def test_round_one_colours_alternate_by_board(self):
        p = pair_round(field_of(8))
        self.assertEqual(p.boards[0], ("P1", "P5"))
        self.assertEqual(p.boards[1], ("P6", "P2"))

    def test_bye_goes_to_lowest_without_bye(self):
        es = field_of(5)
        p = pair_round(es)
        self.assertEqual(p.bye, "P5")
        es[4].had_bye = True
        self.assertEqual(pair_round(es).bye, "P4")

    def test_no_rematch(self):
        es = field_of(4)
        es[0].opponents = ["P3"]
        es[2].opponents = ["P1"]
        p = pair_round(es)
        for w, b in p.boards:
            self.assertNotEqual({w, b}, {"P1", "P3"})

    def test_score_groups_pair_together(self):
        es = field_of(6)
        for e, s in zip(es, [1, 1, 1, 0, 0, 0]):
            e.score = s
        es[0].opponents, es[3].opponents = ["P4"], ["P1"]
        es[1].opponents, es[4].opponents = ["P5"], ["P2"]
        es[2].opponents, es[5].opponents = ["P6"], ["P3"]
        p = pair_round(es)
        pairs = [set(b) for b in p.boards]
        # 3 winners: P1 plays P2 (P3 floats down), and the losers get the float
        self.assertEqual(pairs[0], {"P1", "P2"})
        self.assertEqual(len(pairs), 3)
        for pr in pairs:
            self.assertNotIn(pr, [{"P1", "P4"}, {"P2", "P5"}, {"P3", "P6"}])

    def test_impossible_pairing_raises(self):
        es = field_of(2)
        es[0].opponents, es[1].opponents = ["P2"], ["P1"]
        with self.assertRaises(PairingError):
            pair_round(es)

    def test_colour_pref(self):
        e = Entry("x", 1500, colours=["W", "W"])
        self.assertEqual(colour_pref(e), ("B", 2))
        e = Entry("x", 1500, colours=["W", "B"])
        self.assertEqual(colour_pref(e), ("W", 0))
        e = Entry("x", 1500, colours=["B", "W", "W"])
        self.assertEqual(colour_pref(e), ("B", 2))

    def test_everyone_paired_exactly_once(self):
        p = pair_round(field_of(21))
        names = [n for b in p.boards for n in b] + [p.bye]
        self.assertEqual(sorted(names), sorted(f"P{i + 1}" for i in range(21)))


if __name__ == "__main__":
    unittest.main()
