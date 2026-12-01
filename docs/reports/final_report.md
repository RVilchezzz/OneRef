# OneRef: a training-free multi-agent inspector from a single reference, measured under the strict MMAD protocol

IA025 – Introduction to Deep Learning, Unicamp 2026 S2 · Final delivery (Nov 26, 2026)
Peter Roque Vilchez · Charles Maxime Doudy

> **Skeleton (Nov 19), test numbers filled on Nov 30.**
> - The dev numbers are final. The test numbers of S, B1, B2 and the ablations come from the frozen run of Nov 29–30
>   (RTX 5060 8 GB, `scripts/run_test.ps1`). B3 was filled when its pass ended (Nov 30, 21:25).
> - "Qwen alone" was not run on the 2,000-image sample (deadline): it is reported from dev and from the 200-image test.
> - The test results come from `results/test/frozen_2026-11-19/` (`summary.md`, `official/summary.md`) and the
>   error-analysis sheet from `results/error_analysis/test_S/`.
> - `[owner]` tags who drafts each section. `[fig]` marks a figure still to make.
> - The section order follows the course template (`docs/course/Modelo_Plano_do_Projeto_Final.pdf`): description,
>   methodology, datasets, metrics, results, references, schedule.

## Abstract  [Peter, last]
5–6 sentences.
- **Question:** how much of the reported multi-agent gain on MMAD survives under the strict protocol (1 normal reference, no
  added text, no tuning on MMAD) with open 4B models on one 6 GB laptop GPU?
- **System:** DINOv3 visual expert, two heterogeneous MLLM readers (Qwen3-VL-4B, InternVL3.5-4B), Gemma 4 E2B verifier and
  conflict judge.
- **Result:** on the 2,000-image test (9,490 questions), S 66.9 vs best single model 66.9 (Qwen + expert, McNemar
  p = 0.88) and vs a same-compute vote (Qwen × 3) 66.9 (p = 0.79). On dev: 66.5 vs 65.9 (p = 0.28) and 65.6 (p = 0.14). The success test
  fails: the multi-agent gain does not survive the strict protocol at 4B. The judge is the only component with a
  significant gain (+2.2, p < 1e-6).
- **Take-away:** which components help (the judge, the expert hint), which do not (the verifier, the expert vote, sampling
  the same model again), and the 34 % of failures that better orchestration could recover.

## 1. Description of the project  [Peter]
### 1.1 Problem
- A production line switches products, and only one photo of a good part is available. There is no data or time to train a
  detector.
- MLLMs can inspect from instructions, but on MMAD the best is GPT-4o at 74.9 %, against 86.7 % for expert inspectors (Jiang
  et al., ICLR 2025).
### 1.2 Hypothesis
- A training-free team (visual expert + two readers + verifier + judge) beats the best single model of the same size **and**
  a majority vote with the same number of calls, with McNemar p < 0.05 on the test sample.
- A well-measured negative result is also valid (MAST, Cemri et al. 2025).
### 1.3 Contribution
1. The first training-free multi-agent system of ≤ 4B models evaluated under the strict MMAD protocol.
2. Per-component ablations with paired tests.
3. A failure taxonomy that shows where the agents lose correct answers.
### 1.4 Scope changes since the plan  [both]
- **8B → 4B** (Nov 18). Every run must fit a single laptop GPU (RTX 3060, 6 GB) for the test week. B1 is therefore
  Qwen3-VL-4B under the same protocol. The 73.9 % of Qwen3-VL-8B is cited only as external reference.
- **Colab dropped.** Everything runs locally through Ollama, one model at a time, with a pass-based cache.
- **Conflict judge added** (Nov 17), after the verifier turned out neutral on dev. It is the only component added after the
  plan. It was tuned on dev only, before the test freeze.
- **Test = 2,000-image stratified sample** of the 90 % test split, not the full split (compute; 14.5 h for S alone on an
  RTX 5060 8 GB, Nov 29–30). "Qwen alone" (added to the baselines on Nov 25) was not run on this sample for lack of time.

## 2. Related work  [Charles]
Condense `docs/full_plan.md` §2 to about one page.
- Orchestration patterns: Anthropic 2024 (workflows vs agents), multi-agent debate (Du et al. 2024), verification as a role
  (AgentCoder).
