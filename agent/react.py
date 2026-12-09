"""ReAct loop: Thought -> Action -> Observation, repeated until a final answer.

v1.0: errors carry a category, and recovery is decided by category.

v0.2 changes from v0.1:
- Required inputs are checked before any tool call; if one is missing the
  agent asks the manager instead of starting.
- Tool errors become observations ("ERROR: ...") instead of ending the run.
  The policy then recovers (fallback, missing prerequisite) or stops safely.
- A run ends in one of four ways: completed, asked, stopped_safely, step_limit.
"""
import datetime
import json
import os
import re

from . import timing
from .numfmt import fmt_signed
from .sources import SourceError
from .tools import TOOL_NAMES, Toolbox, ToolError

MAX_STEPS = 12


class Trace:
    def __init__(self):
        self.events, self.step = [], 0

    def add(self, kind, content, is_error=False):
        if kind == "thought":
            self.step += 1
        e = {"step": self.step, "kind": kind, "content": content}
        if is_error:
            e["is_error"] = True
        self.events.append(e)

    def save(self, out_dir):
        with open(os.path.join(out_dir, "trace.jsonl"), "w", encoding="utf-8") as f:
            for e in self.events:
                f.write(json.dumps(e) + "\n")
        with open(os.path.join(out_dir, "trace.md"), "w", encoding="utf-8") as f:
            for e in self.events:
                c = e["content"] if isinstance(e["content"], str) else json.dumps(e["content"])
                f.write("**{} {}{}:** {}\n\n".format(e["kind"].title(), e["step"],
                                                     " (error)" if e.get("is_error") else "", c))


def parse_prompt(prompt):
    """'report for 12/02, target 168,000' -> {'date': '2026-12-02', 'target': 168000}"""
    m = re.search(r"(\d{1,2})/(\d{1,2})", prompt)
    t = re.search(r"target\s+([\d,]+)", prompt, re.I)
    return {"date": "2026-{:02d}-{:02d}".format(int(m.group(1)), int(m.group(2))) if m else None,
            "target": int(t.group(1).replace(",", "")) if t else None}


def execute(tb, action, args):
    """Run one tool. Errors come back as observations, never as exceptions.
    Only the six named tools can run, whatever the brain asks for."""
    if action not in TOOL_NAMES:
        return "ERROR [unknown_tool]: there is no tool named {!r}".format(action), True
    try:
        return getattr(tb, action)(**args), False
    except (ToolError, SourceError) as ex:
        return "ERROR [{}]: {}".format(ex.category, ex), True


def error_category(obs):
    m = re.match(r"ERROR \[(\w+)\]", obs)
    return m.group(1) if m else "unknown"


def scripted_policy(history, mem):
    """Return (thought, action, args) or (thought, None, (status, final_text))."""
    if not history:
        return ("Report for {}, target {:,}. First, check that the day's data has had time to settle."
                .format(mem["date"], mem["target"]), "check_timing", {"date": mem["date"]})

    action, obs, err = history[-1]
    d = {"date": mem["date"]}
    if err:
        cat = error_category(obs)
        if action == "pull_plan" and cat in ("missing_file", "wrong_date", "incomplete", "malformed"):
            return ("The plan snapshot can't be used ({}). The fallback CSV is the next source; I'll "
                    "flag that the plan came from it.".format(cat), "pull_plan_fallback", d)
        prereq = {"labor": "pull_labor", "plan": "pull_plan", "variance": "compute_variance"}
        if cat == "prerequisite":
            need = obs.split("missing:")[-1].strip().split(",")[0].strip()
            if need in prereq and not mem.setdefault("retried", set()) & {need}:
                mem["retried"].add(need)
                return ("{} failed because {} hasn't been pulled. I'll run {} first."
                        .format(action, need, prereq[need]), prereq[need], d)
        msg = obs.split("]: ", 1)[-1]
        return ("{} failed ({}) and no rule lets me recover: {}. I'll stop without writing a report, "
                "so no number is guessed.".format(action, cat, msg), None,
                ("stopped_safely", "Could not build the report: {}. Nothing was saved.".format(msg)))

    if action == "check_timing":
        lead = ("It is {}, before the data settles at {}: I'll continue but flag EARLY_RUN."
                .format(obs["now"], obs["settles_at"]) if obs["early"] else
                "It is {}, after the data settled at {}.".format(obs["now"], obs["settles_at"]))
        return (lead + " Next: labor hours and units.", "pull_labor", d)
    if action == "pull_labor":
        hrs = sum(x["hours"] for x in obs["departments"].values())
        return ("Labor has 3 departments and {:.1f} hours. Next, the plan snapshot.".format(hrs),
                "pull_plan", d)
    if action in ("pull_plan", "pull_plan_fallback"):
        src = "snapshot taken at " + obs["taken_at"] if obs["source"] == "snapshot" else "fallback CSV"
        return ("Plan from the {}. Both inputs are in; compute the variance.".format(src),
                "compute_variance", d)
    if action == "compute_variance":
        return ("Site gap {}: hours effect {}, rate effect {}, residual {}. Build the report."
                .format(fmt_signed(obs["gap"]), fmt_signed(obs["hours_effect"]),
                        fmt_signed(obs["rate_effect"]), fmt_signed(obs["residual"])),
                "build_report", dict(d, target=mem["target"]))
    if action == "build_report":
        flags = "".join("\nFLAG " + f for f in obs["flags"])
        return ("Saved with {} flag(s). The manager fills in the root cause and action."
                .format(len(obs["flags"])), None,
                ("completed", "Saved {}. Fill in [Root Cause] and [Action].{}".format(obs["saved"], flags)))
    return ("No rule for this state.", None, ("stopped_safely", "Stopped: unexpected state."))


def missing_inputs(mem):
    return [k for k in ("date", "target") if not mem.get(k)]


def run(prompt, data_dir, out_dir, now=None):
    """Returns (status, final_text, toolbox, trace)."""
    mem = parse_prompt(prompt)
    if now is None and mem["date"]:
        now = timing.default_now(mem["date"])
    tb, trace, history = Toolbox(data_dir, out_dir, now), Trace(), []
    trace.add("prompt", prompt)
    try:
        # v1.2: the input gate runs here, before any brain is consulted, so it
        # applies to every brain (it used to sit inside scripted_policy).
        missing = missing_inputs(mem)
        if missing:
            final = ("I need the {} before I can build the report. Example: "
                     "'report for 12/02, target 168,000'.".format(" and ".join(missing)))
            trace.add("gate", "Input gate: the prompt has no {}; asking instead of guessing. "
                              "No tool is called.".format(" or ".join(missing)))
            trace.add("final", final)
            return "asked", final, tb, trace
        for _ in range(MAX_STEPS):
            thought, action, payload = scripted_policy(history, mem)
            trace.add("thought", thought)
            if action is None:
                status, final = payload
                trace.add("final", final)
                return status, final, tb, trace
            trace.add("action", {"tool": action, "args": payload})
            obs, err = execute(tb, action, payload)
            trace.add("observation", obs, err)
            history.append((action, obs, err))
        trace.add("final", "Stopped after {} steps.".format(MAX_STEPS))
        return "step_limit", "Stopped after {} steps.".format(MAX_STEPS), tb, trace
    finally:
        trace.save(out_dir)
