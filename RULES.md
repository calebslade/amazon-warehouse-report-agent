# Site A daily operations report: business rules

These rules are fictional. They were written for this project and do not come
from any company document. Site A, its departments and all numbers are invented.

## Inputs
- **Labor data** (per department): actual hours worked and units processed.
- **Plan snapshot** (per department): planned hours and planned rate (units per hour).
- **Manager's target**: total units the site was expected to process, typed in the prompt.

## Variance rules
| Rule | Statement |
|---|---|
| R1 | Round actual hours to a whole number (half up) before any multiplication. |
| R2 | Actual rate = units ÷ rounded hours, rounded to 0.1 units per hour (half up). *Changed in v0.2; v0.1 rounded to a whole number.* |
| R3 | Hours effect = (rounded actual hours − planned hours) × planned rate. |
| R4 | Rate effect = (actual rate − planned rate) × rounded actual hours, rounded to a whole number after multiplying. |
| R5 | Residual = gap − hours effect − rate effect, where gap = actual units − planned units. Shown, never hidden. |
| R6 | Site totals are the sum of the three departments; the headline compares actual units with the manager's target. |

Half up means 622.5 → 623. Python's built-in `round()` uses banker's rounding
(622.5 → 622), so the code uses `Decimal` with `ROUND_HALF_UP`.

| R7 | If the manager's target differs from the plan total, flag `TARGET_MISMATCH` and keep the target. Never adjust either number. |

## Timing and sources (added in v0.2, extended in v1.0)
| Rule | Statement |
|---|---|
| T1 | A report for day D may run from 02:00 on D+1. Earlier runs continue but are flagged `EARLY_RUN`. A run before D has ended is refused. |
| S1 | The plan comes from the snapshot. If it is unavailable, use the CSV export and flag `PLAN_FALLBACK`. If neither is usable, stop and write nothing. |
| S2 | Any source for the wrong date, or missing a department, is rejected. (v1.0: each rejection has a category: `missing_file`, `wrong_date`, `incomplete`, `malformed`.) |
| S4 | (v1.0) Values must be numbers ≥ 0; a department with units but hours that round to 0 is malformed (v1.1: checked after rounding; v1.0 checked before); a planned rate of 0 is malformed. Fields outside the schema are dropped and flagged `IGNORED_FIELDS`. |
| S3 | An existing report is never overwritten; a second run saves `report_v2.md`. |

## Report
Markdown, one table, two placeholders the manager fills in: `[Root Cause]` and `[Action]`.
The agent never writes root causes.
