%%writefile /content/baselines8b.py
# Reference systems B0-B4 on the dev images of the tiered 8B run, tier by tier (same images as its tiers).
# Usage: python baselines8b.py <full_run_dir>   Resumable: finished images are read from the cache.
import json, shutil, sys
from pathlib import Path

from inspector.config.settings import get_settings
from inspector.orchestrator.graph import build_steps
from inspector.orchestrator.pass_runner import PassRunner
from inspector.schemas.mmad import SubTask, load_mmad
from inspector.schemas.state import InspectionState
from inspector.utils import metrics
from inspector.utils.splits import make_split, tier_order
from inspector.utils.telemetry import Telemetry


def main(src, mock=False, tier=50):       # tier must equal the TIER of the full run
    s, src = get_settings(), Path(src)
    dev, _ = make_split(load_mmad(s.mmad_json), s.dev_fraction, s.seed)
    ordered = tier_order(dev, tier, s.seed)
    name = lambda x: x.image_id.replace("/", "__") + ".json"
    stops = [min(k, len(ordered)) for k in range(tier, len(ordered) + tier, tier)]
    stops = [k for k in stops if all((src / "7_aggregator" / name(x)).exists() for x in ordered[:k])]
    if not stops:
        raise SystemExit(f"Aucun palier complet de S dans {src}.")
    out = src.parent / "baselines_8B"
    (out / "tiers").mkdir(parents=True, exist_ok=True)

    def report(label, rows):
        res = {"mean": metrics.mean_accuracy(rows), "ci95": list(metrics.bootstrap_ci(rows)),
               "per_subtask": {k.value: v for k, v in metrics.per_subtask_accuracy(rows).items()},
               "mcnemar_p_vs_S": None if rows is S_rows else metrics.mcnemar_exact(S_rows, rows)[2]}
        results[label] = res
        p = res["mcnemar_p_vs_S"]
        print(f"=== BASELINE {label:32s} {res['mean']:6.1%}  IC95 [{res['ci95'][0]:.1%}, {res['ci95'][1]:.1%}]"
              + ("" if p is None else f"  McNemar vs S p={p:.3g}") + f"  n={n}", flush=True)
        text = json.dumps(results, indent=2)
        (out / "tiers" / f"tier_{n:04d}.json").write_text(text, encoding="utf-8")
        (out / "summary.json").write_text(text, encoding="utf-8")

    single = {"expert_weight_discrimination": 0.0, "expert_weight_by_source": {}, "judge_mode": "off"}
    systems = [  # label, cached passes reused from the full run, passes of this system, settings
        ("B1 Qwen + expert", ["1_expert", "2_reader_a"], "expert,reader_a", {"aggregate_readers": ["reader_a"]}),
        ("B2 InternVL + expert", ["1_expert", "2_reader_a", "3_reader_b"], "expert,reader_a,reader_b",
         {"aggregate_readers": ["reader_b"]}),
        ("B4 vote A+B sans verif ni juge", ["1_expert", "2_reader_a", "3_reader_b"], "expert,reader_a,reader_b",
         {"aggregate_readers": ["reader_a", "reader_b"]}),
        ("B3 Qwen x3 (meme budget)", ["1_expert"], "expert,reader_a",
         {"aggregate_readers": ["reader_a"], "reader_samples": 3, "reader_temperature": 0.7}),
        ("B1 Qwen seul sans expert", ["1_expert"], "expert,reader_a",
         {"aggregate_readers": ["reader_a"], "reader_hint": "none"}),
    ]
    done = {label: [] for label, *_ in systems}
    S_states = []
    for n in stops:
        chosen = ordered[:n]
        new = chosen[len(S_states):]
        S_states += [InspectionState.model_validate_json((src / "7_aggregator" / name(x)).read_text(encoding="utf-8"))
                     for x in new]
        S_rows, results = metrics.build_rows(chosen, S_states), {}
        report("S pipeline complet", S_rows)
        # B0: expected accuracy of a uniform random choice (balanced accuracy of a random yes/no is 50 %)
        per = {}
        for x in chosen:
            for q in x.questions:
                per.setdefault(q.subtask, []).append(1 / len(q.options))
        b0 = {k.value: 0.5 if k == SubTask.ANOMALY_DISCRIMINATION else sum(v) / len(v) for k, v in per.items()}
        results["B0 hasard (esperance)"] = {"mean": sum(b0.values()) / len(b0), "per_subtask": b0}
        print(f"=== BASELINE {'B0 hasard (esperance)':32s} {sum(b0.values()) / len(b0):6.1%}  n={n}", flush=True)
        for k, (label, cached, steps, update) in enumerate(systems):
            run_dir = out / f"sys{k}"
            for step in cached:
                (run_dir / step).mkdir(parents=True, exist_ok=True)
                for x in new:
                    if not (run_dir / step / name(x)).exists():
                        shutil.copy(src / step / name(x), run_dir / step / name(x))
            cfg = s.model_copy(update={**single, **update})
            wanted = set(steps.split(",")) | {"aggregator"}
            passes = [st for st in build_steps(cfg, run_dir, mock=mock) if st.name.split("_", 1)[1] in wanted]
            states = [InspectionState.from_sample(x, str(s.mmad_root)) for x in new]
            done[label] += PassRunner(run_dir, Telemetry(run_dir / "telemetry.jsonl", run=label)).run(passes, states)
            report(label, metrics.build_rows(chosen, done[label]))
        print(f"=== BASELINES TIER {n}/{len(ordered)} saved ===", flush=True)
    print("Tout est sauvegarde dans", out)
    return results


if __name__ == "__main__":
    main(*sys.argv[1:])
