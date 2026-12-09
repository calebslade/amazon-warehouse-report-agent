"""The actions the ReAct agent may take (six tools).

Tools raise ToolError or SourceError, each with a category; the loop turns that
into an observation "ERROR [category]: ...", so the brain decides by category,
not by the wording of the message (v1.0).
"""
import json
import os

from . import report, rules, sources, timing


class ToolError(Exception):
    def __init__(self, category, message):
        super().__init__(message)
        self.category = category


class Toolbox:
    def __init__(self, data_dir, out_dir, now):
        self.data_dir, self.out_dir, self.now = data_dir, out_dir, now
        self.state = {"flags": []}
        os.makedirs(out_dir, exist_ok=True)

    def _save(self, name, obj):
        with open(os.path.join(self.out_dir, name), "w", encoding="utf-8") as f:
            json.dump(obj, f, indent=2)

    def _need(self, *keys):
        missing = [k for k in keys if k not in self.state]
        if missing:
            raise ToolError("prerequisite", "cannot run yet; missing: {}".format(", ".join(missing)))

    def check_timing(self, date):
        r = timing.check(date, self.now)
        if not r["ok"]:
            raise ToolError("timing", r["reason"])
        if r["early"]:
            self.state["flags"].append("EARLY_RUN: ran at {}, before data settles at {}".format(
                r["now"], r["settles_at"]))
        self.state["timing"] = r
        return r

    def _ignored(self, what, ignored):
        if ignored:
            self.state["flags"].append("IGNORED_FIELDS: {} had unexpected fields ({}); they were not read"
                                       .format(what, ", ".join(ignored)))

    def pull_labor(self, date):
        rec, ignored = sources.labor(self.data_dir, date)
        self._ignored("labor data", ignored)
        self.state["labor"] = rec
        self._save("labor_pulled.json", rec)
        return {"departments": rec["departments"]}

    def pull_plan(self, date):
        rec, ignored = sources.plan_snapshot(self.data_dir, date)
        self._ignored("plan snapshot", ignored)
        self.state["plan"] = rec
        self._save("plan_pulled.json", rec)
        return {"source": "snapshot", "taken_at": rec["taken_at"], "departments": rec["departments"]}

    def pull_plan_fallback(self, date):
        rec, ignored = sources.plan_fallback(self.data_dir, date)
        self.state["plan"] = rec
        self.state["flags"].append("PLAN_FALLBACK: plan read from the CSV export, not the snapshot")
        self._save("plan_pulled.json", rec)
        return {"source": "fallback_csv", "departments": rec["departments"]}

    def compute_variance(self, date):
        self._need("labor", "plan")
        res = rules.site_variance(self.state["labor"], self.state["plan"])
        self.state["variance"] = res
        self._save("variance.json", res)
        return res["total"]

    def build_report(self, date, target):
        self._need("variance")
        f = rules.target_flag(target, self.state["variance"]["total"]["plan_units"])
        if f:
            self.state["flags"].append(f)
        text = report.render(date, target, self.state["variance"], self.state["plan"]["source"],
                             self.state["flags"])
        path = os.path.join(self.out_dir, "report.md")
        if os.path.exists(path):  # never overwrite an earlier report
            path = os.path.join(self.out_dir, "report_v2.md")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
        self._save("flags.json", self.state["flags"])
        return {"saved": path, "flags": self.state["flags"], "placeholders_for_manager": 2}


TOOL_NAMES = ("check_timing", "pull_labor", "pull_plan", "pull_plan_fallback",
              "compute_variance", "build_report")
