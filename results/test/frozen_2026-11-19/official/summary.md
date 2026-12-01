| Run | Questions | Invalid | Official (drops invalid) | Official, invalid = wrong | Ours (pooled) | Label mismatches |
|---|---|---|---|---|---|---|
| S | 9490 | 1 | **66.8** | 66.8 | 66.9 | 0 |
| B1_qwen | 9490 | 0 | **67.2** | 67.2 | 66.9 | 0 |
| B3_k3 | 9490 | 0 | **67.2** | 67.2 | 66.9 | 0 |
| B2_internvl | 9490 | 8 | **59.8** | 59.7 | 59.9 | 0 |

Official table, S (per dataset; DS-MVTec + MVTec-AD merged):

| Dataset | Anomaly Detection | Defect Classification | Defect Description | Defect Localization | Defect Analysis | Object Classification | Object Analysis | Average | Overkill | Miss |
|---|---|---|---|---|---|---|---|---|---|---|
| MVTec-AD | 75.0 | 68.3 | 73.5 | 71.2 | 91.6 | 88.4 | 81.5 | 78.5 | 35.7 | 14.3 |
| MVTec-LOCO | 56.5 | 26.1 | 44.9 | 45.7 | 70.1 | 78.0 | 67.2 | 55.5 | 47.4 | 39.6 |
| VisA | 75.7 | 51.9 | 62.1 | 59.6 | 76.1 | 89.7 | 79.5 | 70.7 | 9.4 | 39.2 |
| GoodsAD | 56.1 | 48.4 | 57.8 | 47.4 | 78.6 | 82.2 | 67.8 | 62.6 | 72.7 | 15.1 |

Official table, B1_qwen (per dataset; DS-MVTec + MVTec-AD merged):

| Dataset | Anomaly Detection | Defect Classification | Defect Description | Defect Localization | Defect Analysis | Object Classification | Object Analysis | Average | Overkill | Miss |
|---|---|---|---|---|---|---|---|---|---|---|
| MVTec-AD | 77.2 | 70.7 | 71.1 | 72.9 | 90.9 | 97.3 | 86.1 | 80.9 | 38.4 | 7.2 |
| MVTec-LOCO | 58.6 | 21.4 | 40.6 | 50.4 | 67.9 | 82.6 | 64.9 | 55.2 | 36.5 | 46.4 |
| VisA | 76.4 | 52.7 | 62.8 | 61.0 | 75.7 | 92.0 | 79.1 | 71.4 | 15.2 | 31.9 |
| GoodsAD | 54.2 | 44.0 | 60.4 | 49.6 | 71.0 | 82.9 | 66.1 | 61.2 | 85.7 | 5.9 |

Official table, B3_k3 (per dataset; DS-MVTec + MVTec-AD merged):

| Dataset | Anomaly Detection | Defect Classification | Defect Description | Defect Localization | Defect Analysis | Object Classification | Object Analysis | Average | Overkill | Miss |
|---|---|---|---|---|---|---|---|---|---|---|
| MVTec-AD | 77.2 | 70.4 | 71.1 | 72.6 | 90.9 | 97.3 | 86.1 | 80.8 | 38.4 | 7.2 |
| MVTec-LOCO | 58.9 | 21.8 | 39.7 | 49.6 | 68.3 | 81.8 | 65.1 | 55.0 | 35.8 | 46.4 |
| VisA | 75.8 | 52.7 | 63.2 | 61.0 | 75.7 | 92.0 | 78.9 | 71.3 | 16.1 | 32.3 |
| GoodsAD | 54.6 | 44.7 | 60.7 | 49.9 | 71.3 | 82.9 | 66.4 | 61.5 | 85.3 | 5.4 |

Official table, B2_internvl (per dataset; DS-MVTec + MVTec-AD merged):

| Dataset | Anomaly Detection | Defect Classification | Defect Description | Defect Localization | Defect Analysis | Object Classification | Object Analysis | Average | Overkill | Miss |
|---|---|---|---|---|---|---|---|---|---|---|
| MVTec-AD | 69.7 | 54.4 | 63.9 | 66.3 | 87.4 | 61.6 | 74.2 | 68.2 | 18.9 | 41.6 |
| MVTec-LOCO | 56.5 | 23.2 | 47.4 | 43.6 | 64.7 | 60.3 | 66.7 | 51.8 | 32.4 | 54.7 |
| VisA | 66.8 | 39.9 | 55.8 | 57.1 | 71.8 | 73.7 | 73.7 | 62.7 | 2.2 | 64.2 |
| GoodsAD | 54.1 | 45.0 | 48.9 | 40.8 | 74.9 | 69.9 | 60.9 | 56.3 | 49.7 | 42.1 |
