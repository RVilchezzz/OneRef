"""Extra statistics for the article: paired image-level bootstrap CI of differences, oracle A|B,
judge vs always-trust-A, and MMAD official metric (re-implemented, checked on the 4B test)."""
import json, sys, csv, random, glob
from collections import defaultdict
from pathlib import Path
sys.path.insert(0, "src")
from inspector.config.settings import get_settings
from inspector.schemas.mmad import load_mmad, SubTask
from inspector.utils import metrics

BY_ID = {s.image_id: s for s in load_mmad(get_settings().mmad_json)}
QMETA = {q.id: (s, q) for s in BY_ID.values() for q in s.questions}

def rows_from_answers(ans):  # ans: {qid: letter or None}
    out = []
    for qid, a in ans.items():
        s, q = QMETA[qid]
        out.append({"image_id": s.image_id, "question_id": qid, "subtask": q.subtask, "correct": a == q.answer,
                    "is_defective": s.is_defective, "source": s.source, "pred": a})
    return out

def final_answers(d):
    out = {}
    for f in glob.glob(f"{d}/*.json"):
        st = json.load(open(f)); s = BY_ID[st["image_id"]]
        for q in s.questions:
            fa = st["final_answers"].get(q.id); out[q.id] = fa["selected_option"] if fa else None
    return out

def state_field(d, field):
    out = {}
    for f in glob.glob(f"{d}/*.json"):
        st = json.load(open(f))
        for qid, r in st[field].items(): out[qid] = r.get("selected_option") if r else None
    return out

def official(rows):
    """Per-dataset mean (DS-MVTec merged into MVTec-AD), invalid answers dropped, balanced discrimination."""
    by_ds = defaultdict(list)
    for r in rows:
        if r["pred"] is None: continue
        ds = "MVTec-AD" if r["source"] in ("DS-MVTec", "MVTec-AD") else r["source"]
        by_ds[ds].append(r)
    means = [metrics.mean_accuracy(v) for v in by_ds.values()]
    return sum(means) / len(means)

def paired_diff_ci(ra, rb, n=1000, seed=0):
    A = defaultdict(list); B = defaultdict(list)
    for r in ra: A[r["image_id"]].append(r)
    for r in rb: B[r["image_id"]].append(r)
    ids = sorted(A.keys() & B.keys()); rng = random.Random(seed); ds = []
    for _ in range(n):
        smp = [rng.choice(ids) for _ in ids]
        ds.append(metrics.mean_accuracy([r for i in smp for r in A[i]]) - metrics.mean_accuracy([r for i in smp for r in B[i]]))
    ds.sort(); point = metrics.mean_accuracy(ra) - metrics.mean_accuracy(rb)
    p_two = 2 * min(sum(d <= 0 for d in ds), sum(d >= 0 for d in ds)) / n
    return round(100*point, 2), round(100*ds[int(0.025*n)], 2), round(100*ds[int(0.975*n)-1], 2), min(1.0, p_two)

def oracle_and_judge(state_dir, final):
    a = state_field(state_dir, "reader_a_responses"); b = state_field(state_dir, "reader_b_responses")
    j = state_field(state_dir, "judge_answers")
    truth = {q: QMETA[q][1].answer for q in a}
    orc = sum(a[q] == truth[q] or b.get(q) == truth[q] for q in a) / len(a)
    js = [q for q in j if q in a]
    return dict(oracle_AB=round(100*orc, 1), judged=len(js), judge_correct=sum(j[q] == truth[q] for q in js),
                alwaysA_correct=sum(a[q] == truth[q] for q in js), alwaysB_correct=sum(b.get(q) == truth[q] for q in js),
                neither=sum(a[q] != truth[q] and b.get(q) != truth[q] for q in js))

T = sys.argv[1]; out = {}
# ---- 4B test
S = rows_from_answers(final_answers(f"{T}/reagg/post/S/7_aggregator"))
B1 = rows_from_answers(final_answers(f"{T}/reagg/pre/B1_qwen/7_aggregator"))
B3 = rows_from_answers(final_answers(f"{T}/b3/test_B3_k3/7_aggregator"))
out["test4B"] = {
  "mean": {k: round(100*metrics.mean_accuracy(v), 1) for k, v in dict(S=S, B1=B1, B3=B3).items()},
  "official": {k: round(100*official(v), 1) for k, v in dict(S=S, B1=B1, B3=B3).items()},
  "diff_S_B1": paired_diff_ci(S, B1), "diff_S_B3": paired_diff_ci(S, B3),
  **oracle_and_judge(f"{T}/test_S/test_S/6b_judge", S)}
# ---- 4B dev
dev = "outputs/dev_full_S_judge"
dS = rows_from_answers(final_answers("outputs/reagg/dev_frozen/post/S/7_aggregator"))
dB1 = rows_from_answers(final_answers("outputs/reagg/dev_frozen/pre/B1_qwen/7_aggregator"))
jd = sorted(glob.glob("outputs/*/6b_judge"))
out["dev4B"] = {"mean": {"S": round(100*metrics.mean_accuracy(dS), 1), "B1": round(100*metrics.mean_accuracy(dB1), 1)},
                "official": {"S": round(100*official(dS), 1), "B1": round(100*official(dB1), 1)},
                "diff_S_B1": paired_diff_ci(dS, dB1), "judge_dirs": jd}
# ---- 8B dev (votes.csv)
R = list(csv.DictReader(open("results/compare/2026-12-03_dev_8B/votes_dev_full_S_8B_dinov3.csv")))
S8 = rows_from_answers({r["question_id"]: r["final"] or None for r in R})
B18 = rows_from_answers({r["question_id"]: r["reader_a_first"] or None for r in R})
out["dev8B"] = {"mean": {"S": round(100*metrics.mean_accuracy(S8), 1), "B1": round(100*metrics.mean_accuracy(B18), 1)},
                "official": {"S": round(100*official(S8), 1), "B1": round(100*official(B18), 1)},
                "diff_S_B1": paired_diff_ci(S8, B18),
                "diff_S8_S4": paired_diff_ci(S8, dS)}
print(json.dumps(out, indent=1))
json.dump(out, open(f"{T}/extra_stats.json", "w"), indent=1)
