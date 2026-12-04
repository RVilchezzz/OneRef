"""Figure 4B vs 8B on the development split (835 images), same style as ``make_figures.py``.

Panels: (a) mean of the 7 subtasks with 95 % CI per system and scale; (b) anomaly discrimination trade-off,
4B -> 8B arrows; (c) accuracy per subtask of S at 4B and 8B.

Usage:
    .venv/bin/python scripts/make_figure_4b_8b.py \
        --dev4b results/compare/2026-11-19_dev_frozen/summary.json \
        --dev8b results/compare/2026-12-03_dev_8B/summary.json --out docs/paper/english/figures/scale_4b_8b.png
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from make_figures import CREAM, GREY, LIGHT, NAVY, RUST, plt  # same palette and rcParams

SUBTASKS = [("anomaly_discrimination", "Discrim.\n(balanced)"), ("defect_classification", "Defect\nclass."),
            ("defect_localization", "Defect\nlocal."), ("defect_description", "Defect\ndescr."),
            ("defect_analysis", "Defect\nanalysis"), ("object_classification", "Object\nclass."),
            ("object_analysis", "Object\nanalysis")]
SYSTEMS = [("B2", "B2  InternVL + expert", GREY), ("B1", "B1  Qwen + expert", NAVY), ("S", "S  full system", RUST)]


def load(dev4b: Path, dev8b: Path) -> dict:
    a = json.loads(dev4b.read_text())["runs"]
    b = json.loads(dev8b.read_text())

    def from4(k):
        r = a[k]
        return dict(mean=100 * r["mean"], ci=[100 * x for x in r["ci95"]], fpr=100 * r["fpr"], miss=100 * r["miss"],
                    sub={s: 100 * v for s, v in r["per_subtask"].items()})

    def from8(k):
        r = b[k]
        return dict(mean=r["mean"], ci=r["ci"], fpr=r["fpr"], miss=r["miss"], sub=r["per_subtask"])

    return {"4B": {"S": from4("S"), "B1": from4("B1_qwen"), "B2": from4("B2_internvl")},
            "8B": {"S": from8("S_8B"), "B1": from8("B1_8B (Qwen-8B+expert, before verifier)"),
                   "B2": from8("B2_8B (InternVL-8B+expert, before verifier)")}}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--dev4b", type=Path, required=True)
    ap.add_argument("--dev8b", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    d = load(args.dev4b, args.dev8b)

    fig = plt.figure(figsize=(14, 10.5))
    gs = fig.add_gridspec(2, 2, height_ratios=[1, 1], width_ratios=[1.15, 1], hspace=0.42, wspace=0.22)

    # (a) means with CI
    ax = fig.add_subplot(gs[0, 0])
    w = 0.38
    for i, (k, name, _) in enumerate(SYSTEMS):
        for j, (scale, col) in enumerate([("4B", LIGHT), ("8B", RUST if k == "S" else NAVY)]):
            r = d[scale][k]; x = i + (j - 0.5) * w
            ax.bar(x, r["mean"], w * 0.95, color=col, zorder=2)
            ax.errorbar(x, r["mean"], yerr=[[r["mean"] - r["ci"][0]], [r["ci"][1] - r["mean"]]], color=GREY,
                        capsize=5, lw=1.6, zorder=3)
            ax.text(x, r["ci"][1] + 0.4, f"{r['mean']:.1f}", ha="center", va="bottom", fontsize=12,
                    fontweight="bold" if scale == "8B" else "normal")
    ax.set_xticks(range(len(SYSTEMS)), [n.replace("  ", "\n") for _, n, _ in SYSTEMS])
    ax.set_ylim(55, 73); ax.set_ylabel("Mean of the 7 subtasks (%)")
    ax.grid(axis="y", color=LIGHT, lw=0.8, zorder=0)
    ax.set_title("(a) Mean, 95 % CI · light: 4B, dark: 8B", loc="left", fontsize=13, color=GREY)
    ax.text(0.02, 0.97, "S − B1: +0.6 at 4B (p = 0.28), +0.4 at 8B (p = 0.07)", transform=ax.transAxes,
            ha="left", va="top", fontsize=11.5, color=NAVY)

    # (b) trade-off arrows
    ax = fig.add_subplot(gs[0, 1])
    for k, name, col in SYSTEMS:
        p4, p8 = d["4B"][k], d["8B"][k]
        ax.annotate("", xy=(p8["fpr"], p8["miss"]), xytext=(p4["fpr"], p4["miss"]),
                    arrowprops=dict(arrowstyle="-|>", color=col, lw=2.2, mutation_scale=18))
        ax.scatter([p4["fpr"]], [p4["miss"]], s=90, facecolor=CREAM, edgecolor=col, lw=2.2, zorder=3)
        ax.scatter([p8["fpr"]], [p8["miss"]], s=90, color=col, zorder=3)
        short = name.split("  ")[0]
        ax.text(p4["fpr"] - 1.8, p4["miss"], short + " 4B", color=col, fontsize=12, ha="right", va="center")
        # 8B points sit close together: labels in free space with a thin leader line
        xy_text = {"B1": (86, 18), "S": (50, 3), "B2": (86, 9)}[short]
        ax.annotate(short + " 8B", xy=(p8["fpr"], p8["miss"]), xytext=xy_text, color=col, fontsize=12,
                    fontweight="bold", ha="left" if short != "S" else "right", va="center",
                    arrowprops=dict(arrowstyle="-", color=col, lw=0.9, shrinkA=2, shrinkB=6))
    ax.set_xlim(0, 100); ax.set_ylim(0, 60)
    ax.set_xlabel("False positives: good parts called defective (%)"); ax.set_ylabel("Missed defects (%)")
    ax.grid(color=LIGHT, lw=0.8, zorder=0)
    ax.set_title("(b) Anomaly discrimination, 4B → 8B · lower-left is better", loc="left", fontsize=13, color=GREY)

    # (c) per subtask, S 4B vs S 8B
    ax = fig.add_subplot(gs[1, :])
    xs = range(len(SUBTASKS))
    for j, (scale, col) in enumerate([("4B", LIGHT), ("8B", RUST)]):
        vals = [d[scale]["S"]["sub"][s] for s, _ in SUBTASKS]
        ax.bar([x + (j - 0.5) * w for x in xs], vals, w * 0.95, color=col, zorder=2, label=f"S {scale}")
    for x, (s, _) in zip(xs, SUBTASKS):
        delta = d["8B"]["S"]["sub"][s] - d["4B"]["S"]["sub"][s]
        top = max(d["4B"]["S"]["sub"][s], d["8B"]["S"]["sub"][s])
        ax.text(x, top + 1.5, f"{delta:+.1f}", ha="center", fontsize=12, color=RUST if delta > 0 else NAVY,
                fontweight="bold")
    ax.set_xticks(list(xs), [lab for _, lab in SUBTASKS])
    ax.set_ylim(30, 100); ax.set_ylabel("Accuracy (%)")
    ax.grid(axis="y", color=LIGHT, lw=0.8, zorder=0)
    ax.legend(frameon=False, loc="upper left", ncol=2)
    ax.set_title("(c) Full system S per subtask · numbers: 8B − 4B (points)", loc="left", fontsize=13, color=GREY)

    fig.suptitle("4B vs 8B on the development split (835 images, 3,937 questions)", x=0.06, ha="left",
                 fontsize=15, color=NAVY)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(args.out, dpi=200, bbox_inches="tight")
    print(f"wrote {args.out}")


if __name__ == "__main__":
    main()