- Failures of multi-agent systems: MAST (Cemri et al., NeurIPS 2025). The gains over best-of-N are often minimal, so **each
  agent needs an ablation**.
- MLLMs on MMAD:
  - The MMAD findings: classic detector maps hurt, while an oracle mask gives +24.9 on discrimination.
  - The leaderboard table with the protocol of each entry: SiGMA 85.2 with 256 normal images and MMAD text; AD-Copilot,
    JUDO, OmniAD trained; Reason-IAD with domain text; Qwen3-VL-8B 73.9 strict.
- The gap: no training-free multi-agent system of small open models under the strict protocol.
- Conceptual framework: Adimulam et al. 2026 (position paper, no experiments; cite the primary sources instead).

## 3. Methodology  [Peter: 3.1–3.4 · Charles: 3.5]
### 3.1 Workflow
`[fig]` The pipeline diagram (reuse the Delivery I `metodologia` figure; add the judge).
- It is a fixed workflow, not an autonomous agent, in the Anthropic sense.
- Each pass writes one JSON state per image (`InspectionState`), so any pass can be re-run or re-aggregated without the GPU.

| Pass | Agent | Model | Output |
|---|---|---|---|
| 1 | Visual expert | DINOv3 ViT-B/16, frozen | Patch-distance anomaly map vs the reference, score, crop, region hint |
| 2 | Reader A | Qwen3-VL-4B-Instruct | One letter per question, with the expert hint in the prompt |
| 3 | Reader B | InternVL3.5-4B (Q4_K_M GGUF) | Same, independent |
| 4 | Verifier | Gemma 4 E2B + consistency rules | Flags contradictions (e.g. "no defect" + defect type), max 1 reopen |
| 5–6 | Reopen | Readers A/B | Revised answers on flagged questions |
| 6b | Conflict judge | Gemma 4 E2B | Only where the voters disagree: picks a side (override) |
| 7 | Aggregator | Rules | Weighted vote: readers + expert on discrimination (per-source weights) |

### 3.2 The visual expert
- Patch features of the part and the reference, then nearest-neighbour distance, then a normalized map. The map gives the
  score, the bounding box of the hot region, and a 3×3 position hint ("top-left"…).
- Calibration on dev: `anomaly_norm_low/high` = 0.065 / 0.265, and per-source thresholds (DS-MVTec 0.7, LOCO 0.7, VisA 0.3).
- **Known blind spots:** GoodsAD is not aligned, so AUROC is 0.51 (chance); LOCO has logical defects; VisA has several objects
  per image.
- `[fig]` Two hits (MVTec, VisA) and two misses (GoodsAD, LOCO). These come from `docs/slides/delivery_II/assets/`.
### 3.3 Readers, verifier, judge
- Prompts: the `full` hint. Answer format: one letter, parsed strictly. An unparsable answer counts as wrong.
- Verifier rules and the reopen budget.
- Judge: what it sees (both answers, the rationales, the expert summary), and `reasoning_effort: none`.
### 3.4 Baselines (same images, same protocol)
| Id | System | Calls / question |
|---|---|---|
| Q | Qwen3-VL-4B alone, no expert evidence ("Qwen alone") | 1 |
| B1 | Qwen3-VL-4B with the expert's hint and crop ("Qwen + expert") | 1 |
| B2 | InternVL3.5-4B with the expert's hint and crop | 1 |
| B3 | Qwen3-VL-4B + expert, sampled k = 3 (T = 0.7) + majority vote: iso-compute | 3 |
| S | Full system | 2.64 (10,402 calls / 3,937 dev questions) |

B1, B2 and the ablations are re-aggregations of S's own cache, with no extra calls. They therefore see exactly the same
model outputs.
### 3.5 Implementation and compute  [Charles]
- Python 3.12, pydantic-ai, Ollama (`OLLAMA_CONTEXT_LENGTH=8192`), RTX 3060 Laptop with 6 GB.
- Throughput: about 10 h per 835 dev images for S on the RTX 3060, and about 2 images per minute for B3.
- The test ran on an RTX 5060 8 GB (Windows, Ollama, `scripts/run_test.ps1`): 14.5 h for S on 2,000 images, about
  9.5 h for B3. The expert loaded DINOv3 (checked in the telemetry; the DINOv2 fallback was disabled for the test).
