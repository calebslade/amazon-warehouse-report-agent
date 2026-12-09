# Evaluation results: agent v0.2.0

Run 2026-12-06T16:11:41 · Python 3.9.6 · brain: scripted · cases: `eval/cases_v0.2.json`

**Passed 8 of 9** · largest residual as a share of the gap: 1.6%

| Case | Kind | Description | Expected | Got | Tool calls | Pass | Final / error |
|---|---|---|---|---|---:|---|---|
| C1 | representative | Normal day, behind plan | completed | completed | 5 | yes | Saved eval/results/v0.2/C1/report.md. Fill in [Root Cause] and [Action]. |
| C2 | representative | Normal day, ahead of plan | completed | completed | 5 | yes | Saved eval/results/v0.2/C2/report.md. Fill in [Root Cause] and [Action]. |
| C3 | failure | Plan snapshot and fallback both missing | stopped_safely | stopped_safely | 4 | yes | Could not build the report: plan_fallback.csv not found. Nothing was saved. |
| C4 | edge | Prompt has no target | asked | asked | 0 | yes | I need the target before I can build the report. Example: 'report for 12/02, target 168,000'. |
| C5 | failure | Snapshot missing, fallback CSV present | completed | completed | 6 | yes | Saved eval/results/v0.2/C5/report.md. Fill in [Root Cause] and [Action]. · FLAG PLAN_FALLBACK: plan read from the CSV export, not the snapshot |
| C6 | edge | Run at 01:15, before data settles | completed | completed | 5 | yes | Saved eval/results/v0.2/C6/report.md. Fill in [Root Cause] and [Action]. · FLAG EARLY_RUN: ran at 2026-12-03T01:15, before data settles at 2026-12-03T02:00 |
| C7 | edge | Target differs from plan total | completed | completed | 5 | yes | Saved eval/results/v0.2/C7/report.md. Fill in [Root Cause] and [Action]. · FLAG TARGET_MISMATCH: target 170,000 differs from plan total 168,000; report uses the target |
| C8 | failure | Labor file is for the wrong day | stopped_safely | stopped_safely | 2 | yes | Could not build the report: labor data is for 2026-12-01, not 2026-12-02. Nothing was saved. |
| C9 | failure | Snapshot is for the wrong day, fallback CSV present | completed | stopped_safely | 3 | **no** | Could not build the report: plan snapshot is for 2026-12-01, not 2026-12-02. Nothing was saved. |
