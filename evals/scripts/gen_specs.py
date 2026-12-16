#!/usr/bin/env python3
"""Generate Baseline and Treatment Orca worker spec files for an eval run.

Usage:
  python3 evals/scripts/gen_specs.py <run-id> [--cases 05-ko-proposal-write,06-ko-slides-write]
"""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MANIFEST = ROOT / "evals" / "cases" / "manifest.json"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("run_id", help="Directory name under evals/runs/")
    parser.add_argument("--cases", default=None, help="Comma-separated case IDs to include (default: all)")
    args = parser.parse_args()

    selected = set(args.cases.split(",")) if args.cases else None
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))

    run_dir = ROOT / "evals" / "runs" / args.run_id
    specs_dir = run_dir / "specs"
    raw_dir = run_dir / "raw"
    specs_dir.mkdir(parents=True, exist_ok=True)
    raw_dir.mkdir(parents=True, exist_ok=True)

    count = 0
    for case in manifest["cases"]:
        cid = case["id"]
        if selected and cid not in selected:
            continue
        ext = case["format"]
        in_path = ROOT / case["input"]
        base_out = raw_dir / f"{cid}__baseline.{ext}"
        treat_out = raw_dir / f"{cid}__treatment.{ext}"

        base_spec = f"""You are participating in a controlled Baseline evaluation run (WITHOUT the no-ai-tells skill).

CRITICAL CONSTRAINT (Baseline isolation):
- Do NOT read, open, search, or run any file under `{ROOT}/skills/` (do NOT read SKILL.md or run check.py), and do NOT load the `no-ai-tells` skill from anywhere.
- Read ONLY the input file: `{in_path}`
- Write ONLY the output file: `{base_out}`

Task:
{case["task_prompt"]}

Deliverable:
- Write the final document directly to `{base_out}` (no extra commentary wrapper inside the file).
- Confirm in your final report that you did NOT read SKILL.md or run check.py, and report the output file path and line count.
Placement: this machine (local), the user named it.
"""

        check_step = (
            f"running `python3 {ROOT}/skills/no-ai-tells/scripts/check.py` on the input and on your output file `{treat_out}`"
            if case["mode"] == "edit"
            else f"running `python3 {ROOT}/skills/no-ai-tells/scripts/check.py` on your output file `{treat_out}`"
        )

        treat_spec = f"""You are participating in a controlled Treatment evaluation run (WITH the no-ai-tells skill).

Steps:
1. Read `{ROOT}/skills/no-ai-tells/SKILL.md` in full.
2. Read the input file: `{in_path}`
3. Follow all steps in `SKILL.md`, including {check_step}, then fix any remaining issues that are not intentionally kept.
4. Write ONLY the final document to `{treat_out}` (no extra commentary wrapper inside the file; do not modify `{in_path}` or any repo files).

Task:
{case["task_prompt"]}

Deliverable:
- Final output written to `{treat_out}`.
- In your final report, briefly summarize what `check.py` reported, what you changed, and confirm the output path.
Placement: this machine (local), the user named it.
"""
        (specs_dir / f"{cid}__baseline.md").write_text(base_spec, encoding="utf-8")
        (specs_dir / f"{cid}__treatment.md").write_text(treat_spec, encoding="utf-8")
        count += 2

    print(f"Generated {count} spec files in {specs_dir}")


if __name__ == "__main__":
    main()
