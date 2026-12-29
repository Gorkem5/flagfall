import unittest

from flagfall.clock import Clock, WHITE, BLACK
from flagfall.timecontrol import parse


class ClockTests(unittest.TestCase):
    def test_fischer_increment(self):
        c = Clock(parse("10+5"))
        self.assertTrue(c.move(WHITE, 20))
        self.assertEqual(c.left[WHITE], 600 - 20 + 5)
        self.assertEqual(c.left[BLACK], 600)

    def test_fischer_flag(self):
        c = Clock(parse("1+2"))
        self.assertFalse(c.move(BLACK, 61))
        self.assertEqual(c.flagged, BLACK)
        self.assertEqual(c.left[BLACK], 0)

    def test_exactly_zero_is_not_a_flag(self):
        c = Clock(parse("1+0"))
        self.assertTrue(c.move(WHITE, 60))
        self.assertEqual(c.left[WHITE], 0)

    def test_simple_delay_not_charged(self):
        c = Clock(parse("5d3"))
        c.move(WHITE, 2)
        self.assertEqual(c.left[WHITE], 300)
        c.move(WHITE, 10)
        self.assertEqual(c.left[WHITE], 300 - 7)

    def test_delay_flag_only_after_delay(self):
        c = Clock(parse("1d5"))
        self.assertTrue(c.move(WHITE, 64))  # 59s charged
        self.assertFalse(c.move(WHITE, 1000))

    def test_bronstein_gives_back_spent_up_to_delay(self):
        c = Clock(parse("3b2"))
        c.move(WHITE, 1)
        self.assertEqual(c.left[WHITE], 180)
        c.move(WHITE, 10)
        self.assertEqual(c.left[WHITE], 180 - 10 + 2)

    def test_time_added_at_move_40(self):
        c = Clock(parse("40/90+30,30+30"))
        for _ in range(39):
            c.move(WHITE, 100)
        before = c.left[WHITE]
        c.move(WHITE, 100)
        # 100 spent, +30 inc, +30 min added for next stage
        self.assertAlmostEqual(c.left[WHITE], before - 100 + 30 + 1800)

    def test_move_after_flag_raises(self):
        c = Clock(parse("1+0"))
        c.move(WHITE, 100)
        with self.assertRaises(RuntimeError):
            c.move(BLACK, 1)

    def test_negative_time_rejected(self):
        c = Clock(parse("1+0"))
        with self.assertRaises(ValueError):
            c.move(WHITE, -1)

    def test_black_is_independent(self):
        c = Clock(parse("40/90+30,30+30"))
        for _ in range(40):
            c.move(WHITE, 10)
        self.assertEqual(c.moves, [40, 0])
        self.assertEqual(c.left[BLACK], 5400)


if __name__ == "__main__":
    unittest.main()
