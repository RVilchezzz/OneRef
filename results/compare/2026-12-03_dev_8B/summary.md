# 8B system on the full dev split (835 images, 3,937 questions)

Run `dev_full_S_8B_dinov3` by Charles Maxime Doudy on Colab L4 (24 GB), Nov 25 – Dec 2, 2026.
Raw files: Maxime's Drive `OneRef/outputs/dev_full_S_8B_dinov3/` (states per pass, `telemetry.jsonl`,
`tiers/tier_0835/{votes.csv,metrics.json}`). Handoff: `docs/reports/2026-11-26_8B_handoff.md` (branch `Test_implementation`).
This folder: the final `votes.csv` (copied unchanged) and `summary.json`, computed with
`scripts/analyze_8b_votes.py` (same metrics code as the 4B tables; the 4B rows are re-read from the frozen dev states and
reproduce the published 66.5 / 65.9).

| | 4B (frozen) | 8B |
|---|---|---|
| Readers | Qwen3-VL-4B + InternVL3.5-4B (4-bit, Ollama) | Qwen3-VL-8B + InternVL3.5-8B (FP8 weights run in bf16, vLLM) |
| Verifier and judge | Gemma 4 E2B | Gemma 4 E4B |
| Expert | DINOv3 ViT-B/16, same calibration | same |
| GPU | RTX 3060 Laptop 6 GB | Colab L4 24 GB |

| System (dev, 835 images) | Mean of 7 [95 % CI] | FPR | Missed | McNemar |
|---|---|---|---|---|
| **S 8B** | **68.1** [66.5, 69.8] | 69.3 | 5.6 | — |
| B1 8B: Qwen3-VL-8B + expert (first answer, before verifier) | 67.7 [66.2, 69.4] | 66.3 | 8.9 | S vs B1: 99 vs 74, p = 0.068 |
| Reader A 8B after reopen | 67.8 [66.2, 69.5] | 68.4 | 7.1 | S vs it: 54 vs 36, p = 0.073 |
| B2 8B: InternVL3.5-8B + expert (first answer) | 59.3 [57.7, 61.0] | 78.9 | 3.0 | p < 1e-36 |
| S 4B (frozen) | 66.5 [64.8, 68.2] | 43.7 | 26.4 | S 8B vs S 4B: 442 vs 344, p < 0.001 |
| B1 4B | 65.9 [64.3, 67.5] | 51.7 | 21.8 | B1 8B vs B1 4B: 415 vs 318, p < 0.001 |

- Judge: 781 disagreements arbitrated, 425 correct (54 %). Oracle (reader A or B correct, after reopen): 73.2 % of questions.
- Wall-clock from telemetry: about 10.6 h for the 835 images (expert 0.6, reader A 2.0, reader B 3.3, critic 1.6,
  reopens 2.0, judge 1.2), model loading included.
- Not available at 8B: B3 (equal-cost vote), S without judge, A+B vote (needs reader confidences), test run.
- Caveat: the 8B profile (expert, FP8) was adjusted on these dev images and the config is not frozen. These are
  development numbers, not an independent test.
