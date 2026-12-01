# Cost per system (2000 images, 9490 questions)

| System | LLM calls | Calls / question | Tokens in (M) | Tokens out (k) | GPU hours | Seconds / image |
|---|---|---|---|---|---|---|
| B1_qwen | 9,490 | 1.00 | 32.9 | 438 | 6.1 | 11.0 |
| B2_internvl | 9,490 | 1.00 | 38.4 | 506 | 6.0 | 10.7 |
| B3_k3 | 28,470 | 3.00 | 98.8 | 1343 | 10.0 | 18.0 |
| S_nojudge | 24,037 | 2.53 | 86.4 | 1243 | 14.0 | 25.2 |
| S | 26,502 | 2.79 | 89.6 | 1374 | 14.4 | 26.0 |

Per pass:

| Run | Pass | Images | Calls | Tokens in (M) | Tokens out (k) | Hours |
|---|---|---|---|---|---|---|
| S | 1_expert | 2000 | 0 | 0.00 | 0 | 0.45 |
| S | 2_reader_a | 2000 | 9,490 | 32.92 | 438 | 5.68 |
| S | 3_reader_b | 2000 | 9,490 | 38.41 | 506 | 5.51 |
| S | 4_critic | 2000 | 2,000 | 3.41 | 144 | 0.48 |
| S | 5_reader_a_reopen | 927 | 1,376 | 4.63 | 65 | 0.83 |
| S | 6_reader_b_reopen | 942 | 1,681 | 7.01 | 91 | 1.03 |
| S | 6b_judge | 1491 | 2,465 | 3.18 | 132 | 0.46 |
| S | 7_aggregator | 2000 | 0 | 0.00 | 0 | 0.00 |
| B3_k3 | 1_expert | 0 | 0 | 0.00 | 0 | 0.00 |
| B3_k3 | 2_reader_a | 2000 | 28,470 | 98.76 | 1343 | 9.52 |
| B3_k3 | 7_aggregator | 2000 | 0 | 0.00 | 0 | 0.00 |

B1, B2 and S_nojudge are parts of S's cache (expert + the passes they use). B3 includes S's expert pass, which it reuses. Hours are wall-clock on the machine that ran the pass.
