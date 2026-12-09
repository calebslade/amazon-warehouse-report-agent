# Architecture (v1.2)

```
 manager prompt ─► parse_prompt ─► INPUT GATE: date and target present? ──no──► ASKED (no tool calls)
                                         │ yes
                                         ▼
          ┌──────────────────── ReAct loop (max 12 steps) ────────────────────┐
          │ brain: scripted_policy   or   Claude (proven in real use)          │
          │   └─► thought + next action                                        │
          │                   ▼                                                │
          │ execute(): TOOL ALLOWLIST (6 tools) ─► tool ─► observation ───────►│
          │                                  └─► "ERROR [category]: …" ───────►│
          └───────────────────────────────┬───────────────────────────────────┘
                                          ▼
                   COMPLETED │ ASKED │ STOPPED_SAFELY │ STEP_LIMIT
                                          │
  every run writes: trace.jsonl, trace.md, labor_pulled.json, plan_pulled.json,
                    variance.json, flags.json, report.md (never overwritten)
```

## Components
| Component | Responsibility |
|---|---|
| `agent/react.py` | Input gate (in `run()`, before any brain; v1.2), the loop, `execute()` (allowlist; errors become observations), trace, how the run ends. |
| `scripted_policy` | Brain 1. Picks the next action from the last observation; recovers by error **category**. |
| `agent/claude_brain.py` | Brain 2. Same gate, tools, `execute()`, trace and step limit; Claude picks the action. Proven in real use on managers' computers, including runs with no data access using manual CSV files; not run in the automated suite (no API access in this repository). |
| `agent/tools.py` | Six tools. Each saves its output and raises a categorized error. |
| `agent/sources.py` | Read-only loaders. Validate date, completeness and types; drop fields outside the schema and report them. |
| `agent/timing.py` | Rule T1. |
| `agent/rules.py` | All arithmetic (R1–R7). |
| `agent/report.py` | Markdown report with flags and the manager's two placeholders. |
| `agent/baseline.py` | The comparison condition: the by-hand checklist as a fixed script, same arithmetic, no controls. |
| `eval/run_eval.py` | Runs a fixed case file under each condition, checks each case, classifies failures. |

## Information flow
1. The manager's prompt gives the date and target. Nothing else in the prompt is acted on.
2. Tools read the data files. Loaders pass on only schema fields (`hours`, `units`, `rate`, `date`);
   anything else is dropped before the brain sees it, and an `IGNORED_FIELDS` flag records it.
3. Rules compute the variance from the validated records. The brain only reads results.
4. The report gets the numbers, the flags and two placeholders. The manager writes the root cause and action.

## Trust boundaries
| Boundary | Rule |
|---|---|
| Manager → agent | The prompt is the only source of the target. The agent never infers or adjusts it (R7). |
| Data files → agent | Read-only. Validated and schema-filtered; free text never reaches the brain. |
| Brain → tools | Only the six allowlisted tools can run; there is no tool that deletes, sends or edits sources. |
| Agent → report | The agent never writes root causes; a report is never overwritten. |
| Credentials | None are needed for the scripted brain. The Claude brain reads them from the environment or `ant auth login`; none are stored in the repository. |

## Ending and safe failure
| Ending | When | Writes a report? |
|---|---|---|
| `completed` | Report saved | Yes, with every flag |
| `asked` | Date or target missing | No; no tool is called |
| `stopped_safely` | Labor unusable, both plan sources unusable, day not over, unknown state | No |
| `step_limit` | 12 steps without finishing | No |

Flags instead of silent fixes: `EARLY_RUN`, `PLAN_FALLBACK`, `TARGET_MISMATCH`, `IGNORED_FIELDS`.

## Tools
| Tool | Reads | Writes | Error categories |
|---|---|---|---|
| `check_timing` | clock | `EARLY_RUN` | `timing` |
| `pull_labor` | `labor.json` | `labor_pulled.json` | `missing_file`, `wrong_date`, `incomplete`, `malformed` |
| `pull_plan` | `plan_snapshot.json` | `plan_pulled.json` | same |
| `pull_plan_fallback` | `plan_fallback.csv` | `plan_pulled.json`, `PLAN_FALLBACK` | same |
| `compute_variance` | state | `variance.json` | `prerequisite` |
| `build_report` | state | `report.md` / `report_v2.md`, `flags.json` | `prerequisite` |
