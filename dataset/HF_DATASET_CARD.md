---
license: cc-by-4.0
task_categories:
  - text-generation
  - text-classification
language:
  - en
pretty_name: one21tools-benchmarks
size_categories:
  - 1K<n<10K
tags:
  - llm-evaluation
  - agent-skills
  - claude-code
  - ablation-study
  - prompt-engineering
  - llm-as-a-judge
  - cross-family-judging
configs:
  - config_name: judgments
    data_files:
      - split: train
        path: judgments.jsonl
  - config_name: runs
    data_files:
      - split: train
        path: runs.csv
---

# one21tools-benchmarks

Empirical ablation records and **2,478 blinded LLM-as-a-judge evaluations** across 34 controlled experiments testing whether Claude Code skills (`SKILL.md`), `CLAUDE.md` sections, trigger descriptions, and multi-agent decision panels actually earn their context cost (July–October 2026).

* **Full raw archive & scripts:** [one21labs/one21tools-benchmarks](https://github.com/one21labs/one21tools-benchmarks)
* **Measurement harness & narrative write-ups:** [one21labs/experiment-design](https://github.com/one21labs/experiment-design)
* **Surviving skills:** [one21labs/one21tools](https://github.com/one21labs/one21tools)

## Headline Findings

1. **Eval circularity dominates skill gains:** Across shipped skills, evals written *with the skill in view* showed `+0.37` over bare (`[+0.23, +0.50]`). Blind-authored evals showed `+0.04` (`[-0.03, +0.11]`), with the bare model already at `0.82`.
2. **Operational rules move behavior; conceptual prose does not:** Splitting `engineering-principles` into operational rules vs. conceptual definitions showed the operational half reproduced the full effect (`+0.21`) while the conceptual half was inert (`+0.06`).
3. **Multi-agent panels did not beat one careful prompt on decision quality:** `+0.01` (`[-0.18, +0.20]`) at ~4x token cost—though independent advisors did anticipate real failure modes more often (`0.42` vs `0.25` bare vs `0.08` self-debate).
4. **Controlled-English (STE100) rewrites inflated tokens (+33%) and overfit dev prompts:** `+17.4%` on tuning prompts dropped to `-2.1%` on held-out prompts.

## Usage

```python
from datasets import load_dataset

judgments = load_dataset("one21labs/one21tools-benchmarks", "judgments", split="train")
runs = load_dataset("one21labs/one21tools-benchmarks", "runs", split="train")
```

## License

* **Dataset & documentation:** CC BY 4.0
* **Scripts (in GitHub repo):** MIT
* Raw model outputs and judge rationales are AI-generated text provided as-is for research and audit purposes.
