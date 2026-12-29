#!/usr/bin/env python3
"""Aggregate eval run outputs, run automated checks, and build a blind A/B review HTML.

Usage:
  python3 evals/scripts/prepare_review.py evals/runs/<run-id> [--seed 42]
"""
from __future__ import annotations  # for set[str] and list[dict] on Python 3.8

import argparse
import html
import json
import os
import random
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CHECK_PY = ROOT / "skills" / "no-ai-tells" / "scripts" / "check.py"
MANIFEST = ROOT / "evals" / "cases" / "manifest.json"


def run_check(path: Path) -> dict:
    proc = subprocess.run(
        [sys.executable, str(CHECK_PY), str(path)],
        capture_output=True,
        text=True,
        check=False,
    )
    out = proc.stdout.strip()
    m = re.search(r"(?m)^(\d+) matches$", out)
    if m:
        matches = int(m.group(1))
    elif "No matches" in out:
        matches = 0
    else:
        matches = -1
    lines = [
        ln for ln in out.splitlines()
        if ln and not ln.startswith("Read for what a script can't catch:")
        and not re.match(r"^\d+ matches$|^No matches$", ln)
    ]
    return {"matches": matches, "details": lines}


def extract_numbers(text: str) -> set[str]:
    return set(re.findall(r"\b\d+(?:\.\d+)?%?", text))


def text_stats(path: Path, is_html: bool) -> dict:
    raw = path.read_text(encoding="utf-8", errors="replace")
    visible = raw
    if is_html:
        visible = re.sub(r"(?is)<(style|script)\b.*?</\1>", "", visible)
        visible = re.sub(r"(?s)<!--.*?-->", "", visible)
        visible = re.sub(r"<[^>]+>", " ", visible)
        visible = html.unescape(visible)
    visible_compact = re.sub(r"\s+", " ", visible).strip()
    return {
        "chars": len(visible_compact),
        "words": len(visible_compact.split()),
        "lines": len([ln for ln in raw.splitlines() if ln.strip()]),
        "numbers": sorted(extract_numbers(visible_compact)),
    }


def build_html(run_id: str, review_items: list[dict]) -> str:
    data_json = json.dumps(review_items, ensure_ascii=False).replace("</", "<\\/")
    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>no-ai-tells Blind A/B Review — {html.escape(run_id)}</title>
  <style>
    :root {{
      --bg: #f8fafc;
      --surface: #ffffff;
      --border: #e2e8f0;
      --text: #0f172a;
      --muted: #475569;
      --accent: #2563eb;
      --accent-soft: #eff6ff;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      font-family: -apple-system, BlinkMacSystemFont, "Pretendard", "Noto Sans KR", sans-serif;
      background: var(--bg);
      color: var(--text);
      line-height: 1.55;
    }}
    header {{
      position: sticky;
      top: 0;
      z-index: 20;
      background: var(--surface);
      border-bottom: 1px solid var(--border);
      padding: 14px 24px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 16px;
      flex-wrap: wrap;
    }}
    header h1 {{ margin: 0; font-size: 18px; }}
    header .meta {{ font-size: 13px; color: var(--muted); }}
    .actions {{ display: flex; gap: 10px; align-items: center; }}
    button {{
      cursor: pointer;
      border: 1px solid var(--border);
      background: var(--surface);
      color: var(--text);
      padding: 8px 14px;
      border-radius: 6px;
      font-size: 13px;
      font-weight: 600;
    }}
    button.primary {{
      background: var(--accent);
      border-color: var(--accent);
      color: #fff;
    }}
    main {{
      max-width: 1440px;
      margin: 24px auto 80px;
      padding: 0 20px;
      display: flex;
      flex-direction: column;
      gap: 28px;
    }}
    .case-card {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 20px;
    }}
    .case-head {{
      display: flex;
      justify-content: space-between;
      align-items: baseline;
      gap: 12px;
      flex-wrap: wrap;
      margin-bottom: 12px;
      padding-bottom: 10px;
      border-bottom: 1px solid var(--border);
    }}
    .case-head h2 {{ margin: 0; font-size: 17px; }}
    .badge {{
      display: inline-block;
      font-size: 12px;
      padding: 2px 8px;
      border-radius: 999px;
      background: #f1f5f9;
      color: var(--muted);
      margin-left: 6px;
    }}
    details.source-box {{
      margin-bottom: 16px;
      border: 1px solid var(--border);
      border-radius: 8px;
      background: #f8fafc;
      padding: 10px 14px;
    }}
    details.source-box summary {{
      cursor: pointer;
      font-size: 13px;
      font-weight: 600;
      color: var(--muted);
    }}
    .compare-grid {{
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 16px;
    }}
    @media (max-width: 960px) {{
      .compare-grid {{ grid-template-columns: 1fr; }}
    }}
    .pane {{
      border: 1px solid var(--border);
      border-radius: 8px;
      overflow: hidden;
      display: flex;
      flex-direction: column;
      background: #fff;
    }}
    .pane-head {{
      padding: 10px 14px;
      background: #f1f5f9;
      border-bottom: 1px solid var(--border);
      display: flex;
      justify-content: space-between;
      align-items: center;
      font-size: 14px;
      font-weight: 700;
    }}
    .pane-body {{
      padding: 16px;
      overflow-x: auto;
      max-height: 620px;
      overflow-y: auto;
    }}
    pre.doc-text {{
      margin: 0;
      white-space: pre-wrap;
      word-break: break-word;
      font-family: inherit;
      font-size: 14px;
      line-height: 1.65;
    }}
    pre.code-text {{
      margin: 0;
      white-space: pre-wrap;
      word-break: break-word;
      font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
      font-size: 12px;
      line-height: 1.5;
    }}
    .iframe-wrap {{
      width: 100%;
      height: 580px;
      border: none;
      background: #fff;
    }}
    .judge-box {{
      margin-top: 16px;
      padding-top: 14px;
      border-top: 1px solid var(--border);
      display: flex;
      flex-direction: column;
      gap: 12px;
    }}
    .radio-row {{
      display: flex;
      gap: 10px;
      flex-wrap: wrap;
      align-items: center;
    }}
    .radio-pill {{
      display: inline-flex;
      align-items: center;
      gap: 6px;
      padding: 7px 12px;
      border: 1px solid var(--border);
      border-radius: 6px;
      cursor: pointer;
      font-size: 13px;
      background: #fff;
    }}
    .radio-pill:has(input:checked) {{
      border-color: var(--accent);
      background: var(--accent-soft);
      color: var(--accent);
      font-weight: 600;
    }}
    .notes-grid {{
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 12px;
    }}
    @media (max-width: 960px) {{
      .notes-grid {{ grid-template-columns: 1fr; }}
    }}
    textarea {{
      width: 100%;
      min-height: 58px;
      padding: 8px 10px;
      border: 1px solid var(--border);
      border-radius: 6px;
      font-family: inherit;
      font-size: 13px;
      resize: vertical;
    }}
    .field-label {{
      display: block;
      font-size: 12px;
      color: var(--muted);
      margin-bottom: 4px;
    }}
    .status-toast {{
      font-size: 13px;
      color: #15803d;
      font-weight: 600;
    }}
  </style>
