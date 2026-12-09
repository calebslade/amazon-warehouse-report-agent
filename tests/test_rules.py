import datetime
import unittest

from agent.numfmt import round_half_up, whole
from agent.rules import department_variance, target_flag
from agent import timing


class TestRules(unittest.TestCase):
    def test_half_up_not_bankers(self):
        self.assertEqual(whole(622.5), 623)   # round() would give 622
        self.assertEqual(whole(305.5), 306)
        self.assertEqual(str(round_half_up(0.25, 1)), "0.3")

    def test_hours_rounded_before_rate(self):
        d = department_variance(622.5, 88950, 600, 150)
        self.assertEqual((d["actual_hours"], d["actual_rate"]), (623, 142.8))

    def test_effects_and_residual_sum_to_gap(self):
        d = department_variance(380.4, 44300, 400, 120)
        self.assertEqual((d["gap"], d["hours_effect"], d["rate_effect"], d["residual"]),
                         (-3700, -2400, -1292, -8))
        self.assertEqual(d["hours_effect"] + d["rate_effect"] + d["residual"], d["gap"])

    def test_on_plan_is_zero(self):
        d = department_variance(400, 48000, 400, 120)
        self.assertEqual((d["gap"], d["hours_effect"], d["rate_effect"], d["residual"]), (0, 0, 0, 0))

    def test_target_flag(self):
        self.assertIsNone(target_flag(168000, 168000))
        self.assertTrue(target_flag(170000, 168000).startswith("TARGET_MISMATCH"))


class TestTiming(unittest.TestCase):
    def test_settled(self):
        r = timing.check("2026-12-02", datetime.datetime(2026, 12, 3, 6, 30))
        self.assertTrue(r["ok"])
        self.assertFalse(r["early"])

    def test_early(self):
        self.assertTrue(timing.check("2026-12-02", datetime.datetime(2026, 12, 3, 1, 15))["early"])

    def test_day_not_over(self):
        self.assertFalse(timing.check("2026-12-02", datetime.datetime(2026, 12, 2, 23, 0))["ok"])
