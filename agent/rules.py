"""Business rules for the Site A daily operations report.

These rules are fictional and were written for this project (see RULES.md).
Every rule is a plain function so it can be unit-tested; the agent never does
arithmetic itself.
"""
from .numfmt import D, round_half_up, whole
from .sources import DEPARTMENTS


def department_variance(actual_hours, actual_units, plan_hours, plan_rate):
    """R1-R5 for one department."""
    hrs = whole(actual_hours)                                        # R1: round hours first
    rate = round_half_up(D(actual_units) / D(hrs), 1) if hrs else D(0)  # R2 (v0.2): 0.1 units/hour
    plan_units = plan_hours * plan_rate
    gap = actual_units - plan_units
    hours_effect = (hrs - plan_hours) * plan_rate                    # R3
    rate_effect = whole((rate - D(plan_rate)) * hrs)                 # R4: rounded after multiplying
    residual = gap - hours_effect - rate_effect                      # R5
    return {"actual_hours": hrs, "actual_rate": float(rate), "actual_units": actual_units,
            "plan_hours": plan_hours, "plan_rate": plan_rate, "plan_units": plan_units,
            "gap": gap, "hours_effect": hours_effect, "rate_effect": rate_effect,
            "residual": residual}


def site_variance(labor, plan):
    """R6: run every department and sum the site totals."""
    depts = {}
    for name in DEPARTMENTS:
        a, p = labor["departments"][name], plan["departments"][name]
        depts[name] = department_variance(a["hours"], a["units"], p["hours"], p["rate"])
    keys = ("actual_units", "plan_units", "gap", "hours_effect", "rate_effect", "residual")
    total = {k: sum(d[k] for d in depts.values()) for k in keys}
    return {"departments": depts, "total": total}


def target_flag(target, plan_units):
    """R7: the manager's target is the headline; a mismatch with the plan is flagged, not fixed."""
    if target != plan_units:
        return "TARGET_MISMATCH: target {:,} differs from plan total {:,}; report uses the target".format(
            target, plan_units)
    return None
