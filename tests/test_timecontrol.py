import unittest

from flagfall import timecontrol as tcm
from flagfall.timecontrol import TimeControlError, parse


class TimeControlTests(unittest.TestCase):
    def test_simple_increment(self):
        tc = parse("15+10")
        self.assertEqual(len(tc.stages), 1)
        st = tc.stages[0]
        self.assertEqual(st.base, 900)
        self.assertEqual(st.mode, tcm.FISCHER)
        self.assertEqual(st.amount, 10)

    def test_delay_and_bronstein(self):
        self.assertEqual(parse("5d3").stages[0].mode, tcm.DELAY)
        self.assertEqual(parse("3b2").stages[0].mode, tcm.BRONSTEIN)

    def test_classical_two_stages(self):
        tc = parse("40/90+30,30+30")
        self.assertEqual([s.moves for s in tc.stages], [40, None])
        self.assertEqual(tc.stage_index(0), 0)
        self.assertEqual(tc.stage_index(39), 0)
        self.assertEqual(tc.stage_index(40), 1)
        self.assertEqual(tc.stage_index(100), 1)

    def test_three_stages(self):
        tc = parse("20/60+30,20/30+30,15+30")
        self.assertEqual(tc.stage_index(19), 0)
        self.assertEqual(tc.stage_index(20), 1)
        self.assertEqual(tc.stage_index(39), 1)
        self.assertEqual(tc.stage_index(40), 2)

    def test_no_increment(self):
        st = parse("10").stages[0]
        self.assertEqual(st.mode, tcm.NONE)
        self.assertEqual(st.base, 600)

    def test_spaces_are_ignored(self):
        self.assertEqual(parse("40/90 + 30, 30+30"), parse("40/90+30,30+30"))

    def test_bad_specs(self):
        for bad in ["", "abc", "40/90+30", "90+30,30+30", "0+5", "40/90,0/30"]:
            with self.subTest(bad=bad):
                with self.assertRaises(TimeControlError):
                    parse(bad)

    def test_describe_mentions_stages(self):
        text = parse("40/90+30,30+30").describe()
        self.assertIn("stage 1", text)
        self.assertIn("stage 2", text)
        self.assertIn("1:30:00", text)


if __name__ == "__main__":
    unittest.main()
