"""B0: expected accuracy of a uniform random guess (exact expectation, no sampling).

Each question is answered correctly with probability 1/k, k = number of options. The expectation is aggregated
with the same rules as the other systems: per-subtask mean, balanced accuracy on discrimination (mean of the
normal and defective groups), mean of the 7 subtasks; and MMAD's official per-dataset version.

Usage: PYTHONPATH=src .venv/bin/python scripts/random_baseline.py [--out results/compare/<dir>/b0.json]
"""
from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path

from inspector.config.settings import get_settings
from inspector.schemas.mmad import SubTask, load_mmad


def expected_mean(samples) -> tuple[float, dict]:
    per = defaultdict(list)  # subtask -> [(p, is_defective)]
    for s in samples:
        for q in s.questions:
            per[q.subtask].append((1 / len(q.options), s.is_defective))
    acc = {}
    for st, v in per.items():
        if st == SubTask.ANOMALY_DISCRIMINATION:
            groups = [[p for p, d in v if d == flag] for flag in (False, True)]
            acc[st.value] = sum(sum(g) / len(g) for g in groups if g) / sum(1 for g in groups if g)
        else:
            acc[st.value] = sum(p for p, _ in v) / len(v)
    return sum(acc.values()) / len(acc), acc


def official(samples) -> float:
    by_ds = defaultdict(list)
    for s in samples:
        by_ds["MVTec-AD" if s.source in ("DS-MVTec", "MVTec-AD") else s.source].append(s)
    return sum(expected_mean(v)[0] for v in by_ds.values()) / len(by_ds)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path)
    args = ap.parse_args()
    by_id = {s.image_id: s for s in load_mmad(get_settings().mmad_json)}
    out = {}
    for name, f in [("dev", "data/splits/dev_ids.json"), ("test_sample2000", "data/splits/test_sample2000_ids.json")]:
        ids = json.load(open(f))
        ids = ids if isinstance(ids, list) else ids.get("ids", ids)
        samples = [by_id[i] for i in ids]
        m, acc = expected_mean(samples)
        out[name] = {"images": len(samples), "questions": sum(len(s.questions) for s in samples),
                     "mean": round(100 * m, 1), "official": round(100 * official(samples), 1),
                     "per_subtask": {k: round(100 * v, 1) for k, v in acc.items()}}
    print(json.dumps(out, indent=1))
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
