| Metric | S_v3 | S_v2 | qwen_expert_v3 | qwen_expert_v2 | qwen_alone | internvl_expert_v3 | internvl_expert_v2 | S_nojudge_v3 | S_nojudge_v2 | AB_noverif_v2 | S_noexpertvote_v2 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Images / questions | 835 / 3937 | 835 / 3937 | 835 / 3937 | 835 / 3937 | 835 / 3937 | 835 / 3937 | 835 / 3937 | 835 / 3937 | 835 / 3937 | 835 / 3937 | 835 / 3937 |
| anomaly_discrimination | 65.0 | 66.3 | 63.2 | 64.5 | 55.3 | 59.0 | 61.7 | 63.0 | 64.6 | 65.5 | 66.3 |
| defect_classification | 46.1 | 48.5 | 46.5 | 47.0 | 50.4 | 42.2 | 42.0 | 47.2 | 46.5 | 44.6 | 48.5 |
| defect_localization | 53.1 | 50.2 | 55.0 | 53.7 | 36.5 | 50.6 | 46.9 | 50.6 | 49.6 | 51.5 | 50.2 |
| defect_description | 61.4 | 59.1 | 58.0 | 58.8 | 60.1 | 55.0 | 53.9 | 56.7 | 56.1 | 55.4 | 59.1 |
| defect_analysis | 82.7 | 82.1 | 79.5 | 81.2 | 77.8 | 79.5 | 79.3 | 80.2 | 80.8 | 80.6 | 82.1 |
| object_classification | 85.4 | 82.8 | 88.0 | 87.7 | 87.4 | 68.6 | 67.3 | 84.5 | 85.1 | 83.5 | 82.8 |
| object_analysis | 71.7 | 72.5 | 70.7 | 71.3 | 73.7 | 66.2 | 67.3 | 70.2 | 70.1 | 69.8 | 72.5 |
| **Mean of subtasks** [95 % CI] | **66.5** [64.8, 68.2] | **65.9** [64.3, 67.7] | **65.9** [64.3, 67.5] | **66.3** [64.7, 67.9] | **63.1** [61.6, 64.5] | **60.2** [58.5, 61.8] | **59.8** [58.1, 61.5] | **64.6** [63.0, 66.3] | **64.7** [63.0, 66.4] | **64.4** [62.6, 66.1] | **65.9** [64.3, 67.7] |
| FPR (good parts called defective) | 43.7 | 40.9 | 51.7 | 49.2 | 2.5 | 27.9 | 24.8 | 55.1 | 52.0 | 42.4 | 40.9 |
| Missed defects | 26.4 | 26.6 | 21.8 | 21.8 | 86.9 | 54.2 | 51.8 | 18.8 | 18.8 | 26.6 | 26.6 |
| Mean, DS-MVTec | 75.7 | 75.3 | 76.4 | 77.0 | 69.5 | 65.7 | 65.8 | 74.1 | 73.9 | 73.7 | 75.3 |
| Mean, GoodsAD | 62.9 | 61.8 | 61.5 | 61.9 | 62.3 | 56.8 | 57.4 | 59.9 | 60.1 | 60.8 | 61.8 |
| Mean, MVTec-AD | 72.2 | 94.4 | 77.8 | 94.4 | 94.4 | 88.9 | 88.9 | 88.9 | 88.9 | 88.9 | 94.4 |
| Mean, MVTec-LOCO | 58.5 | 58.2 | 56.1 | 58.3 | 54.9 | 52.2 | 51.3 | 57.2 | 58.2 | 56.5 | 58.2 |
| Mean, VisA | 69.4 | 68.6 | 69.8 | 69.3 | 65.5 | 65.0 | 63.2 | 68.3 | 67.8 | 67.5 | 68.6 |

