# Fixed-order mutation experiments

Mutmut 3.8.0, pytest 9.1.1. Four workers and original timeout defaults.
Every run used a fresh workspace and ascending pytest node ID order.

Status changes across the three complete repetitions: **0 of 131**.
The collected test sequence for each mutant matched across all three complete repetitions.

Score = killed / all generated mutants.

| Suite | Tests | Scope | Killed | Survived | Timeout | Other | Score |
|---|---:|---|---:|---:|---:|---:|---:|
| complete-1 | 119 | date_converter | 27 | 0 | 0 | 0 | 100.00% |
| complete-1 | 119 | quadratic | 96 | 7 | 1 | 0 | 92.31% |
| complete-1 | 119 | combined | 123 | 7 | 1 | 0 | 93.89% |
| complete-2 | 119 | date_converter | 27 | 0 | 0 | 0 | 100.00% |
| complete-2 | 119 | quadratic | 96 | 7 | 1 | 0 | 92.31% |
| complete-2 | 119 | combined | 123 | 7 | 1 | 0 | 93.89% |
| complete-3 | 119 | date_converter | 27 | 0 | 0 | 0 | 100.00% |
| complete-3 | 119 | quadratic | 96 | 7 | 1 | 0 | 92.31% |
| complete-3 | 119 | combined | 123 | 7 | 1 | 0 | 93.89% |
| pairwise | 25 | date_converter | 19 | 8 | 0 | 0 | 70.37% |
| pairwise | 25 | quadratic | 67 | 36 | 1 | 0 | 64.42% |
| pairwise | 25 | combined | 86 | 44 | 1 | 0 | 65.65% |
| category | 46 | date_converter | 27 | 0 | 0 | 0 | 100.00% |
| category | 46 | quadratic | 95 | 7 | 2 | 0 | 91.35% |
| category | 46 | combined | 122 | 7 | 2 | 0 | 93.13% |
| metamorphic | 33 | date_converter | 15 | 12 | 0 | 0 | 55.56% |
| metamorphic | 33 | quadratic | 72 | 31 | 1 | 0 | 69.23% |
| metamorphic | 33 | combined | 87 | 43 | 1 | 0 | 66.41% |
| refined | 126 | date_converter | 27 | 0 | 0 | 0 | 100.00% |
| refined | 126 | quadratic | 100 | 3 | 1 | 0 | 96.15% |
| refined | 126 | combined | 127 | 3 | 1 | 0 | 96.95% |

Every run records all mutant IDs and statuses in `results.txt` and the per-mutant pytest collection in `test-order.json`.
