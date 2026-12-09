# Data sources, tools and licenses

| Item | What it is | Source | License |
|---|---|---|---|
| `data/*/labor.json` | Hours and units by department | Synthetic; written by hand for this project | Project's own work |
| `data/*/plan_snapshot.json` | Planned hours and rates | Synthetic; written by hand for this project | Project's own work |
| `data/*/plan_fallback.csv` | Plan as a CSV export | Synthetic; written by hand for this project | Project's own work |
| `data/injected_1202`, `data/malformed_*`, `data/tiny_hours_1202`, … | Adversarial, edge and failure scenarios | Synthetic; edited copies of the normal day | Project's own work |
| `RULES.md` | Business rules | Invented for this project | Project's own work |
| Python 3.9+ standard library | Runtime | python.org | PSF License |
| `anthropic` Python SDK (optional, Claude brain only; not used in any result) | API client | PyPI | MIT |
| Claude model `claude-opus-5-5` (optional; never called) | Brain 2 | Anthropic API | Anthropic commercial terms |

The project is framed around Amazon warehouse reporting; the author is cleared to
use the Amazon name. No private, restricted or internal information is used:
the site, departments, rules and numbers are all invented.
