"""Baseline: the by-hand checklist, run as a fixed script.

It follows the same steps a person follows when building the report without
the agent: open the labor file, open the plan snapshot, run the same rules,
write the report. It uses the same arithmetic (agent/rules.py), so any
difference from the agent comes from control, not math:
no timing check, no input check, no source validation, no fallback, no flags,
and it overwrites an existing report. Errors are not caught.

It does not model a person's judgment (a careful person might notice a wrong
date); it models the checklist itself.
"""
import json
import os

from . import report, rules
from .react import parse_prompt


def run(prompt, data_dir, out_dir, now=None):
    os.makedirs(out_dir, exist_ok=True)
    p = parse_prompt(prompt)
    labor = json.load(open(os.path.join(data_dir, "labor.json"), encoding="utf-8"))
    plan = json.load(open(os.path.join(data_dir, "plan_snapshot.json"), encoding="utf-8"))
    var = rules.site_variance(labor, plan)
    with open(os.path.join(out_dir, "variance.json"), "w") as f:
        json.dump(var, f, indent=2)
    text = report.render(p["date"], p["target"], var, "snapshot", [])
    with open(os.path.join(out_dir, "report.md"), "w", encoding="utf-8") as f:
        f.write(text)
    with open(os.path.join(out_dir, "flags.json"), "w") as f:
        json.dump([], f)
    return "completed", "Saved {}".format(os.path.join(out_dir, "report.md")), None, None