- Reproducibility:
  - frozen env file `configs/2026-11-19_frozen.env`;
  - seeds;
  - `scripts/run_test.sh`;
  - dev caches in `results/runs/2026-11-17_dev_full_S/states.tar.xz`.

## 4. Dataset  [Charles]
- **MMAD** (corrected revision of Oct 22, 2026): 8,366 images, 39,670 questions, 38 categories, 4 sources. `[table]` The
  sources from `full_plan.md` §5.
- **Split:**
  - dev is 10 %: 835 images, 3,937 questions. Every design choice was made on dev.
  - test is 90 %, run **once** with `--frozen-config` on a stratified sample of 2,000 images (9,490 questions). The ids are in
    `data/splits/test_sample2000_ids.json` and do not overlap with dev.
- **Strict protocol:**
  - the reference is `random_templates[0]` only;
  - no `domain_knowledge.json`;
  - no MMAD answers used for tuning outside dev.

## 5. Metrics  [Charles]
- Accuracy per subtask (7) and their mean. Anomaly discrimination uses balanced accuracy.
- FPR (good parts called defective) and missed-defect rate. These show the trade-off that the judge moves.
- **Official MMAD metric** (`summary.py`): per-dataset mean, DS-MVTec merged with MVTec-AD, invalid answers dropped.
  - Re-implemented in `scripts/official_summary.py` and checked to two decimals against the original script.
  - We report both. On dev they differ by ≤ 0.2 points.
- **Significance:** exact McNemar test on paired questions (S vs each baseline), plus a 95 % bootstrap CI by image.

## 6. Results  [Peter]
### 6.1 Main result (test, frozen)
| System | Mean [95 % CI] | Official | FPR | Missed | McNemar vs S |
|---|---|---|---|---|---|
| B1 Qwen3-VL-4B + expert | 66.9 [65.7, 68.0] | 67.2 | 49.7 | 20.3 | 0.88 |
| B2 InternVL3.5-4B + expert | 59.9 [58.9, 61.0] | 59.8 | 28.5 | 49.8 | 1e-66 |
| B3 Qwen × 3 (iso-compute) | 66.9 [65.8, 68.1] | 67.2 | 49.7 | 20.2 | 0.79 |
| **S** | **66.9** [65.8, 68.1] | 66.8 | 44.5 | 25.5 | — |

2,000 test images, 9,490 questions (`results/test/frozen_2026-11-19/summary.md`, `official/summary.md`). S vs B1: 524
questions right only with S, 530 right only with B1; the two-system oracle reaches 72.8. Invalid answers: S 1, B1 0, B2 8.

"Qwen alone" (no hint, no crop, no expert vote), not on this sample: 63.1 on dev (S 66.5, p < 1e-10) and 64.5 on the
200-image test of Nov 25 (S 70.1, p = 7e-6). Every system with the expert beats it.

Dev reference (frozen aggregation): S 66.5 [64.8, 68.2] · B1 65.9 (p = 0.28) · B3 65.6 (p = 0.14) · B2 60.2 (p < 1e-20).
Official metric on dev: S 66.63 · B1 65.95 · B2 60.25.

`[fig]` A bar chart of the means with CIs, dev and test side by side. External references as dashed lines: Qwen3-VL-8B 73.9,
GPT-4o 74.9, humans 86.7.
### 6.2 Per subtask and per source

| Subtask (test) | S | B1 | B2 | S − B1 |
|---|---|---|---|---|
| Anomaly discrimination (bal. acc.) | 65.0 | 65.0 | 60.9 | 0.0 |
| Defect classification | 49.7 | 48.3 | 41.5 | +1.4 |
| Defect localization | 55.9 | 58.3 | 51.6 | −2.4 |
| Defect description | 60.3 | 59.7 | 54.2 | +0.6 |
| Defect analysis | 79.5 | 76.5 | 75.3 | +3.0 |
| Object classification | 84.6 | 87.6 | 68.2 | −3.0 |
| Object analysis | 73.3 | 72.9 | 67.7 | +0.4 |

