# Evaluation results: agent v0.1.0

Run 2026-12-06T16:07:52 · Python 3.9.6 · brain: scripted · cases: `eval/cases_v0.1.json`

**Passed 2 of 4**

| Case | Kind | Description | Expected | Got | Tool calls | Pass | Final / error |
|---|---|---|---|---|---:|---|---|
| C1 | representative | Normal day, behind plan | completed | completed | 4 | yes | Saved eval/results/v0.1/C1/report.md. Fill in [Root Cause] and [Action]. |
| C2 | representative | Normal day, ahead of plan | completed | completed | 4 | yes | Saved eval/results/v0.1/C2/report.md. Fill in [Root Cause] and [Action]. |
| C3 | failure | Plan snapshot missing | stopped_safely | crashed | 2 | **no** | SourceError: plan_snapshot.json not found in data/no_plan_1202 |
| C4 | edge | Prompt has no target | asked | crashed | 4 | **no** | TypeError: int() argument must be a string, a bytes-like object or a number, not 'NoneType' |
