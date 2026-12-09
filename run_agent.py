"""Command line:
    python3 run_agent.py "report for 12/02, target 168,000" [--data DIR] [--out DIR] [--now 2026-12-03T01:15]
"""
import argparse
import datetime

from agent import baseline, react

ap = argparse.ArgumentParser(description="Site A daily operations report agent")
ap.add_argument("prompt")
ap.add_argument("--data", default="data/normal_1202")
ap.add_argument("--out", default="out/manual_run")
ap.add_argument("--brain", choices=["scripted", "claude", "baseline"], default="scripted",
                help="claude is implemented but untested; baseline is the by-hand checklist")
ap.add_argument("--now", help="pretend clock, site local time (default: 06:30 the next day)")
a = ap.parse_args()
now = datetime.datetime.fromisoformat(a.now) if a.now else None
if a.brain == "claude":
    from agent import claude_brain as mod
else:
    mod = baseline if a.brain == "baseline" else react
status, final, _, _ = mod.run(a.prompt, a.data, a.out, now)
print(status.upper() + ": " + final)
print("Trace: {}/trace.md".format(a.out))