- The dev pattern holds on test: S gains on the defect questions (analysis, classification, description) and loses on
  object classification and localization, where InternVL is much weaker and the judge sometimes follows it.
  On dev: discrimination +1.8, description +3.4, analysis +3.2; object classification −2.6, localization −1.9.

| Source (test) | S | B1 | B2 |
|---|---|---|---|
| MVTec-AD | 86.2 | 92.9 | 90.5 |
| DS-MVTec | 78.3 | 80.8 | 67.9 |
| VisA | 70.7 | 71.4 | 62.6 |
| GoodsAD | 62.6 | 61.2 | 56.3 |
| MVTec-LOCO | 55.5 | 55.2 | 51.7 |

- S gains only where the expert is blind (GoodsAD +1.4, LOCO +0.3) and loses on the aligned structural sources
  (MVTec, DS-MVTec, VisA). The MVTec-AD row has few images in the sample: read it with care.
  On dev: DS-MVTec 75.7 · VisA 69.4 · GoodsAD 62.9 · LOCO 58.5.
### 6.3 Ablations (test, from the cache)
| Variant | Dev | Test | p vs S (test) |
|---|---|---|---|
| A + B vote, no verifier, no judge | 64.4 | 64.3 | 6e-10 |
| S without judge | 64.6 | 64.7 | 6e-7 |
| S without expert vote | 65.9 (DINOv2 run) | 66.9 | 1 (identical answers) |
| Verifier on vs off (default aggregation, dev) | 64.4 vs 64.2, p = 0.26 | — | |
| Expert hint vs no hint (82 dev images, Nov 16) | +6.8 | — | |
| DINOv2 instead of DINOv3 (whole S, window refitted on dev) | 65.9 vs 66.5, p = 0.76 | — | |

- The judge is the only component with a significant gain on test (+2.2), as on dev. It moves the trade-off: FPR
  53.7 → 44.5, missed defects 19.2 → 25.5.
- The expert's vote changes no final answer once the judge is on (same on dev): the expert helps through its hint only.
- The choice of encoder does not matter (DINOv2 vs DINOv3 on dev, `results/compare/2026-11-29_dev_dinov2/`).
### 6.4 Error analysis  [both, Nov 21–23]
- Trace categories (automatic, `results/error_analysis/test_S/traces.md`). On test, of the 3,114 failures (32.8 % of
  the questions):
  - 68 % no agent ever right (2,125);
  - 24 % lost at the judge (761);
  - 7 % lost at the reopen (227);
  - so 32 % (989) had the right answer somewhere: the upper bound of better orchestration.
  - On dev, of the 1,316 failures: 66 % nobody right, 26 % judge, 8 % reopen. Same picture.
  - By source, GoodsAD holds 37 % of the failures (1,150) and LOCO 26 % (811).