| Pair | Paired Qs | Both right | Only first | Only second | Both wrong | Oracle acc. | McNemar p |
|---|---|---|---|---|---|---|---|
| S_v3 vs S_v2 | 3937 | 2267 | 354 | 345 | 971 | 75.3 | 0.762 |
| S_v3 vs qwen_expert_v3 | 3937 | 2379 | 242 | 218 | 1098 | 72.1 | 0.284 |
| S_v3 vs qwen_expert_v2 | 3937 | 2232 | 389 | 386 | 930 | 76.4 | 0.943 |
| S_v3 vs qwen_alone | 3937 | 1931 | 690 | 454 | 862 | 78.1 | 3.12e-12 |
| S_v3 vs internvl_expert_v3 | 3937 | 2135 | 486 | 220 | 1096 | 72.2 | 5.77e-24 |
| S_v3 vs internvl_expert_v2 | 3937 | 2018 | 603 | 340 | 976 | 75.2 | 8.88e-18 |
| S_v3 vs S_nojudge_v3 | 3937 | 2374 | 247 | 191 | 1125 | 71.4 | 0.00851 |
| S_v3 vs S_nojudge_v2 | 3937 | 2180 | 441 | 388 | 928 | 76.4 | 0.0708 |
| S_v3 vs AB_noverif_v2 | 3937 | 2161 | 460 | 387 | 929 | 76.4 | 0.0133 |
| S_v3 vs S_noexpertvote_v2 | 3937 | 2267 | 354 | 345 | 971 | 75.3 | 0.762 |
| S_v2 vs qwen_expert_v3 | 3937 | 2222 | 390 | 375 | 950 | 75.9 | 0.613 |
| S_v2 vs qwen_expert_v2 | 3937 | 2397 | 215 | 221 | 1104 | 72.0 | 0.811 |
| S_v2 vs qwen_alone | 3937 | 1934 | 678 | 451 | 874 | 77.8 | 1.5e-11 |
| S_v2 vs internvl_expert_v3 | 3937 | 2007 | 605 | 348 | 977 | 75.2 | 7.24e-17 |
| S_v2 vs internvl_expert_v2 | 3937 | 2148 | 464 | 210 | 1115 | 71.7 | 5.93e-23 |
| S_v2 vs S_nojudge_v3 | 3937 | 2175 | 437 | 390 | 935 | 76.3 | 0.11 |
| S_v2 vs S_nojudge_v2 | 3937 | 2373 | 239 | 195 | 1130 | 71.3 | 0.0389 |
| S_v2 vs AB_noverif_v2 | 3937 | 2316 | 296 | 232 | 1093 | 72.2 | 0.00606 |
| S_v2 vs S_noexpertvote_v2 | 3937 | 2612 | 0 | 0 | 1325 | 66.3 | 1 |
| qwen_expert_v3 vs qwen_expert_v2 | 3937 | 2343 | 254 | 275 | 1065 | 72.9 | 0.385 |
| qwen_expert_v3 vs qwen_alone | 3937 | 1956 | 641 | 429 | 911 | 76.9 | 9.73e-11 |
| qwen_expert_v3 vs internvl_expert_v3 | 3937 | 1954 | 643 | 401 | 939 | 76.1 | 6.79e-14 |
| qwen_expert_v3 vs internvl_expert_v2 | 3937 | 1899 | 698 | 459 | 881 | 77.6 | 2.19e-12 |
| qwen_expert_v3 vs S_nojudge_v3 | 3937 | 2351 | 246 | 214 | 1126 | 71.4 | 0.148 |
| qwen_expert_v3 vs S_nojudge_v2 | 3937 | 2195 | 402 | 373 | 967 | 75.4 | 0.315 |
| qwen_expert_v3 vs AB_noverif_v2 | 3937 | 2193 | 404 | 355 | 985 | 75.0 | 0.0814 |
| qwen_expert_v3 vs S_noexpertvote_v2 | 3937 | 2222 | 375 | 390 | 950 | 75.9 | 0.613 |
| qwen_expert_v2 vs qwen_alone | 3937 | 1957 | 661 | 428 | 891 | 77.4 | 1.7e-12 |
| qwen_expert_v2 vs internvl_expert_v3 | 3937 | 1882 | 736 | 473 | 846 | 78.5 | 3.89e-14 |
| qwen_expert_v2 vs internvl_expert_v2 | 3937 | 1970 | 648 | 388 | 931 | 76.4 | 6.02e-16 |
| qwen_expert_v2 vs S_nojudge_v3 | 3937 | 2211 | 407 | 354 | 965 | 75.5 | 0.0594 |
| qwen_expert_v2 vs S_nojudge_v2 | 3937 | 2371 | 247 | 197 | 1122 | 71.5 | 0.0199 |
| qwen_expert_v2 vs AB_noverif_v2 | 3937 | 2388 | 230 | 160 | 1159 | 70.6 | 0.000461 |
| qwen_expert_v2 vs S_noexpertvote_v2 | 3937 | 2397 | 221 | 215 | 1104 | 72.0 | 0.811 |
| qwen_alone vs internvl_expert_v3 | 3937 | 1757 | 628 | 598 | 954 | 75.8 | 0.408 |
| qwen_alone vs internvl_expert_v2 | 3937 | 1772 | 613 | 586 | 966 | 75.5 | 0.453 |
| qwen_alone vs S_nojudge_v3 | 3937 | 1840 | 545 | 725 | 827 | 79.0 | 4.88e-07 |
| qwen_alone vs S_nojudge_v2 | 3937 | 1861 | 524 | 707 | 845 | 78.5 | 2.03e-07 |
| qwen_alone vs AB_noverif_v2 | 3937 | 1885 | 500 | 663 | 889 | 77.4 | 1.96e-06 |
| qwen_alone vs S_noexpertvote_v2 | 3937 | 1934 | 451 | 678 | 874 | 77.8 | 1.5e-11 |
| internvl_expert_v3 vs internvl_expert_v2 | 3937 | 2090 | 265 | 268 | 1314 | 66.6 | 0.931 |
| internvl_expert_v3 vs S_nojudge_v3 | 3937 | 2087 | 268 | 478 | 1104 | 72.0 | 1.33e-14 |
| internvl_expert_v3 vs S_nojudge_v2 | 3937 | 1942 | 413 | 626 | 956 | 75.7 | 4.12e-11 |
| internvl_expert_v3 vs AB_noverif_v2 | 3937 | 1949 | 406 | 599 | 983 | 75.0 | 1.24e-09 |
| internvl_expert_v3 vs S_noexpertvote_v2 | 3937 | 2007 | 348 | 605 | 977 | 75.2 | 7.24e-17 |
| internvl_expert_v2 vs S_nojudge_v3 | 3937 | 1960 | 398 | 605 | 974 | 75.3 | 6.7e-11 |
| internvl_expert_v2 vs S_nojudge_v2 | 3937 | 2102 | 256 | 466 | 1113 | 71.7 | 4.75e-15 |
| internvl_expert_v2 vs AB_noverif_v2 | 3937 | 2130 | 228 | 418 | 1161 | 70.5 | 6.89e-14 |
| internvl_expert_v2 vs S_noexpertvote_v2 | 3937 | 2148 | 210 | 464 | 1115 | 71.7 | 5.93e-23 |
| S_nojudge_v3 vs S_nojudge_v2 | 3937 | 2234 | 331 | 334 | 1038 | 73.6 | 0.938 |
| S_nojudge_v3 vs AB_noverif_v2 | 3937 | 2221 | 344 | 327 | 1045 | 73.5 | 0.537 |
| S_nojudge_v3 vs S_noexpertvote_v2 | 3937 | 2175 | 390 | 437 | 935 | 76.3 | 0.11 |
| S_nojudge_v2 vs AB_noverif_v2 | 3937 | 2477 | 91 | 71 | 1298 | 67.0 | 0.135 |
| S_nojudge_v2 vs S_noexpertvote_v2 | 3937 | 2373 | 195 | 239 | 1130 | 71.3 | 0.0389 |
| AB_noverif_v2 vs S_noexpertvote_v2 | 3937 | 2316 | 232 | 296 | 1093 | 72.2 | 0.00606 |
