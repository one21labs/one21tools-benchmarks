# one21tools-benchmarks

**Raw measurement archive and normalized dataset for 34 controlled ablation experiments on Claude Code skills (`SKILL.md`), `CLAUDE.md` rules, trigger descriptions, and multi-agent decision panels (July–October 2026).**

This repository is the open data & audit trail behind [one21labs/one21tools](https://github.com/one21labs/one21tools) and [one21labs/experiment-design](https://github.com/one21labs/experiment-design). When `one21tools` was cut down by ~90% on 23-Nov-2026 to keep only what measurement supported, the narrative write-ups moved to [`experiment-design/evidence/`](https://github.com/one21labs/experiment-design/tree/main/evidence) and this repository preserves the complete raw transcripts, blinded grades, prompts, and normalized dataset (**2,478 cell-level judgments** across Claude Sonnet, Claude Opus 5.5, and Grok 4.5).

---

## Headline Empirical Findings

1. **Eval circularity dominates skill gains ([`2026-10-12-g8-shortfall/`](2026-10-12-g8-shortfall/README.md)):** Across shipped skills, evals authored *with the skill in view* showed a `+0.37` gain over the bare model (`95% CI [+0.23, +0.50]`). Blind-authored evals showed `+0.04` (`[-0.03, +0.11]`), with the bare model already scoring `0.82`.
2. **Operational rules move behavior; conceptual prose does not ([`2026-07-18-ep-partition/`](2026-07-18-ep-partition/README.md)):** Splitting `engineering-principles` into operational rules (what to do, when) vs. conceptual prose (definitions, philosophy) showed the operational half alone reproduced the full skill's effect (`+0.21`), while the conceptual half was inert (`+0.06`). The same pattern held in `CLAUDE.md` section ablations ([`2026-07-09-claude-md-sections/`](2026-07-09-claude-md-sections/README.md)), where a concrete "Shipping" section scored `+0.83`.
3. **Multi-agent panels did not beat one careful prompt on decision quality ([`2026-07-12-pdca-decide-outcome/`](2026-07-12-pdca-decide-outcome/README.md)):** Comparing a multi-agent decision panel against a single cost-matched prompt yielded `+0.01` (`[-0.18, +0.20]`) at ~4x token cost. The panel's one real edge was anticipating how a decision would actually fail (`0.42` vs `0.25` bare vs `0.08` self-debate).
4. **Controlled-English (STE100) rewrites inflated tokens (+33%) and overfit tuning prompts ([`2026-10-18-ep-one-meaning/`](2026-10-18-ep-one-meaning/README.md)):** The one rewrite that cleared `+10%` on dev prompts (`+17.4%`) scored `-2.1%` (`[-0.045, +0.012]`) on held-out prompts.
5. **Cross-family judging changes verdicts ([`2026-07-17-crossjudge-regrade/`](2026-07-17-crossjudge-regrade/README.md)):** Re-grading 414 blinded cells from Claude Sonnet to Grok 4.5 kept 9 of 10 primary verdicts intact and flipped 1 (`bs-iter2`: `NO MERGE` under Sonnet → `MERGE` under Grok), plus surfaced a ~20pp leniency gap on earlier panel runs.

For the full synthesis of what was kept, what was deleted, and why, read [`experiment-design/evidence/README.md`](https://github.com/one21labs/experiment-design/blob/main/evidence/README.md).

---

## Quickstart: Load the Normalized Dataset

Every dated directory preserves its original raw artifacts, and [`scripts/export_dataset.py`](scripts/export_dataset.py) exports them into two clean, schema-documented files under [`dataset/`](dataset/):

* [`dataset/runs.csv`](dataset/runs.csv) — 34 experiment directories with topic, model/judge coverage, and provisional flags.
* [`dataset/judgments.jsonl`](dataset/judgments.jsonl) — 2,478 blinded `(cell, judge)` evaluations (`claude-sonnet`: 1,320; `grok-4.5`: 678; `claude-opus-5-5`: 480) including primary grader score, downgrade-only adversarial prosecutor count, and rationale.
* [`dataset/SCHEMA.md`](dataset/SCHEMA.md) — full field definitions and methodological caveats.

```python
import pandas as pd

runs = pd.read_csv("dataset/runs.csv")
judgments = pd.read_json("dataset/judgments.jsonl", lines=True)

print(judgments.groupby("judge")["fraction_final"].agg(["count", "mean"]))
```

To regenerate and verify the dataset export locally:
```bash
python3 scripts/export_dataset.py --check
```

---

## Experiment Index (34 Runs)

| Date & Directory | Topic | Judges | Status | Summary / Headline |
|---|---|---|---|---|
| [`2026-07-07-toolkit-grid`](2026-07-07-toolkit-grid/results.md) | Baseline grid | Sonnet | Historical | Initial 4-skill × 3-model baseline + trigger-kit queries |
| [`2026-07-08-claude-md-template-ablation`](2026-07-08-claude-md-template-ablation/README.md) | `CLAUDE.md` ablation | Sonnet | Historical | Non-hermetic template ablation (superseded by hermetic run) |
| [`2026-07-08-claude-md-template-ablation-hermetic`](2026-07-08-claude-md-template-ablation-hermetic/README.md) | `CLAUDE.md` ablation | Sonnet | Verified | Hermetic ablation of "Feedback = PDCA trigger" section |
| [`2026-07-08-ep-loophole-oos-retest`](2026-07-08-ep-loophole-oos-retest/) | `engineering-principles` | Sonnet | Raw only | Out-of-sample loophole retest (no write-up) |
| [`2026-07-08-grading-bias-audit`](2026-07-08-grading-bias-audit/) | Judge audit | Sonnet | Raw only | Early grading bias audit (no write-up) |
| [`2026-07-08-skills-hermetic`](2026-07-08-skills-hermetic/README.md) | 4-skill battery | Sonnet + Grok* | Cross-judged | Overall `KEEP` (`+0.088 [+0.019, +0.156]`); per-skill underpowered |
| [`2026-07-09-bs-iter2-remeasure`](2026-07-09-bs-iter2-remeasure/README.md) | `building-skills` | Sonnet + Grok* | Judge-fragile | `NO MERGE` under Sonnet; flipped to `MERGE` under Grok re-grade |
| [`2026-07-09-claude-md-sections`](2026-07-09-claude-md-sections/README.md) | `CLAUDE.md` sections | Sonnet | Single-family | Section-by-section ablation; `shipping` (`+0.833`) carried overall gain |
| [`2026-07-09-description-ablation`](2026-07-09-description-ablation/README.md) | Trigger descriptions | Sonnet | Trigger test | Frontmatter description trim A/B (issue #30) |
| [`2026-07-09-ep-remeasure-hermetic`](2026-07-09-ep-remeasure-hermetic/README.md) | `engineering-principles` | Sonnet + Grok* | Cross-judged | `MERGE` (weak confidence, `+0.206` vs bare) |
| [`2026-07-09-three-skills-remeasure`](2026-07-09-three-skills-remeasure/README.md) | 3-skill remeasure | Sonnet + Grok* | Cross-judged | Re-measure of `code-standards`, `building-skills`, `optimizing-context` |
| [`2026-07-10-description-ablation`](2026-07-10-description-ablation/README.md) | Trigger descriptions | Sonnet | Trigger test | Replication; caught per-query regression hidden by aggregate TP |
| [`2026-07-10-ep-loophole-oos-hermetic`](2026-07-10-ep-loophole-oos-hermetic/README.md) | `engineering-principles` | Sonnet | Single-family | Hermetic out-of-sample loophole retest |
| [`2026-07-10-routing-escalation`](2026-07-10-routing-escalation/README.md) | Model routing | Haiku / Sonnet | Diagnostic | Routing escalation benchmark |
| [`2026-07-10-tiered-execution`](2026-07-10-tiered-execution/README.md) | Model tiering | Sonnet | Single-family | Haiku vs. Sonnet vs. Opus tiered execution pilot |
| [`2026-07-10-tiered-execution-fullgrid`](2026-07-10-tiered-execution-fullgrid/README.md) | Model tiering | Sonnet | Single-family | Full-grid tiered execution comparison |
| [`2026-07-12-pdca-plumbing-pilot`](2026-07-12-pdca-plumbing-pilot/README.md) | Plumbing pilot | — | Pilot | Cost & harness calibration for PDCA instruments |
| [`2026-07-12-pdca-decide-outcome`](2026-07-12-pdca-decide-outcome/README.md) | Decision panel | Opus / Sonnet | Single-family | Panel vs. cost-matched single prompt: `+0.01 [-0.18, +0.20]` |
| [`2026-07-12-pdca-retrospect-recall`](2026-07-12-pdca-retrospect-recall/README.md) | Retrospect recall | Sonnet | Single-family | Seeded-defect recall benchmark v1 |
| [`2026-07-13-pdca-decide-armd`](2026-07-13-pdca-decide-armd/README.md) | Decision panel | Opus + Grok | Cross-judged | Arm-D follow-up; surfaced ~20pp same-family judge leniency gap |
| [`2026-07-13-pdca-retrospect-recall-v2`](2026-07-13-pdca-retrospect-recall-v2/README.md) | Retrospect recall | Sonnet + Grok | Cross-judged | Seeded-defect recall v2 |
| [`2026-07-14-pdca-decide-poker`](2026-07-14-pdca-decide-poker/README.md) | Decision panel | Opus + Grok | Cross-judged | Poker-round decision benchmark |
| [`2026-07-14-pdca-dod-phase0`](2026-07-14-pdca-dod-phase0/README.md) | DoD check | — | Phase-0 kill | Tested whether DoD records predict rubric quality |
| [`2026-07-15-pdca-retrospect-friction-phase0`](2026-07-15-pdca-retrospect-friction-phase0/README.md) | Retrospect friction | — | Phase-0 kill | Friction-channel extraction kill test |
| [`2026-07-17-ceremony-cuts-outcome`](2026-07-17-ceremony-cuts-outcome/README.md) | Ceremony cuts | — | Observational | Post-cut PR outcome audit |
| [`2026-07-17-code-standards-remeasure`](2026-07-17-code-standards-remeasure/README.md) | `code-standards` | Grok + Claude | Cross-judged | `KEEP` strong, judge-robust (`+0.44 [+0.19, +0.69]`) |
| [`2026-07-17-crossjudge-regrade`](2026-07-17-crossjudge-regrade/README.md) | Cross-judge audit | Grok 4.5 | Cross-judged | Re-graded 414 cells from July 8–9 battery; 9/10 primary verdicts robust |
| [`2026-07-17-thirdparty-writing-plans`](2026-07-17-thirdparty-writing-plans/README.md) | Third-party skills | Grok + Claude | Cross-judged | `writing-plans` `KEEP` (`+0.167`), `plan-task` null (`0.000`, tools denied) |
| [`2026-07-18-bs-iter3-remeasure`](2026-07-18-bs-iter3-remeasure/README.md) | `building-skills` | Grok + Claude | Cross-judged | `NO MERGE` (draft reverted per pre-registration) |
| [`2026-07-18-ep-partition`](2026-07-18-ep-partition/README.md) | `engineering-principles` | Sonnet + Grok | Cross-judged | Operational half (`+0.207`) carried effect; conceptual inert (`+0.057`) |
| [`2026-07-18-ep-slim-remeasure`](2026-07-18-ep-slim-remeasure/README.md) | `engineering-principles` | Sonnet + Grok | Cross-judged | `SHIP` — slimmed body retained effect under both judges |
| [`2026-10-12-skill-vs-bare-two-models`](2026-10-12-skill-vs-bare-two-models/README.md) | 4-skill × 2 models | Opus 5.5 | **Provisional** | Opus 5.5 & Sonnet 5.5 battery (same-family judge, awaiting cross-judge) |
| [`2026-10-12-g8-shortfall`](2026-10-12-g8-shortfall/README.md) | Eval provenance split | Opus 5.5 | **Provisional** | In-view evals `+0.366` vs. blind-authored evals `+0.040` |
| [`2026-10-18-ep-one-meaning`](2026-10-18-ep-one-meaning/README.md) | STE100 rewrite | Sonnet | Single-family | `DO NOT ADOPT` — `+33%` chars; `+17.4%` dev overfit to `-2.1%` holdout |

*\*Re-graded under Grok 4.5 in `2026-07-17-crossjudge-regrade`.*

---

## Methodological Caveats

* **Tool-denied single-turn setup:** Most runs executed `claude -p` in an empty directory with tools denied. They measure single-turn compliance, not multi-turn coding-agent trajectories.
* **Small cluster counts ($n = 4\text{--}10$):** Per-skill confidence intervals are wide; many individual cells are `INCONCLUSIVE`.
* **Provisional October runs:** The two `2026-10-12-*` runs are flagged provisional because they were graded only by `claude-opus-5-5` (same family as the generators).
* **Frozen historical archive:** The 34 dated directories are preserved as a frozen Jul–Oct 2026 record. Some older harnesses inside dated dirs import forwarding shims in `lib/` that originally pointed into `one21tools` prior to the Nov 2026 split; for the current standalone measurement harness, use [one21labs/experiment-design](https://github.com/one21labs/experiment-design). Historical `ADR NNNN` citations refer to `docs/decisions/` at commit `0a1834d` of `one21labs/one21tools`.
* **Third-party skills:** To keep upstream licenses cleanly separated, the two third-party `.SKILL.md` files evaluated in `2026-07-17-thirdparty-writing-plans/` are not redistributed here; run [`2026-07-17-thirdparty-writing-plans/treatments/fetch.sh`](2026-07-17-thirdparty-writing-plans/treatments/fetch.sh) to fetch and SHA-256-verify the exact upstream commits.

---

## Related Repositories (`one21labs`)

* **[one21labs/experiment-design](https://github.com/one21labs/experiment-design)** — The runnable Claude Code plugin (`/skill-test`, `/compare`) with pre-registration guards, verified cross-family judging, and the narrative write-ups (`evidence/`).
* **[one21labs/one21tools](https://github.com/one21labs/one21tools)** — The four small Claude Code skills (~13 KB total) that survived these measurements.
* **[one21labs/one21tools-benchmarks](https://github.com/one21labs/one21tools-benchmarks)** *(this repo)* — Frozen raw transcripts, blinded grades, and normalized research dataset.

---

## License & Citation

* **Data, transcripts, rubrics, and documentation:** [CC BY 4.0](LICENSE-DATA)
* **Code, scripts, and CI workflows:** [MIT](LICENSE-CODE)
* See [`LICENSE`](LICENSE) for the AI-generated outputs disclaimer and third-party notices, and [`CITATION.cff`](CITATION.cff) to cite this dataset.
