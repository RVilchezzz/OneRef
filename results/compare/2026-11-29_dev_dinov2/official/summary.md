| Run | Questions | Invalid | Official (drops invalid) | Official, invalid = wrong | Ours (pooled) | Label mismatches |
|---|---|---|---|---|---|---|
| S_v3 | 3937 | 0 | **66.6** | 66.6 | 66.5 | 0 |
| S_v2 | 3937 | 0 | **66.0** | 66.0 | 65.9 | 0 |
| qwen_alone | 3937 | 0 | **63.0** | 63.0 | 63.1 | 0 |

Official table, S_v3 (per dataset; DS-MVTec + MVTec-AD merged):

| Dataset | Anomaly Detection | Defect Classification | Defect Description | Defect Analysis | Defect Localization | Object Classification | Object Analysis | Average | Overkill | Miss |
|---|---|---|---|---|---|---|---|---|---|---|
| MVTec-AD | 79.0 | 60.3 | 68.0 | 87.7 | 64.7 | 89.1 | 80.6 | 75.6 | 30.4 | 11.5 |
| MVTec-LOCO | 58.4 | 26.0 | 49.0 | 71.0 | 54.2 | 81.1 | 70.1 | 58.5 | 43.9 | 39.4 |
| VisA | 74.2 | 47.1 | 63.9 | 82.1 | 55.0 | 91.4 | 72.3 | 69.4 | 11.6 | 40.0 |
| GoodsAD | 53.8 | 46.8 | 62.1 | 86.6 | 41.5 | 81.2 | 68.3 | 62.9 | 72.8 | 19.6 |

Official table, S_v2 (per dataset; DS-MVTec + MVTec-AD merged):

| Dataset | Anomaly Detection | Defect Classification | Defect Description | Defect Analysis | Defect Localization | Object Classification | Object Analysis | Average | Overkill | Miss |
|---|---|---|---|---|---|---|---|---|---|---|
| MVTec-AD | 80.1 | 67.8 | 67.2 | 90.2 | 61.3 | 80.4 | 81.3 | 75.5 | 28.3 | 11.5 |
| MVTec-LOCO | 63.5 | 31.2 | 45.8 | 67.7 | 45.8 | 79.2 | 73.8 | 58.2 | 24.6 | 48.5 |
| VisA | 74.1 | 46.2 | 64.7 | 84.6 | 51.7 | 89.2 | 69.9 | 68.6 | 16.8 | 35.0 |
| GoodsAD | 55.2 | 45.2 | 56.1 | 82.4 | 42.9 | 80.3 | 70.7 | 61.8 | 71.2 | 18.4 |

Official table, qwen_alone (per dataset; DS-MVTec + MVTec-AD merged):

| Dataset | Anomaly Detection | Defect Classification | Defect Description | Defect Analysis | Defect Localization | Object Classification | Object Analysis | Average | Overkill | Miss |
|---|---|---|---|---|---|---|---|---|---|---|
| MVTec-AD | 64.3 | 58.7 | 59.8 | 86.9 | 39.5 | 89.1 | 88.1 | 69.5 | 0.0 | 71.3 |
| MVTec-LOCO | 50.0 | 25.0 | 49.0 | 69.9 | 39.6 | 84.9 | 65.9 | 54.9 | 0.0 | 100.0 |
| VisA | 57.1 | 50.4 | 63.0 | 79.5 | 38.3 | 96.8 | 73.4 | 65.5 | 7.4 | 78.3 |
| GoodsAD | 51.1 | 61.9 | 65.9 | 73.9 | 30.6 | 80.3 | 72.2 | 62.3 | 0.8 | 96.9 |
