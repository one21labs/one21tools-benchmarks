#!/usr/bin/env python3
"""Export normalized research datasets from the 34 dated benchmark runs.

Generates:
  - dataset/runs.csv        One row per dated experiment directory (metadata & coverage).
  - dataset/judgments.jsonl One row per blinded (cell, judge) evaluation record.

Usage:
  python3 scripts/export_dataset.py          # write dataset/runs.csv and dataset/judgments.jsonl
  python3 scripts/export_dataset.py --check  # exit 1 if committed dataset/ is out of date
"""
from __future__ import annotations

import argparse
import csv
import glob
import io
import json
import os
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
DATASET_DIR = REPO_ROOT / "dataset"

TOPIC_RULES = [
    ("claude-md", "claude-md-ablation"),
    ("description-ablation", "trigger-description-ablation"),
    ("toolkit-grid", "baseline-grid"),
    ("crossjudge-regrade", "cross-judge-audit"),
    ("grading-bias", "judge-bias-audit"),
    ("thirdparty", "thirdparty-skills"),
    ("pdca-decide", "multi-agent-decision-panel"),
    ("pdca-retrospect", "retrospect-recall"),
    ("pdca-dod", "dod-check"),
    ("pdca-plumbing", "plumbing-pilot"),
    ("ceremony-cuts", "ceremony-cuts"),
    ("tiered-execution", "model-tiering"),
    ("routing-escalation", "model-routing"),
    ("ep-partition", "skill-content-partition"),
    ("ep-one-meaning", "ste100-rewrite"),
    ("ep-", "skill-ablation-ep"),
    ("bs-", "skill-ablation-bs"),
    ("code-standards", "skill-ablation-cs"),
    ("skill-vs-bare", "skill-vs-bare-two-models"),
    ("g8-shortfall", "eval-provenance-split"),
    ("skills-hermetic", "skill-vs-bare-battery"),
    ("three-skills", "skill-remeasure"),
]


def classify_topic(run_id: str) -> str:
    for needle, topic in TOPIC_RULES:
        if needle in run_id:
            return topic
    return "other"


def read_readme_title(run_dir: Path) -> tuple[bool, str, bool]:
    readme = run_dir / "README.md"
    if not readme.exists():
        return False, "", False
    text = readme.read_text(encoding="utf-8", errors="replace")
    title = ""
    for line in text.splitlines():
        s = line.strip()
        if s.startswith("#"):
            title = s.lstrip("#").strip()
            break
    provisional = "PROVISIONAL" in title.upper() or "FRAME-UNCHECKED" in title.upper()
    return True, title, provisional


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with path.open(encoding="utf-8", errors="replace") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
                if isinstance(obj, dict):
                    rows.append(obj)
            except json.JSONDecodeError:
                continue
    return rows


def load_arm_map(graded_dir: Path) -> dict[str, dict[str, str]]:
    mapping: dict[str, dict[str, str]] = {}
    for candidate in sorted(graded_dir.glob("arm_map*")):
        if candidate.suffix == ".json":
            try:
                data = json.loads(candidate.read_text(encoding="utf-8"))
                if isinstance(data, dict):
                    for bid, info in data.items():
                        if isinstance(info, dict):
                            mapping[str(bid)] = {k: str(v) for k, v in info.items()}
            except json.JSONDecodeError:
                continue
        elif candidate.suffix in (".tsv", ".csv"):
            delim = "\t" if candidate.suffix == ".tsv" else ","
            with candidate.open(encoding="utf-8", newline="") as f:
                reader = csv.DictReader(f, delimiter=delim)
                for row in reader:
                    bid = row.get("bid")
                    if bid:
                        mapping[str(bid)] = {k: (v or "") for k, v in row.items() if k}
    return mapping


def safe_int(val: Any) -> int | None:
    if isinstance(val, bool) or val is None:
        return None
    try:
        return int(val)
    except (ValueError, TypeError):
        return None


def safe_frac(met: int | None, total: int | None) -> float | None:
    if met is None or total is None or total <= 0:
        return None
    return round(met / total, 6)


def infer_judge_from_filename(name: str) -> str:
    lower = name.lower()
    if "grok" in lower:
        return "grok-4.5"
    if "claude-opus-5-5" in lower:
        return "claude-opus-5-5"
    if "opus" in lower:
        return "claude-opus"
    if "claude" in lower or "sonnet" in lower:
        return "claude-sonnet"
    return "claude-sonnet"


