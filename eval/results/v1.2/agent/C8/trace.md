**Prompt 0:** report for 12/02, target 168,000

**Thought 1:** Report for 2026-12-02, target 168,000. First, check that the day's data has had time to settle.

**Action 1:** {"tool": "check_timing", "args": {"date": "2026-12-02"}}

**Observation 1:** {"ok": true, "early": false, "now": "2026-12-03T06:30", "settles_at": "2026-12-03T02:00"}

**Thought 2:** It is 2026-12-03T06:30, after the data settled at 2026-12-03T02:00. Next: labor hours and units.

**Action 2:** {"tool": "pull_labor", "args": {"date": "2026-12-02"}}

**Observation 2 (error):** ERROR [wrong_date]: labor data is for 2026-12-01, not 2026-12-02

**Thought 3:** pull_labor failed (wrong_date) and no rule lets me recover: labor data is for 2026-12-01, not 2026-12-02. I'll stop without writing a report, so no number is guessed.

**Final 3:** Could not build the report: labor data is for 2026-12-01, not 2026-12-02. Nothing was saved.