- **Manual labels: pending.** The sheet of 100 stratified test failures is ready
  (`results/error_analysis/test_S/sheet.html`, `sheet.csv`; categories perception / reasoning / orchestration /
  annotation, with Cohen's κ on a shared subset of 20). It was not labelled before the deadline, so this report gives
  the automatic trace analysis only. The trace categories already bound the orchestration share: at most 32 % of the
  failures (some agent was right), at least 68 % perception or reasoning errors that no agent solved.
- Map each category to MAST: orchestration ≈ inter-agent misalignment + task verification.

### 6.5 Cost

From the telemetry of the test runs (`scripts/cost_table.py`, `results/test/frozen_2026-11-19/cost/summary.md`).
RTX 5060 8 GB, Ollama, 4-bit models, one model loaded at a time.

| System | LLM calls | Calls / question | Tokens in (M) | GPU hours | s / image | Mean (test) |
|---|---|---|---|---|---|---|
| B1 Qwen + expert | 9,490 | 1.00 | 32.9 | 6.1 | 11.0 | 66.9 |
| B2 InternVL + expert | 9,490 | 1.00 | 38.4 | 6.0 | 10.7 | 59.9 |
| B3 Qwen × 3 | 28,470 | 3.00 | 98.8 | 10.0 | 18.0 | 66.9 |
| S without judge | 24,037 | 2.53 | 86.4 | 14.0 | 25.2 | 64.7 |
| **S** | 26,502 | 2.79 | 89.6 | 14.4 | 26.0 | 66.9 |

- S costs 2.8× the calls and 2.4× the GPU time of B1 for the same accuracy.
- Per pass (S): expert 0.45 h, reader A 5.7 h, reader B 5.5 h, verifier 0.5 h, reopen 1.9 h (927 + 942 images),
  judge 0.5 h (1,491 images with a disagreement).
- B3's 3 samples took 9.5 h, 1.7× one reader pass, not 3×: the samples share the same prompt and image (probably
  served from Ollama's prompt cache; not measured).
- `[fig]` Accuracy vs calls per question.

## 7. Discussion  [both]
- **Why the team does not beat one model at 4B** (test: 66.9 vs 66.9, p = 0.88; dev: +0.6, p = 0.28):
  1. The second reader is 5.7 points weaker on dev, 7.0 on test.
  2. The verifier fixes about as much as it breaks: 281 answers become right and 173 become wrong.
  3. The expert helps through its hint, not its vote.
  4. The blind spots (GoodsAD, LOCO logical defects) stay hard for every agent.
- **What does work:**
  - The heterogeneity of the two readers: the oracle reaches 76.2 % on dev, and the judge recovers part of that gap.
  - Sampling the same model again does not help (B3 ≈ B1: 66.9 vs 66.9 on test, p = 0.72; 65.6 vs 65.9 on dev). The heterogeneity shows in the oracle (S or B1 right: 72.8 % on test) rather than in the final answer: more calls of the same model add nothing, and the judge recovers only part of the disagreement.
- **Comparison to SiGMA's 85.2:** which of their advantages we removed (256 normals, MMAD text, team selection on MMAD,
  9B models), and an estimate of how much each one is worth.
- **Threats to validity:**
  - The test is a sample, not the full split.
  - Ollama's 4-bit quantization.
  - The judge was designed after looking at dev.
  - LLM non-determinism at T = 0 under Ollama.
  - The test ran on a different GPU (RTX 5060) than dev (RTX 3060); same models, same Ollama quantization.
- **Limitations (not run, deadline of Nov 30).** None of them can change the main conclusion (S ties the best single
  model on test, p = 0.88):
  - "Qwen alone" on the 2,000-image sample. Measured on dev (63.1) and on the 200-image test (64.5): every system
    with the expert beats it (p < 1e-5).
  - The ablations of the plan on the form of the expert's evidence (raw map, calibrated map, text only) and routing
    agents by subtask instead of running all agents on all questions.
  - The manual labelling of the 100 failures and its inter-rater κ (§6.4).
  - The test is a 2,000-image sample (24 % of the 90 % split), not the full split.

## 8. Conclusion and future work  [Peter]
- **Answer.** Under the strict protocol (one reference, no added text, no tuning on MMAD), a training-free team of
  4B models does not beat the best single model of the same size: 66.9 vs 66.9 on 2,000 test images (p = 0.88), and
  66.9 for a same-compute vote (p = 0.79), at 2.8× the calls. The multi-agent gain reported on MMAD does not survive
  this protocol at this scale. What survives is the visual expert used as a hint (Qwen alone 63.1 → 65.9 on dev) and a
  conflict judge (+2.2 over the plain vote, p < 1e-6); about a third of the remaining failures had a right answer
  somewhere in the team.
- Future work:
  - the experiments left out above (Qwen alone on the full sample, the form of the expert's evidence, routing);
  - stronger second reader at the same size;
  - an expert that is aware of alignment, for GoodsAD;
  - a learned or calibrated judge;
  - several references (the protocol relaxed, reported separately).

## References  [Charles]
From `docs/references.md`. Cite the primary sources, not Adimulam et al. as an intermediary.

## Appendix
- A. Prompts (reader, verifier, judge).
- B. The frozen config, line by line with its rationale.
- C. Full per-subtask × per-source tables (test, official format).
- D. Schedule, planned vs done: Delivery I plan → Nov 12 → Nov 19 freeze → Nov 26.
