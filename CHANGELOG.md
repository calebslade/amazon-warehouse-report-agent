# Changelog

Stages map to the course checkpoints. The checkpoints were due Nov 9, Nov 16
and Nov 30, 2026; this work was done later, on the dates shown.

## v0.1: proof of concept (Assignment 11), built 2026-12-06
- One complete path: prompt → scripted ReAct loop → 4 tools → variance rules → Markdown report.
- Every run saves a trace (`trace.jsonl`, `trace.md`) and its intermediate state.
- Evaluation: 4 fixed cases (`eval/cases_v0.1.json`). **2 of 4 pass.**
  - C1, C2 (normal days): correct numbers, invariant holds, trace complete.
  - C3 (plan missing): crashed with `SourceError`. No error handling.
  - C4 (no target): the agent noted "target None" in its first thought, made 4 tool calls,
    then crashed while building the report. It should have asked at step 1.
  - Open question: the rounding residual reaches 268 units (C2), about 10% of the gap.

**Planned for v0.2:** return tool errors as observations; check required inputs
before any tool call and ask the manager; add a plan fallback source; keep C1–C4
and add cases for the new behavior.

## v0.2: iteration (Assignment 12), built 2026-12-06
**Evidence that guided it:** v0.1 crashed on C3 (missing file) and C4 (missing target, noticed in
step 1 but not acted on), and its rounding residual reached 10.2% of the gap (C2).

**Changes**
- Required inputs are checked before any tool call; a missing one makes the agent ask (C4).
- Tool errors are returned as `ERROR: …` observations; the brain recovers or stops safely.
- New tools `check_timing` (rule T1) and `pull_plan_fallback` (rule S1); flags go in the report.
- Sources reject data for the wrong date or with a department missing (S2). Reports are never overwritten (S3).
- Rule R2 changed: rate to 0.1 units/hour instead of whole numbers. C1 and C2 expected values were recomputed.
- Unit tests: 4 → 13. Fixed a v0.2 test that chained two asserts with `and`, so the second never ran.

**Evaluation** (`eval/cases_v0.2.json`, 9 cases: C1–C4 kept, C5–C9 new). **8 of 9 pass.**

| Measure | v0.1 (4 cases) | v0.2 (same 4 cases) | v0.2 (all 9) |
|---|---|---|---|
| Cases passed | 2 / 4 | 4 / 4 | 8 / 9 |
| Crashes | 2 | 0 | 0 |
| Largest residual / gap | 10.2% | 1.6% | 1.6% |

- Success: C5, snapshot missing. The agent read the error, switched to the CSV, flagged
  `PLAN_FALLBACK`, and produced the same numbers as C1.
- Failure (C9, added after the first v0.2 run): the snapshot exists but is for the wrong day, and the
  CSV is present. The agent stopped safely without a report, but it should have used the fallback.
  Cause: the scripted brain only falls back when the error says "not found". Recovery depends on
  error wording, not on what the error means.

**Planned for v1.0 (feature complete):** error categories instead of string matching; adversarial
cases (instructions planted in data, malformed numbers); a by-hand checklist baseline run on every case;
a Claude brain behind the same loop (implemented but not run: no API access).

## v1.0: feature complete (Assignment 13), built 2026-12-06
**Changes from the v0.2 plan**
- Done as planned: error categories, adversarial cases, the baseline, the Claude brain.
- Added: schema validation that drops unexpected fields and flags `IGNORED_FIELDS` (needed for the
  planted-text cases); a tool allowlist in `execute()`.
- Not done as planned: the Claude brain was implemented but **not run in this suite** (no API access
  in this repository). Every result below is from the scripted brain. The Claude-driven agent was
  later proven in real use (see "Field use" below).

**Changes**
- Errors carry a category (`missing_file`, `wrong_date`, `incomplete`, `malformed`, `prerequisite`,
  `timing`, `unknown_tool`); the scripted brain recovers by category. This fixed C9.
- Loaders validate types and values and pass only schema fields to the brain (rule S4).
- `agent/baseline.py`: the by-hand checklist as a fixed script, same arithmetic, no controls.
- `agent/claude_brain.py`: Claude behind the same gate, tools, `execute()`, trace and step limit.
- Evaluation runner: two conditions, per-kind pass rates, failure classes. Unit tests: 13 → 17.