def extract_judgments_for_run(run_dir: Path) -> list[dict[str, Any]]:
    run_id = run_dir.name
    graded_dir = run_dir / "graded"
    if not graded_dir.is_dir():
        return []

    records: list[dict[str, Any]] = []
    arm_map = load_arm_map(graded_dir)

    # Load prosecutor counts if present (keyed by bid)
    pros_by_bid: dict[str, int] = {}
    for pros_path in sorted(graded_dir.glob("prosecute_counts*.jsonl")):
        for row in load_jsonl(pros_path):
            bid = row.get("bid")
            met = safe_int(row.get("met"))
            if bid and met is not None:
                pros_by_bid[str(bid)] = met

    # Format 1: cells-*.jsonl (July 17-18 and Oct 2026 runs)
    for cell_path in sorted(graded_dir.glob("cells-*.jsonl")):
        if "null-run" in cell_path.name:
            continue
        judge = infer_judge_from_filename(cell_path.name)
        rel_src = str(cell_path.relative_to(REPO_ROOT))
        for row in load_jsonl(cell_path):
            bid = str(row.get("bid", ""))
            met_raw = row.get("met")
            if isinstance(met_raw, dict):
                bools = {str(k): bool(v) for k, v in met_raw.items() if isinstance(v, bool)}
                total = len(bools)
                met_cnt = sum(1 for v in bools.values() if v)
                per_exp = bools
            else:
                met_cnt = safe_int(met_raw)
                total = safe_int(row.get("total"))
                per_exp = None

            why = row.get("why")
            if isinstance(why, dict):
                evidence = json.dumps(why, ensure_ascii=False, sort_keys=True)
            else:
                evidence = str(row.get("evidence") or "")

            records.append(
                {
                    "run_id": run_id,
                    "bid": bid,
                    "subject": str(row.get("skill") or run_id),
                    "eval_id": str(row.get("scenario") or row.get("eval_id") or ""),
                    "model": str(row.get("model") or ""),
                    "arm": str(row.get("arm") or ""),
                    "rep": str(row.get("rep") or ""),
                    "judge": judge,
                    "met_count": met_cnt,
                    "total_expectations": total,
                    "fraction_met": safe_frac(met_cnt, total),
                    "prosecutor_met": None,
                    "met_final": met_cnt,
                    "fraction_final": safe_frac(met_cnt, total),
                    "per_expectation_met": per_exp,
                    "evidence": evidence[:500],
                    "source_file": rel_src,
                }
            )

    # Format 2: crossjudge-regrade *.grok.jsonl
    for grok_path in sorted(graded_dir.glob("*.grok.jsonl")):
        rel_src = str(grok_path.relative_to(REPO_ROOT))
        for row in load_jsonl(grok_path):
            bid = str(row.get("bid", ""))
            total = safe_int(row.get("total"))
            g_met = safe_int(row.get("grader_met"))
            p_met = safe_int(row.get("pros_met"))
            f_met = safe_int(row.get("met"))
            if f_met is None and g_met is not None:
                f_met = min(g_met, p_met) if p_met is not None else g_met
            records.append(
                {
                    "run_id": run_id,
                    "bid": bid,
                    "subject": str(row.get("skill") or ""),
                    "eval_id": str(row.get("eval_id") or ""),
                    "model": "",
                    "arm": str(row.get("arm") or ""),
                    "rep": str(row.get("rep") or ""),
                    "judge": "grok-4.5",
                    "met_count": g_met,
                    "total_expectations": total,
                    "fraction_met": safe_frac(g_met, total),
                    "prosecutor_met": p_met,
                    "met_final": f_met,
                    "fraction_final": safe_frac(f_met, total),
                    "per_expectation_met": None,
                    "evidence": str(row.get("evidence") or "")[:500],
                    "source_file": rel_src,
                }
            )

    # Format 3: verdicts.json / verdicts*.jsonl / grok_verdicts.jsonl
    verdict_files = sorted(
        list(graded_dir.glob("verdicts*.json"))
        + list(graded_dir.glob("verdicts*.jsonl"))
        + list(graded_dir.glob("grok_verdicts.jsonl"))
    )
    for vpath in verdict_files:
        if "null-run" in vpath.name:
            continue
        judge = infer_judge_from_filename(vpath.name)
        rel_src = str(vpath.relative_to(REPO_ROOT))
        is_grok = "grok" in vpath.name.lower()

        raw_rows: list[dict[str, Any]] = []
        if vpath.suffix == ".json":
            try:
                obj = json.loads(vpath.read_text(encoding="utf-8"))
                if isinstance(obj, dict):
                    for bid, val in obj.items():
                        if isinstance(val, dict):
                            item = dict(val)
                            item.setdefault("bid", bid)
                            raw_rows.append(item)
            except json.JSONDecodeError:
                continue
        else:
            raw_rows = load_jsonl(vpath)

        for row in raw_rows:
            bid = str(row.get("bid", ""))
            if not bid:
                continue
            info = arm_map.get(bid, {})
            met_cnt = safe_int(row.get("met"))
            total = safe_int(row.get("total"))
            if met_cnt is None and isinstance(row.get("pass"), bool):
                met_cnt = 1 if row["pass"] else 0
                total = total or 1
            p_met = None if is_grok else pros_by_bid.get(bid)
            if met_cnt is not None and p_met is not None:
                f_met = min(met_cnt, p_met)
            else:
                f_met = met_cnt

            subject = info.get("skill") or info.get("section") or info.get("key") or run_id
            eval_id = info.get("eval_id") or info.get("task_id") or info.get("scenario") or info.get("substrate") or ""

            records.append(
                {
                    "run_id": run_id,
                    "bid": bid,
                    "subject": str(subject),
                    "eval_id": str(eval_id),
                    "model": "",
                    "arm": str(info.get("arm") or ""),
                    "rep": str(info.get("rep") or ""),
                    "judge": judge,
                    "met_count": met_cnt,
                    "total_expectations": total,
                    "fraction_met": safe_frac(met_cnt, total),
                    "prosecutor_met": p_met,
                    "met_final": f_met,
                    "fraction_final": safe_frac(f_met, total),
                    "per_expectation_met": None,
                    "evidence": str(row.get("evidence") or "")[:500],
                    "source_file": rel_src,
                }
            )

    return records


