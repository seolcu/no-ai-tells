#!/usr/bin/env python3
"""Unblind A/B judgments and print a combined automated + human evaluation summary.

Usage:
  python3 evals/scripts/unblind.py evals/runs/<run-id> [--judgments path/to/judgments.json]
"""
import argparse
import json
from pathlib import Path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("run_dir", help="Path to evals/runs/<run-id>")
    parser.add_argument("--judgments", default=None, help="Path to judgments.json (defaults to <run_dir>/judgments.json)")
    args = parser.parse_args()

    run_dir = Path(args.run_dir).resolve()
    mapping = json.loads((run_dir / "mapping.json").read_text(encoding="utf-8"))
    metrics = json.loads((run_dir / "metrics.json").read_text(encoding="utf-8"))

    jpath = Path(args.judgments).resolve() if args.judgments else (run_dir / "judgments.json")
    judgments = {}
    if jpath.exists():
        raw_j = json.loads(jpath.read_text(encoding="utf-8"))
        for item in raw_j.get("judgments", []):
            judgments[item["case_id"]] = item

    print(f"# Eval Summary: {run_dir.name}\n")
    print("## 1. Automated checks (check.py & length)\n")
    print("| Case | Mode | Input (chars / check.py) | Baseline (chars / check.py) | Treatment (chars / check.py) |")
    print("| --- | --- | ---: | ---: | ---: |")
    for cid, m in metrics["cases"].items():
        ic, im = m["input"]["chars"], m["input"]["check"]["matches"]
        bc, bm = m["baseline"]["chars"], m["baseline"]["check"]["matches"]
        tc, tm = m["treatment"]["chars"], m["treatment"]["check"]["matches"]
        print(f"| {cid} | {m['mode']} | {ic} / {im} | {bc} / {bm} | {tc} / {tm} |")

    if not judgments:
        print("\n(No judgments.json found yet. Complete review.html and save judgments.json to unblind.)")
        return

    print("\n## 2. Human blind A/B results\n")
    wins = {"treatment": 0, "baseline": 0, "tie": 0, "both_bad": 0, "unjudged": 0}
    print("| Case | Winner (unblinded) | Picked | Remaining tells | Side effects |")
    print("| --- | --- | --- | --- | --- |")
    for cid in metrics["cases"]:
        j = judgments.get(cid, {})
        pick = j.get("winner", "")
        cmap = mapping["cases"][cid]
        if pick in ("A", "B"):
            resolved = cmap[pick]
        elif pick in ("tie", "both_bad"):
            resolved = pick
        else:
            resolved = "unjudged"
        wins[resolved] = wins.get(resolved, 0) + 1
        rem = (j.get("remaining_tells") or "").replace("\n", " ").replace("|", "/")
        se = (j.get("side_effects") or "").replace("\n", " ").replace("|", "/")
        print(f"| {cid} | **{resolved}** | {pick or '-'} | {rem} | {se} |")

    print(
        f"\nTotals: Treatment={wins['treatment']}, Baseline={wins['baseline']}, "
        f"Tie={wins['tie']}, Both bad={wins['both_bad']}, Unjudged={wins['unjudged']}"
    )


if __name__ == "__main__":
    main()