</head>
<body>
  <header>
    <div>
      <h1>no-ai-tells 블라인드 A/B 리뷰</h1>
      <div class="meta">Run: {html.escape(run_id)} · A와 B의 순서는 케이스마다 무작위로 섞여 있습니다.</div>
    </div>
    <div class="actions">
      <span id="progress" class="meta">0 / 0 완료</span>
      <button id="copyBtn" type="button">JSON 복사</button>
      <button id="downloadBtn" class="primary" type="button">judgments.json 저장</button>
      <span id="toast" class="status-toast"></span>
    </div>
  </header>

  <main id="app"></main>

  <script>
    const RUN_ID = {json.dumps(run_id)};
    const ITEMS = {data_json};
    const STORAGE_KEY = "no-ai-tells-review-" + RUN_ID;

    const state = JSON.parse(localStorage.getItem(STORAGE_KEY) || "{{}}");

    function saveState() {{
      localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
      updateProgress();
    }}

    function updateProgress() {{
      const done = ITEMS.filter(it => state[it.id] && state[it.id].winner).length;
      document.getElementById("progress").textContent = `${{done}} / ${{ITEMS.length}} 완료`;
    }}

    function buildPayload() {{
      return {{
        run_id: RUN_ID,
        judged_at: new Date().toISOString(),
        judgments: ITEMS.map(it => ({{
          case_id: it.id,
          winner: (state[it.id] && state[it.id].winner) || "",
          remaining_tells: (state[it.id] && state[it.id].remaining_tells) || "",
          side_effects: (state[it.id] && state[it.id].side_effects) || ""
        }}))
      }};
    }}

    function renderPane(content, format, label, idx) {{
      const pane = document.createElement("div");
      pane.className = "pane";

      const head = document.createElement("div");
      head.className = "pane-head";
      head.innerHTML = `<span>버전 ${{label}}</span>`;

      const body = document.createElement("div");
      body.className = "pane-body";

      if (format === "html") {{
        const toggleBtn = document.createElement("button");
        toggleBtn.type = "button";
        toggleBtn.textContent = "소스 보기";
        let showingSource = false;

        const iframe = document.createElement("iframe");
        iframe.className = "iframe-wrap";
        iframe.setAttribute("sandbox", "allow-same-origin");
        iframe.srcdoc = content;

        const pre = document.createElement("pre");
        pre.className = "code-text";
        pre.textContent = content;
        pre.style.display = "none";

        toggleBtn.addEventListener("click", () => {{
          showingSource = !showingSource;
          iframe.style.display = showingSource ? "none" : "block";
          pre.style.display = showingSource ? "block" : "none";
          toggleBtn.textContent = showingSource ? "렌더링 보기" : "소스 보기";
        }});
        head.appendChild(toggleBtn);
        body.style.padding = "0";
        body.appendChild(iframe);
        body.appendChild(pre);
      }} else {{
        const pre = document.createElement("pre");
        pre.className = "doc-text";
        pre.textContent = content;
        body.appendChild(pre);
      }}

      pane.appendChild(head);
      pane.appendChild(body);
      return pane;
    }}

    const app = document.getElementById("app");
    ITEMS.forEach((it, idx) => {{
      const saved = state[it.id] || {{}};
      const card = document.createElement("section");
      card.className = "case-card";

      const head = document.createElement("div");
      head.className = "case-head";
      head.innerHTML = `
        <div>
          <h2>${{idx + 1}}. ${{it.title}}
            <span class="badge">${{it.mode === "edit" ? "수정 모드" : "작성 모드"}}</span>
            <span class="badge">${{it.format.toUpperCase()}}</span>
          </h2>
          <div class="meta" style="margin-top:4px;">관찰 포인트: ${{it.focus}}</div>
        </div>
      `;
      card.appendChild(head);

      const srcDetails = document.createElement("details");
      srcDetails.className = "source-box";
      srcDetails.innerHTML = `<summary>원본 입력 / 과제 지시 보기</summary>`;
      if (it.input_format === "html") {{
        const iframe = document.createElement("iframe");
        iframe.className = "iframe-wrap";
        iframe.style.height = "420px";
        iframe.style.marginTop = "10px";
        iframe.setAttribute("sandbox", "allow-same-origin");
        iframe.srcdoc = it.input_text;
        srcDetails.appendChild(iframe);
      }} else {{
        const pre = document.createElement("pre");
        pre.className = "doc-text";
        pre.style.marginTop = "10px";
        pre.textContent = it.input_text;
        srcDetails.appendChild(pre);
      }}
      card.appendChild(srcDetails);

      const grid = document.createElement("div");
      grid.className = "compare-grid";
      grid.appendChild(renderPane(it.A, it.format, "A", idx));
      grid.appendChild(renderPane(it.B, it.format, "B", idx));
      card.appendChild(grid);

      const judge = document.createElement("div");
      judge.className = "judge-box";

      const radioRow = document.createElement("div");
      radioRow.className = "radio-row";
      const opts = [
        ["A", "A가 더 사람이 쓴 것 같음"],
        ["B", "B가 더 사람이 쓴 것 같음"],
        ["tie", "비슷함"],
        ["both_bad", "둘 다 아쉬움"]
      ];
      opts.forEach(([val, text]) => {{
        const label = document.createElement("label");
        label.className = "radio-pill";
        const inp = document.createElement("input");
        inp.type = "radio";
        inp.name = "winner-" + it.id;
        inp.value = val;
        if (saved.winner === val) inp.checked = true;
        inp.addEventListener("change", () => {{
          state[it.id] = state[it.id] || {{}};
          state[it.id].winner = val;
          saveState();
        }});
        label.appendChild(inp);
        label.appendChild(document.createTextNode(text));
        radioRow.appendChild(label);
      }});
      judge.appendChild(radioRow);

      const notes = document.createElement("div");
      notes.className = "notes-grid";
      notes.innerHTML = `
        <div>
          <label class="field-label">여전히 거슬리는 AI 패턴 (예: "A: 부정 대조 남음, B: 번역투")</label>
          <textarea data-field="remaining_tells"></textarea>
        </div>
        <div>
          <label class="field-label">고치다가 생긴 부작용 (예: "사실 누락, 과한 구어체, 어색한 문장")</label>
          <textarea data-field="side_effects"></textarea>
        </div>
      `;
      notes.querySelectorAll("textarea").forEach(ta => {{
        const field = ta.dataset.field;
        ta.value = saved[field] || "";
        ta.addEventListener("input", () => {{
          state[it.id] = state[it.id] || {{}};
          state[it.id][field] = ta.value;
          saveState();
        }});
      }});
      judge.appendChild(notes);

      card.appendChild(judge);
      app.appendChild(card);
    }});

    updateProgress();

    function flash(msg) {{
      const el = document.getElementById("toast");
      el.textContent = msg;
      setTimeout(() => {{ el.textContent = ""; }}, 3000);
    }}

    document.getElementById("copyBtn").addEventListener("click", async () => {{
      await navigator.clipboard.writeText(JSON.stringify(buildPayload(), null, 2));
      flash("클립보드에 복사됨");
    }});

    document.getElementById("downloadBtn").addEventListener("click", () => {{
      const blob = new Blob([JSON.stringify(buildPayload(), null, 2)], {{ type: "application/json" }});
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = "judgments.json";
      a.click();
      URL.revokeObjectURL(url);
      flash("judgments.json 다운로드됨");
    }});
  </script>
