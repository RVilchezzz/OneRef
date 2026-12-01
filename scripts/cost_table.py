"""Cost of each system from the telemetry: model calls, tokens and wall-clock, per pass and per system.

    python scripts/cost_table.py --run S=outputs/test_S --run B3_k3=outputs/test_B3_k3 \
        --questions 9490 --out results/test/frozen_2026-11-19/cost

B1 and B2 are re-aggregations of S's cache, so their cost is the part of S they use (expert + one reader).
One "call" = one request to an MLLM/LLM (one question for the readers, one image for the verifier).
Wall-clock = pass_start → pass_end, on the machine that ran it (here an RTX 5060 8 GB, Ollama, 4-bit models).
"""
from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path

# Which passes each system pays for, when it is derived from a run's cache.
DERIVED = {
    "B1_qwen": ("S", ["1_expert", "2_reader_a"]),
    "B2_internvl": ("S", ["1_expert", "3_reader_b"]),
    "S_nojudge": ("S", ["1_expert", "2_reader_a", "3_reader_b", "4_critic", "5_reader_a_reopen", "6_reader_b_reopen"]),
}
AGENT_STEP = {"visual_expert": "1_expert", "reader_a": "2_reader_a", "reader_b": "3_reader_b", "critic": "4_critic",
              "reader_a_reopen": "5_reader_a_reopen", "reader_b_reopen": "6_reader_b_reopen", "judge": "6b_judge",
              "aggregator": "7_aggregator"}
LLM_AGENTS = {"reader_a", "reader_b", "critic", "reader_a_reopen", "reader_b_reopen", "judge"}


def _num(x) -> int:
    try:
        return int(x or 0)
    except (TypeError, ValueError):
        return 0


def read_run(run_dir: Path) -> dict[str, dict]:
    steps: dict[str, dict] = defaultdict(lambda: {"images": 0, "calls": 0, "tok_in": 0, "tok_out": 0, "hours": 0.0})
    start: dict[str, float] = {}
    for line in (run_dir / "telemetry.jsonl").open(encoding="utf-8"):
        d = json.loads(line)
        ev, step = d.get("event"), d.get("step")
        if ev == "pass_start":
            start[step] = d["ts"]
        elif ev == "pass_end" and step in start:
            steps[step]["hours"] += (d["ts"] - start.pop(step)) / 3600
        elif d.get("agent") in AGENT_STEP:
            a = d["agent"]; s = steps[AGENT_STEP[a]]
            s["images"] += 1
            if a not in LLM_AGENTS:
                continue
            calls = d.get("calls")
            if isinstance(calls, list):
                s["calls"] += len(calls)
                tin = sum(_num(c.get("tokens_in")) for c in calls); tout = sum(_num(c.get("tokens_out")) for c in calls)
            else:
                s["calls"] += 1; tin = tout = 0
            # Top-level counts, when present, are the totals of the image.
            s["tok_in"] += _num(d.get("tokens_in")) or tin
            s["tok_out"] += _num(d.get("tokens_out")) or tout
    return dict(steps)


def total(steps: dict[str, dict], only: list[str] | None = None) -> dict:
    t = {"calls": 0, "tok_in": 0, "tok_out": 0, "hours": 0.0}
    for name, s in steps.items():
        if only is None or name in only:
            for k in t:
                t[k] += s[k]
    return t


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", action="append", required=True, help="NAME=run_dir (S first)")
    ap.add_argument("--questions", type=int, required=True)
    ap.add_argument("--images", type=int, default=2000)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    runs = {k: read_run(Path(v)) for k, v in (r.split("=", 1) for r in a.run)}

    systems = {name: total(steps) for name, steps in runs.items()}
    for name, (src, only) in DERIVED.items():
        if src in runs:
            systems[name] = total(runs[src], only)
    # B3 reuses S's expert pass: count it, as S does.
    if "B3_k3" in runs and "S" in runs:
        b = systems["B3_k3"]; e = runs["S"].get("1_expert", {})
        b["hours"] += e.get("hours", 0.0)

    order = [n for n in ["B1_qwen", "B2_internvl", "B3_k3", "S_nojudge", "S"] if n in systems]
    q, n = a.questions, a.images
    lines = [f"# Cost per system ({n} images, {q} questions)", "",
             "| System | LLM calls | Calls / question | Tokens in (M) | Tokens out (k) | GPU hours | Seconds / image |",
             "|---|---|---|---|---|---|---|"]
    for s in order:
        t = systems[s]
        lines.append(f"| {s} | {t['calls']:,} | {t['calls']/q:.2f} | {t['tok_in']/1e6:.1f} | {t['tok_out']/1e3:.0f} | "
                     f"{t['hours']:.1f} | {t['hours']*3600/n:.1f} |")
    lines += ["", "Per pass:", "", "| Run | Pass | Images | Calls | Tokens in (M) | Tokens out (k) | Hours |",
              "|---|---|---|---|---|---|---|"]
    for r, steps in runs.items():
        for name in sorted(steps):
            s = steps[name]
            lines.append(f"| {r} | {name} | {s['images']} | {s['calls']:,} | {s['tok_in']/1e6:.2f} | "
                         f"{s['tok_out']/1e3:.0f} | {s['hours']:.2f} |")
    lines += ["", "B1, B2 and S_nojudge are parts of S's cache (expert + the passes they use). B3 includes S's expert "
              "pass, which it reuses. Hours are wall-clock on the machine that ran the pass."]
    a.out.mkdir(parents=True, exist_ok=True)
    (a.out / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (a.out / "summary.json").write_text(json.dumps({"systems": systems, "passes": runs}, indent=2), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