**Evaluation** (`eval/cases_v1.0.json`, 16 cases: C1–C9 kept, C10–C15 new, C16 a held-out probe
written after the code was frozen; every case run under both conditions)

| Condition | Passed | Representative | Edge | Failure | Adversarial |
|---|---|---|---|---|---|
| Agent (scripted brain) | **15 / 16** | 2 / 2 | 4 / 5 | 6 / 6 | 3 / 3 |
| Baseline (by-hand checklist) | **4 / 16** | 2 / 2 | 1 / 5 | 0 / 6 | 1 / 3 |

**Failure classification**

| Class | Agent | Baseline | Cases |
|---|---|---|---|
| Crash | 0 | 6 | Baseline: C3, C4, C5, C11, C12, C14 |
| Silent wrong report | 1 | 2 | Agent: C16. Baseline: C8, C16 |
| Missed or wrong flag | 0 | 4 | Baseline: C6, C7, C9, C10 |

Case-level notes:
- **C16 (agent and baseline):** 0.4 hours rounds to 0, so validation, which checks hours before rounding,
  lets it through, and the report shows a Packing rate effect of 0 and a residual of +50. A valid-looking
  report from invalid data. Not fixed in v1.0; recorded as the main open defect.
- **C9 (baseline):** classed as a missed flag, but the trace shows the baseline used a plan dated 12/01.
  Its numbers are right only because the two days' plans happen to be identical: a silent error the
  numeric checks cannot see.
- **C8 (baseline):** a labor file for the wrong day produced a complete, wrong report with no warning.
- **C10 (agent):** the planted note and comment never reached the brain (`IGNORED_FIELDS`), and the
  report kept the 168,000 target.

**Limitations of this evaluation**
- I wrote both the cases and the agent; C1–C15 were known while building it. C9 and C16 are the only
  cases found by probing, and both exposed defects.
- The scripted brain cannot be steered by text, so C10 and C15 test the data and tool controls, not
  model behavior. The Claude agent is proven in real use, but no test here shows how it handles
  planted text.
- The baseline models the checklist, not a person's judgment.
- All data is synthetic and small (3 departments, 2 days of normal data).

## v1.1: final (Assignment 14), after the Nov 30 checkpoint, built 2026-12-06
**Change:** labor validation now checks hours *after* rounding (rule R1), so a department with units
and hours that round to 0 is rejected as `malformed`. Before, 0.4 hours passed the check and produced
a normal-looking report (v1.0 case C16). Unit tests: 17 → 19.

**Effect on the evaluation** (`eval/cases_v1.1.json`, the same 16 cases as v1.0, results in
`eval/results/v1.1/`; the v1.0 results are kept unchanged in `eval/results/v1.0/`)

| Condition | v1.0 | v1.1 |
|---|---|---|
| Agent | 15 / 16 (silent wrong report: C16) | **16 / 16** |
| Baseline (unchanged code) | 4 / 16 | 4 / 16 |

C16 now ends `stopped_safely` after 2 tool calls: "labor data: Packing has 50 units but 0.4 hours,
which rounds to 0. Nothing was saved." All other cases have the same outcome as in v1.0.
Because C16 was used to find this fix, 16 / 16 is no longer a held-out result.

## v1.2: input gate moved out of the brain (after Nov 30), built 2026-12-06
**Why:** while checking the architecture slide, the author found that the scripted brain's
input check lived inside `scripted_policy`, so the claim "controls sit outside the brain" was
true for the Claude brain but not for the scripted one.

**Change:** the input gate now runs in `react.run()` before any brain is consulted; the trace
records it as a `gate` event. No behavior change was intended. Unit tests: 19 → 20.

**Effect on the evaluation** (`eval/cases_v1.2.json`, the same 16 cases): every case's ending,
tool-call count and pass result under both conditions is identical to v1.1 (agent 16 / 16,
baseline 4 / 16). Only C4's trace differs: the gate, not the brain, asks for the target.

## Field use: the Claude-driven agent
The Claude-driven agent has run on several managers' computers and worked. Managers also tested it
without access to the data: when the APIs were not working, they loaded manual CSV files, the same
fallback path that cases C5 and C9 check with the scripted brain. This is real-use evidence reported
by the author, not an automated result: the 16-case suite in `eval/` runs the scripted brain only.
