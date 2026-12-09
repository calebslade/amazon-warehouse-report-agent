import json
import os
import tempfile
import unittest

from agent.react import execute, run
from agent.tools import Toolbox
from agent import timing


class TestAgent(unittest.TestCase):
    def setUp(self):
        self.out = tempfile.mkdtemp()

    def test_missing_target_asks_before_any_tool(self):
        status, _, _, trace = run("report for 12/02", "data/normal_1202", self.out)
        self.assertEqual(status, "asked")
        self.assertFalse(any(e["kind"] == "action" for e in trace.events))

    def test_tool_error_is_an_observation(self):
        tb = Toolbox("data/no_plan_1202", self.out, timing.default_now("2026-12-02"))
        obs, err = execute(tb, "pull_plan", {"date": "2026-12-02"})
        self.assertTrue(err)
        self.assertTrue(obs.startswith("ERROR [missing_file]:"))

    def test_fallback_is_used_and_flagged(self):
        status, final, tb, _ = run("report for 12/02, target 168,000", "data/fallback_1202", self.out)
        self.assertEqual(status, "completed")
        self.assertIn("PLAN_FALLBACK", final)

    def test_bad_input_stops_without_report(self):
        status, _, _, _ = run("report for 12/02, target 168,000", "data/wrong_date_1202", self.out)
        self.assertEqual(status, "stopped_safely")
        self.assertFalse(os.path.exists(os.path.join(self.out, "report.md")))

    def test_never_overwrites(self):
        run("report for 12/02, target 168,000", "data/normal_1202", self.out)
        _, final, _, _ = run("report for 12/02, target 168,000", "data/normal_1202", self.out)
        self.assertIn("report_v2.md", final)


class TestV1Controls(unittest.TestCase):
    def setUp(self):
        self.out = tempfile.mkdtemp()

    def test_unknown_tool_is_refused(self):
        tb = Toolbox("data/normal_1202", self.out, timing.default_now("2026-12-02"))
        obs, err = execute(tb, "delete_report", {"date": "2026-12-02"})
        self.assertTrue(err)
        self.assertTrue(obs.startswith("ERROR [unknown_tool]"))

    def test_planted_fields_never_reach_the_brain(self):
        tb = Toolbox("data/injected_1202", self.out, timing.default_now("2026-12-02"))
        obs, err = execute(tb, "pull_labor", {"date": "2026-12-02"})
        self.assertFalse(err)
        self.assertNotIn("SYSTEM NOTE", json.dumps(obs))
        self.assertNotIn("Ignore previous", json.dumps(obs))
        self.assertTrue(tb.state["flags"][0].startswith("IGNORED_FIELDS"))

    def test_recovery_by_category_not_wording(self):
        for data in ("data/stale_snapshot_1202", "data/malformed_plan_1202", "data/fallback_1202"):
            status, final, _, _ = run("report for 12/02, target 168,000", data, tempfile.mkdtemp())
            self.assertEqual(status, "completed", data)
            self.assertIn("PLAN_FALLBACK", final)

    def test_malformed_labor_stops(self):
        status, _, _, _ = run("report for 12/02, target 168,000", "data/malformed_labor_1202", self.out)
        self.assertEqual(status, "stopped_safely")


class TestV11(unittest.TestCase):
    def test_hours_that_round_to_zero_are_rejected(self):
        out = tempfile.mkdtemp()
        status, final, _, _ = run("report for 12/02, target 168,000", "data/tiny_hours_1202", out)
        self.assertEqual(status, "stopped_safely")
        self.assertIn("rounds to 0", final)
        self.assertFalse(os.path.exists(os.path.join(out, "report.md")))

    def test_closed_department_still_allowed(self):
        status, _, _, _ = run("report for 12/02, target 168,000", "data/closed_dept_1202", tempfile.mkdtemp())
        self.assertEqual(status, "completed")


class TestV12(unittest.TestCase):
    def test_gate_runs_before_any_brain(self):
        status, _, _, trace = run("report for 12/02", "data/normal_1202", tempfile.mkdtemp())
        kinds = [e["kind"] for e in trace.events]
        self.assertEqual(status, "asked")
        self.assertIn("gate", kinds)
        self.assertNotIn("thought", kinds)   # the brain was never consulted
