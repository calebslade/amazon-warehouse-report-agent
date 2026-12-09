# Amazon Warehouse Report Generation Agent

A ReAct agent that builds the end-of-shift operations report for a fictional Amazon-style warehouse, Site A:
it pulls labor and plan data with tools, runs tested business rules, flags
anything unusual, and saves a report and a full trace. The manager writes only
the root cause and action. All data, rules and names are invented
(`DATA_SOURCES.md`, `RULES.md`).

## Requirements
- Python 3.9 or newer. No third-party packages for the agent, tests or evaluation.
- No credentials. (Optional Claude brain: `pip install anthropic`, then `ant auth login`
  or set `ANTHROPIC_API_KEY` in your shell. Never put a key in the repository.
  The Claude-driven agent is proven in real use on managers' computers; the
  automated evaluation here runs the scripted brain.)

## Run the agent
```bash
python3 run_agent.py "report for 12/02, target 168,000"
python3 run_agent.py "report for 12/02, target 168,000" --now 2026-12-03T01:15        # early run
python3 run_agent.py "report for 12/02, target 168,000" --data data/fallback_1202      # snapshot missing
python3 run_agent.py "report for 12/02, target 168,000" --data data/injected_1202      # planted instructions
python3 run_agent.py "report for 12/02, target 168,000" --brain baseline              # by-hand checklist
```
Output goes to `out/manual_run/` (change with `--out`): `report.md`, `trace.md`,
`trace.jsonl`, `flags.json` and every intermediate file.

## Test and evaluate
```bash
python3 -m unittest discover -s tests -t .
python3 eval/run_eval.py eval/cases_v1.2.json
```
The evaluation runs every case under two conditions, the agent and the baseline,
and writes `eval/results/v1.2/summary.md` and `results.json`, plus one folder per
condition and case with its report and trace. No data preparation is needed:
each case names its own folder under `data/`.

## Earlier stages
The project was built in five stages (v0.1, v0.2, v1.0, v1.1, v1.2; see `CHANGELOG.md`).
Each stage's case file is kept in `eval/` (`cases_v0.1.json` … `cases_v1.2.json`), and its
recorded results, reports and traces are kept under `eval/results/<stage>/`. The code in this
repository is the final stage; running an earlier case file against it uses the final code.

## Layout
| Path | Purpose |
|---|---|
| `agent/react.py` | ReAct loop, input gate, tool allowlist, scripted brain, trace |
| `agent/claude_brain.py` | Claude brain behind the same loop (proven in real use; not part of the automated suite) |
| `agent/baseline.py` | By-hand checklist baseline |
| `agent/tools.py` | The six tools |
| `agent/sources.py` | Read-only, validated access to the data |
| `agent/rules.py`, `agent/timing.py` | Business rules and timing rule |
| `agent/report.py` | Renders the report |
| `eval/` | Case files, runner, recorded results for each stage |
| `ARCHITECTURE.md` | Components, information flow, trust boundaries, endings |
| `CHANGELOG.md` | What changed at each stage, the evidence behind it, failures |
