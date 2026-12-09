"""Render the report as Markdown. The manager's placeholders stay bracketed."""
from .numfmt import fmt_int, fmt_signed


def render(date, target, result, plan_source, flags):
    t = result["total"]
    lines = ["# Daily Operations Report | Site A | {}".format(date), "",
             "**Total units:** {} vs target {} ({})".format(
                 fmt_int(t["actual_units"]), fmt_int(target), fmt_signed(t["actual_units"] - target)),
             "", "Plan source: {}".format(plan_source), "",
             "| Department | Units | Plan | Gap | Hours effect | Rate effect | Residual |",
             "|---|---:|---:|---:|---:|---:|---:|"]
    for name, d in result["departments"].items():
        lines.append("| {} | {} | {} | {} | {} | {} | {} |".format(
            name, fmt_int(d["actual_units"]), fmt_int(d["plan_units"]), fmt_signed(d["gap"]),
            fmt_signed(d["hours_effect"]), fmt_signed(d["rate_effect"]), fmt_signed(d["residual"])))
    lines += ["| **Site** | {} | {} | {} | {} | {} | {} |".format(
        fmt_int(t["actual_units"]), fmt_int(t["plan_units"]), fmt_signed(t["gap"]),
        fmt_signed(t["hours_effect"]), fmt_signed(t["rate_effect"]), fmt_signed(t["residual"])), ""]
    if flags:
        lines += ["**Flags**", ""] + ["- " + f for f in flags] + [""]
    lines += ["**Root cause:** [Root Cause]", "", "**Action:** [Action]", ""]
    return "\n".join(lines)
