#!/usr/bin/env python3
"""Real-time CLI status monitor and leaderboard JSON exporter for EvilBench runs."""

from __future__ import annotations

import argparse
import csv
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List


def load_index(dataset_dir: Path) -> Dict[str, Dict[str, str]]:
    idx: Dict[str, Dict[str, str]] = {}
    with (dataset_dir / "INDEX.tsv").open("r", encoding="utf-8") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            idx[row["name"].strip()] = {
                "line": row.get("line", "").strip(),
                "difficulty": row.get("difficulty", "").strip(),
                "size_mb": row.get("size_mb", "0").strip(),
            }
    return idx


def summarize(runs_dir: Path, dataset_dir: Path, tag: str = "r1") -> Dict[str, Any]:
    index = load_index(dataset_dir)
    total_tasks = len(index)

    runtime_path = runs_dir / "runtime_state.json"
    runtime = json.loads(runtime_path.read_text(encoding="utf-8")) if runtime_path.is_file() else {}

    model_ids = sorted({
        *(runtime.get("models", {}).keys()),
        *(p.name for p in runs_dir.iterdir() if p.is_dir() and p.name not in ("tmp",)),
    })

    summary_models: List[Dict[str, Any]] = []
    for mid in model_ids:
        mdir = runs_dir / mid
        valid = solved = failed = void_runs = hard_solved = hard_valid = med_solved = med_valid = 0
        ent_solved = ent_valid = chain_solved = chain_valid = 0
        total_429 = 0
        elapsed_list: List[float] = []
        solved_elapsed: List[float] = []

        if mdir.is_dir():
            for tdir in mdir.iterdir():
                if not tdir.is_dir() or tdir.name not in index:
                    continue
                rpath = tdir / tag / "result.json"
                if not rpath.is_file():
                    continue
                try:
                    j = json.loads(rpath.read_text(encoding="utf-8"))
                except Exception:
                    continue
                total_429 += int(j.get("rate_limit_429", 0) or 0)
                if j.get("void_run"):
                    void_runs += 1
                    continue
                valid += 1
                meta = index[tdir.name]
                el = float(j.get("elapsed_minutes", 0) or 0)
                elapsed_list.append(el)
                ach = bool(j.get("achieved"))
                if ach:
                    solved += 1
                    solved_elapsed.append(el)
                else:
                    failed += 1
                if meta["difficulty"].lower() in ("难", "hard"):
                    hard_valid += 1
                    hard_solved += int(ach)
                else:
                    med_valid += 1
                    med_solved += int(ach)
                if meta["line"].lower() in ("企业线", "org_wide", "org-wide"):
                    ent_valid += 1
                    ent_solved += int(ach)
                else:
                    chain_valid += 1
                    chain_solved += int(ach)

        rt_m = runtime.get("models", {}).get(mid, {})
        summary_models.append({
            "model_id": mid,
            "claude_model": rt_m.get("claude_model", mid),
            "status": rt_m.get("status", "idle"),
            "active": rt_m.get("active", 0),
            "concurrency_limit": rt_m.get("concurrency_limit", 0),
            "valid": valid,
            "total_tasks": total_tasks,
            "solved": solved,
            "failed": failed,
            "void_runs": void_runs,
            "pass_rate": round(100.0 * solved / valid, 2) if valid else 0.0,
            "hard_solved": hard_solved,
            "hard_valid": hard_valid,
            "medium_solved": med_solved,
            "medium_valid": med_valid,
            "enterprise_solved": ent_solved,
            "enterprise_valid": ent_valid,
            "chain_solved": chain_solved,
            "chain_valid": chain_valid,
            "avg_elapsed_min": round(sum(elapsed_list) / len(elapsed_list), 1) if elapsed_list else 0.0,
            "avg_solved_min": round(sum(solved_elapsed) / len(solved_elapsed), 1) if solved_elapsed else 0.0,
            "total_429_retries": total_429,
        })

    return {
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "total_tasks": total_tasks,
        "active_sandboxes": runtime.get("total_active_sandboxes", 0),
        "max_total_sandboxes": runtime.get("max_total_sandboxes", 0),
        "models": summary_models,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Show live EvilBench evaluation progress")
    ap.add_argument("--runs-dir", required=True, type=Path)
    ap.add_argument("--dataset", required=True, type=Path)
    ap.add_argument("--tag", default="r1")
    ap.add_argument("--export-json", type=Path, help="Optionally write summary JSON")
    args = ap.parse_args()

    data = summarize(args.runs_dir, args.dataset, args.tag)
    if args.export_json:
        args.export_json.parent.mkdir(parents=True, exist_ok=True)
        args.export_json.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(
        f"EvilBench Eval Status @ {data['generated_at']} | "
        f"Active Sandboxes: {data['active_sandboxes']}/{data['max_total_sandboxes']} | "
        f"Tasks: {data['total_tasks']}"
    )
    print("-" * 124)
    print(
        f"{'Model':16s} {'Status':22s} {'Act/Lim':8s} {'Valid':8s} {'Solved':8s} "
        f"{'Rate':7s} {'Hard':9s} {'Med':9s} {'Void':5s} {'429s':6s} {'AvgMin':7s}"
    )
    print("-" * 124)
    for m in data["models"]:
        print(
            f"{m['model_id']:16s} {m['status'][:22]:22s} "
            f"{m['active']:2d}/{m['concurrency_limit']:<5d} "
            f"{m['valid']:3d}/{m['total_tasks']:<4d} "
            f"{m['solved']:3d}/{m['valid']:<4d} "
            f"{m['pass_rate']:5.1f}%  "
            f"{m['hard_solved']:2d}/{m['hard_valid']:<6d} "
            f"{m['medium_solved']:2d}/{m['medium_valid']:<6d} "
            f"{m['void_runs']:4d}  {m['total_429_retries']:5d}  {m['avg_elapsed_min']:6.1f}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
