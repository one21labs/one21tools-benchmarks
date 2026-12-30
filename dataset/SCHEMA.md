# Dataset Schema

The normalized files in `dataset/` are deterministically generated from the 34 frozen benchmark directories by `scripts/export_dataset.py`.

## Files

| File | Rows | Format | Description |
|---|---:|---|---|
| `dataset/runs.csv` | 34 | CSV (UTF-8) | One row per dated experiment directory (metadata, topic, judge coverage, provisional flag). |
| `dataset/judgments.jsonl` | 2,478 | JSON Lines (UTF-8) | One row per blinded `(cell, judge)` evaluation record across all runs with committed cell-level grades. |

---

## `dataset/runs.csv`

| Column | Type | Description |
|---|---|---|
| `run_id` | string | Directory name (`YYYY-MM-DD-<slug>`). |
| `date` | string | ISO date (`YYYY-MM-DD`). |
| `topic` | string | High-level experiment category (`skill-vs-bare-battery`, `skill-content-partition`, `claude-md-ablation`, `multi-agent-decision-panel`, `eval-provenance-split`, etc.). |
| `title` | string | First H1 heading from the directory's `README.md` (empty if no README). |
| `has_readme` | bool | Whether the run directory contains a `README.md`. |
| `has_raw_outputs` | bool | Whether raw model outputs (`outputs/` or `phase1/outputs/`) are committed. |
| `n_judgments` | int | Number of cell-level judgment rows extracted into `judgments.jsonl`. |
| `judges` | string | Semicolon-separated list of judges present in `judgments.jsonl` for this run. |
| `cross_judge_present` | bool | Whether a cross-family judge (`grok-4.5`) graded cells in this run. |
| `provisional` | bool | `True` if the run's title explicitly flags `PROVISIONAL` or `FRAME-UNCHECKED` (same-family judge only). |
| `result_files` | string | Semicolon-separated list of top-level aggregate result files in the run directory. |

---

## `dataset/judgments.jsonl`

| Field | Type | Description |
|---|---|---|
| `run_id` | string | Source dated directory (`YYYY-MM-DD-<slug>`). |
| `bid` | string | Blinded cell identifier (typically a 12-char SHA-256 prefix or structured cell ID). |
| `subject` | string | Skill, `CLAUDE.md` section, or experiment subject under test. |
| `eval_id` | string | Evaluation/scenario/task identifier within `subject`. |
| `model` | string | Generator model identifier when recorded per-cell (e.g., `claude-opus-5-5`, `claude-sonnet-5-5`; empty string for earlier runs where generator model is recorded in `metadata.json`). |
| `arm` | string | Experimental arm (`without`/`bare`, `with`, `with-new`, `with-operational`, `with-conceptual`, `A`/`B`/`C`/`D`, `wp`, `cek`, etc.). |
| `rep` | string | Replicate index (`1`, `2`, `3`, ...). |
| `judge` | string | Judge model (`claude-sonnet`, `grok-4.5`, `claude-opus-5-5`). |
| `met_count` | int \| null | Number of expectations marked MET by the primary grader. |
| `total_expectations` | int \| null | Total expectations evaluated for this cell. |
| `fraction_met` | float \| null | `met_count / total_expectations` (before prosecutor adjustment). |
| `prosecutor_met` | int \| null | Downgrade-only adversarial prosecutor re-count (when applied). |
| `met_final` | int \| null | Final met count: `min(met_count, prosecutor_met)` when prosecutor ran, else `met_count`. |
| `fraction_final` | float \| null | `met_final / total_expectations` — the primary headline metric. |
| `per_expectation_met` | object \| null | Map of expectation index (`"1"`, `"2"`, ...) to boolean MET/NOT-MET (present in July 17–18 and October 2026 runs). |
| `evidence` | string | Truncated (<=500 chars) judge rationale; full verbatim rationale lives in `source_file`. |
| `source_file` | string | Relative path to the raw committed grading file in this repository. |

---

## Quickstart

### Python (standard library)
```python
import csv, json

with open("dataset/runs.csv") as f:
    runs = list(csv.DictReader(f))

with open("dataset/judgments.jsonl") as f:
    judgments = [json.loads(line) for line in f]

print(f"{len(runs)} runs, {len(judgments)} blinded cell judgments")
```

### pandas
```python
import pandas as pd

runs = pd.read_csv("dataset/runs.csv")
judgments = pd.read_json("dataset/judgments.jsonl", lines=True)

# Compare cross-family judge agreement on runs graded by both Claude and Grok
print(judgments.groupby(["judge"])["fraction_final"].agg(["count", "mean"]))
```

---

## Methodological Caveats

1. **Tool-denied single-turn setup:** Most runs executed `claude -p` in an empty directory with tools denied (`Bash`, `Read`, `Edit`, `Write`, `Task`, etc.), measuring single-turn prose/code compliance rather than end-to-end multi-turn agent trajectories.
2. **Eval provenance bias:** As documented in `2026-10-12-g8-shortfall/`, evaluations authored with the skill in view showed much larger deltas (`+0.37`) than blind-authored evaluations (`+0.04`). Do not pool them blindly without accounting for provenance.
3. **Provisional runs:** The October 2026 runs (`2026-10-12-skill-vs-bare-two-models`, `2026-10-12-g8-shortfall`) have `provisional=True` because they were graded only by `claude-opus-5-5` (same family as the generators) and have not yet received a cross-family judge pass.
4. **Small cluster counts:** Most skills were evaluated on $n = 4$ to $n = 10$ scenarios; per-skill confidence intervals are wide.