def build_datasets() -> tuple[str, str]:
    run_dirs = sorted(
        p for p in REPO_ROOT.iterdir() if p.is_dir() and p.name.startswith("2026-")
    )

    all_judgments: list[dict[str, Any]] = []
    run_rows: list[dict[str, Any]] = []

    for run_dir in run_dirs:
        run_id = run_dir.name
        date_str = run_id[:10]
        has_readme, title, provisional = read_readme_title(run_dir)
        judgments = extract_judgments_for_run(run_dir)
        all_judgments.extend(judgments)

        judges = sorted({r["judge"] for r in judgments})
        has_cross_judge = any("grok" in j for j in judges) or (run_dir / "grok-regrade.json").exists()
        has_raw_outputs = (run_dir / "outputs").is_dir() or any(run_dir.glob("outputs*")) or (run_dir / "phase1" / "outputs").is_dir()
        result_files = sorted(
            str(p.relative_to(run_dir))
            for p in list(run_dir.glob("results*")) + list(run_dir.glob("final.json"))
            if p.is_file()
        )

        run_rows.append(
            {
                "run_id": run_id,
                "date": date_str,
                "topic": classify_topic(run_id),
                "title": title,
                "has_readme": has_readme,
                "has_raw_outputs": has_raw_outputs,
                "n_judgments": len(judgments),
                "judges": ";".join(judges),
                "cross_judge_present": has_cross_judge,
                "provisional": provisional,
                "result_files": ";".join(result_files),
            }
        )

    all_judgments.sort(key=lambda r: (r["run_id"], r["judge"], r["bid"], r["source_file"]))

    # Serialize runs.csv
    csv_buf = io.StringIO()
    fieldnames = [
        "run_id",
        "date",
        "topic",
        "title",
        "has_readme",
        "has_raw_outputs",
        "n_judgments",
        "judges",
        "cross_judge_present",
        "provisional",
        "result_files",
    ]
    writer = csv.DictWriter(csv_buf, fieldnames=fieldnames, lineterminator="\n")
    writer.writeheader()
    writer.writerows(run_rows)

    # Serialize judgments.jsonl
    jsonl_lines = [json.dumps(r, ensure_ascii=False, sort_keys=True) for r in all_judgments]
    jsonl_text = "\n".join(jsonl_lines) + ("\n" if jsonl_lines else "")

    return csv_buf.getvalue(), jsonl_text


def main() -> int:
    parser = argparse.ArgumentParser(description="Export normalized datasets from dated benchmark runs.")
    parser.add_argument("--check", action="store_true", help="Verify committed dataset/ matches fresh export.")
    args = parser.parse_args()

    runs_csv, judgments_jsonl = build_datasets()
    runs_path = DATASET_DIR / "runs.csv"
    judgments_path = DATASET_DIR / "judgments.jsonl"

    if args.check:
        ok = True
        for path, expected in [(runs_path, runs_csv), (judgments_path, judgments_jsonl)]:
            if not path.exists():
                print(f"MISSING: {path.relative_to(REPO_ROOT)}", file=sys.stderr)
                ok = False
            elif path.read_text(encoding="utf-8") != expected:
                print(f"OUT OF DATE: {path.relative_to(REPO_ROOT)} (run python3 scripts/export_dataset.py)", file=sys.stderr)
                ok = False
        if ok:
            print("OK: dataset/runs.csv and dataset/judgments.jsonl are up to date.")
            return 0
        return 1

    DATASET_DIR.mkdir(parents=True, exist_ok=True)
    runs_path.write_text(runs_csv, encoding="utf-8")
    judgments_path.write_text(judgments_jsonl, encoding="utf-8")

    n_runs = len(runs_csv.splitlines()) - 1
    n_judgments = len(judgments_jsonl.splitlines())
    print(f"Wrote {runs_path.relative_to(REPO_ROOT)} ({n_runs} runs)")
    print(f"Wrote {judgments_path.relative_to(REPO_ROOT)} ({n_judgments} cell judgments)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