</body>
</html>
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("run_dir", help="Path to evals/runs/<run-id>")
    parser.add_argument("--seed", type=int, default=None, help="Optional RNG seed for A/B shuffle")
    args = parser.parse_args()

    run_dir = Path(args.run_dir).resolve()
    raw_dir = run_dir / "raw"
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))

    rng = random.Random(args.seed)
    mapping = {"run_id": run_dir.name, "seed": args.seed, "cases": {}}
    # Keep the A/B order of an earlier run. Judgments already made (in the browser or judgments.json) refer to it.
    mapping_path = run_dir / "mapping.json"
    earlier = {}
    if mapping_path.exists():
        earlier = json.loads(mapping_path.read_text(encoding="utf-8"))["cases"]
        mapping["cases"].update(earlier)
        print(f"Keeping the A/B order in {mapping_path} (delete it and the old judgments to reshuffle)")
    metrics = {"run_id": run_dir.name, "cases": {}}
    review_items = []

    for case in manifest["cases"]:
        cid = case["id"]
        ext = case["format"]
        is_html = ext == "html"
        input_path = ROOT / case["input"]
        input_is_html = input_path.suffix.lower() in (".html", ".htm")
        base_path = raw_dir / f"{cid}__baseline.{ext}"
        treat_path = raw_dir / f"{cid}__treatment.{ext}"

        if not base_path.exists() or not treat_path.exists():
            print(f"[skip] missing outputs for {cid}: {base_path.exists()=} {treat_path.exists()=}", file=sys.stderr)
            continue

        in_stats = text_stats(input_path, input_is_html)
        base_stats = text_stats(base_path, is_html)
        treat_stats = text_stats(treat_path, is_html)

        in_nums = set(in_stats["numbers"])
        base_nums = set(base_stats["numbers"])
        treat_nums = set(treat_stats["numbers"])

        metrics["cases"][cid] = {
            "title": case["title"],
            "mode": case["mode"],
            "input": {
                "chars": in_stats["chars"],
                "check": run_check(input_path),
            },
            "baseline": {
                "chars": base_stats["chars"],
                "check": run_check(base_path),
                "missing_numbers": sorted(in_nums - base_nums),
                "added_numbers": sorted(base_nums - in_nums),
            },
            "treatment": {
                "chars": treat_stats["chars"],
                "check": run_check(treat_path),
                "missing_numbers": sorted(in_nums - treat_nums),
                "added_numbers": sorted(treat_nums - in_nums),
            },
        }

        base_text = base_path.read_text(encoding="utf-8", errors="replace")
        treat_text = treat_path.read_text(encoding="utf-8", errors="replace")
        input_text = input_path.read_text(encoding="utf-8", errors="replace")

        baseline_first = rng.random() < 0.5
        if cid in earlier:
            baseline_first = earlier[cid]["A"] == "baseline"
        if baseline_first:
            mapping["cases"][cid] = {"A": "baseline", "B": "treatment"}
            a_text, b_text = base_text, treat_text
        else:
            mapping["cases"][cid] = {"A": "treatment", "B": "baseline"}
            a_text, b_text = treat_text, base_text

        review_items.append({
            "id": cid,
            "title": case["title"],
            "mode": case["mode"],
            "format": ext,
            "input_format": "html" if input_is_html else "md",
            "focus": case["focus"],
            "input_text": input_text,
            "A": a_text,
            "B": b_text,
        })

    mapping_path.write_text(json.dumps(mapping, ensure_ascii=False, indent=2), encoding="utf-8")
    (run_dir / "metrics.json").write_text(json.dumps(metrics, ensure_ascii=False, indent=2), encoding="utf-8")
    review_path = run_dir / "review.html"
    review_path.write_text(build_html(run_dir.name, review_items), encoding="utf-8")
    print(f"Prepared {len(review_items)} cases")
    print(f"Metrics: {run_dir / 'metrics.json'}")
    print(f"Review:  {review_path}")


if __name__ == "__main__":
    main()
