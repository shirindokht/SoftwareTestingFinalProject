# Source-based structural coverage

Repeat from the repository root with `.venv/bin/python scripts/run_structural_coverage.py --output results/coverage_repeat`.
Each coverage run uses pytest-cov with branch measurement enabled and fresh coverage data.
Statement and branch percentages use their respective counts. Combined coverage divides
the sum of covered statements and branches by the sum of measurable statements and branches.
Both complete runs include expected-failure paths and both pairwise generation verification tests.
Each technique run measures only its application module. Pairwise technique counts include
generated application cases. The two generation verification tests also run independently.
Negative branch endpoints denote exits from the scope starting at the corresponding line.
The date converter's exception handler appears in statement coverage. Coverage.py does
not count the try-to-except transition as a separate branch in this module.

| Application and run | Selected | Passed | Xfailed | Unexpected failures or errors | Skipped | Statements | Branches | Combined | Missing statements | Uncovered branches |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| Both applications · Complete suite | 124 | 121 | 3 | 0 | 0 | 49/49 (100.00%) | 20/20 (100.00%) | 69/69 (100.00%) | None | None |
| Both applications · Refined complete suite | 131 | 128 | 3 | 0 | 0 | 49/49 (100.00%) | 20/20 (100.00%) | 69/69 (100.00%) | None | None |
| Quadratic · Pairwise | 9 | 9 | 0 | 0 | 0 | 33/37 (89.19%) | 12/16 (75.00%) | 45/53 (84.91%) | `app/quadratic.py` 10, 43, 56, 59 | `app/quadratic.py` 9→10, 42→43, 55→56, 58→59 |
| Quadratic · Category-partition | 19 | 19 | 0 | 0 | 0 | 37/37 (100.00%) | 16/16 (100.00%) | 53/53 (100.00%) | None | None |
| Quadratic · Metamorphic | 20 | 20 | 0 | 0 | 0 | 33/37 (89.19%) | 12/16 (75.00%) | 45/53 (84.91%) | `app/quadratic.py` 28, 35, 43, 56 | `app/quadratic.py` 27→28, 34→35, 42→43, 55→56 |
| Date converter · Pairwise | 16 | 16 | 0 | 0 | 0 | 10/12 (83.33%) | 2/4 (50.00%) | 12/16 (75.00%) | `app/date_converter.py` 8, 12 | `app/date_converter.py` 7→8, 11→12 |
| Date converter · Category-partition | 27 | 27 | 0 | 0 | 0 | 12/12 (100.00%) | 4/4 (100.00%) | 16/16 (100.00%) | None | None |
| Date converter · Metamorphic | 13 | 13 | 0 | 0 | 0 | 8/12 (66.67%) | 2/4 (50.00%) | 10/16 (62.50%) | `app/date_converter.py` 8, 12, 16, 17 | `app/date_converter.py` 7→8, 11→12 |

## Pairwise generation verification

| Selected | Passed | Xfailed | Unexpected failures or errors | Skipped |
|---:|---:|---:|---:|---:|
| 2 | 2 | 0 | 0 | 0 |
