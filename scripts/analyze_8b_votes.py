"""8B dev analysis from the tier votes.csv of Maxime's Colab run, paired with the 4B dev states.

Usage: python scripts/analyze_8b_votes.py <votes.csv> <out.json>  (needs outputs/reagg/dev_frozen/ for the 4B rows).
"""
import csv, json, sys, glob, os
sys.path.insert(0, "src")
from inspector.utils.metrics import per_subtask_accuracy, mean_accuracy, fpr_and_miss, mcnemar_exact, bootstrap_ci
from inspector.schemas.mmad import SubTask
votes = sys.argv[1]
R = list(csv.DictReader(open(votes)))
truth = {r["question_id"]: r["truth"] for r in R}
def rows(col):
    return [{"image_id": r["image_id"], "question_id": r["question_id"], "subtask": SubTask(r["subtask"]),
             "correct": r[col] == r["truth"], "is_defective": r["is_defective"] == "True", "source": r["source"]} for r in R]
def rows4b(d):
    out = []
    meta = {r["question_id"]: r for r in R}
    for f in glob.glob(os.path.join(d, "*.json")):
        st = json.load(open(f))
        for qid, fa in st["final_answers"].items():
            if qid not in meta: continue
            m = meta[qid]
            out.append({"image_id": m["image_id"], "question_id": qid, "subtask": SubTask(m["subtask"]),
                        "correct": fa.get("selected_option") == m["truth"], "is_defective": m["is_defective"] == "True", "source": m["source"]})
    return out
systems = {
  "S_8B": rows("final"),
  "B1_8B (Qwen-8B+expert, before verifier)": rows("reader_a_first"),
  "B2_8B (InternVL-8B+expert, before verifier)": rows("reader_b_first"),
  "ReaderA_8B after reopen": rows("reader_a"),
  "ReaderB_8B after reopen": rows("reader_b"),
  "S_4B (frozen)": rows4b("outputs/reagg/dev_frozen/post/S/7_aggregator"),
  "B1_4B": rows4b("outputs/reagg/dev_frozen/pre/B1_qwen/7_aggregator"),
}
res = {}
for k, rs in systems.items():
    acc = per_subtask_accuracy(rs); m = mean_accuracy(rs); ci = bootstrap_ci(rs)
    disc = [r for r in rs if r["subtask"] == SubTask.ANOMALY_DISCRIMINATION]; fpr, miss = fpr_and_miss(disc)
    res[k] = dict(n=len(rs), mean=round(100*m,1), ci=[round(100*ci[0],1), round(100*ci[1],1)], fpr=round(100*fpr,1), miss=round(100*miss,1),
                  per_subtask={s.value: round(100*v,1) for s, v in acc.items()})
    print(f"{k:45s} n={len(rs)} mean={100*m:.1f} [{100*ci[0]:.1f},{100*ci[1]:.1f}] FPR={100*fpr:.1f} miss={100*miss:.1f}")
    print("   ", {s.value[:12]: round(100*v,1) for s, v in acc.items()})
pairs = [("S_8B","B1_8B (Qwen-8B+expert, before verifier)"), ("S_8B","ReaderA_8B after reopen"), ("S_8B","B2_8B (InternVL-8B+expert, before verifier)"),
         ("S_8B","S_4B (frozen)"), ("B1_8B (Qwen-8B+expert, before verifier)","B1_4B")]
res["pairs"] = {}
for a, b in pairs:
    ao, bo, p = mcnemar_exact(systems[a], systems[b])
    res["pairs"][f"{a} vs {b}"] = dict(a_only=ao, b_only=bo, p=p)
    print(f"{a} vs {b}: only_a={ao} only_b={bo} p={p:.3g}")
ra = {r["question_id"]: r for r in R}
ca = {r["question_id"] for r in R if r["reader_a"] == r["truth"]}; cb = {r["question_id"] for r in R if r["reader_b"] == r["truth"]}
orc = len(ca | cb) / len(R); print("oracle A|B (question-level, not balanced):", round(100*orc,1))
dis = [r for r in R if r["judge"]]; print("judge answered", len(dis), "correct", sum(r["judge"] == r["truth"] for r in dis))
json.dump(res, open(sys.argv[2], "w"), indent=1)
