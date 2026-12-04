# Extra statistics for the English article (Dec 3)

Computed with `scripts/paper_extra_stats.py <dir>` where `<dir>` holds the 4B test states re-aggregated as in
`scripts/run_test.sh` (`reagg/post/S`, `reagg/pre/B1_qwen`), the extracted `test_S` and `test_B3_k3` tarballs from
`results/runs/`, plus the frozen dev states and the 8B `votes.csv`.

- `diff_*`: paired image-level bootstrap (1,000 resamples) of the difference of the mean of 7, as
  [point, CI low, CI high, two-sided bootstrap p], in points.
- `official`: MMAD official metric, re-implemented (reproduces 66.8 / 67.2 / 67.2 on the test).
- `oracle_AB`: % of questions where reader A or B (after reopen) is correct.
- Judge vs "always trust reader A" on the arbitrated questions (also in the article, Table "judge"):
  test 4B 1,199 vs 1,223 of 2,465 (425 vs 449, p = 0.44); dev 4B 503 vs 491 of 1,071 (p = 0.57);
  dev 8B 425 vs 407 of 781 (p = 0.07).
