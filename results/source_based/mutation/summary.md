# Source-based mutation testing

Repeat with `.venv/bin/python scripts/run_mutation_experiments.py`.
Each suite starts from fresh app and test copies and an empty Mutmut cache.
The generated module hashes and mutant IDs match across all four suites.
The complete selection excludes three expected failures and both pairwise
generation checks. Each experiment's executed test IDs are checked against
its pytest collection.

Score = killed / all generated mutants. Every mutant remains in the denominator.
Timeouts, mutants with no associated tests, and all other non-kill statuses
receive no kill credit. No equivalent mutants were removed.

| Application | Suite | Tests | Total | Killed | Survived | No tests | Not checked | Timeout | Skipped | Suspicious | Interrupted | Segfault | Type check | Score |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| date_converter | pairwise | 16 | 27 | 19 | 8 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 70.37% |
| date_converter | category | 27 | 27 | 27 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 100.00% |
| date_converter | metamorphic | 10 | 27 | 15 | 12 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 55.56% |
| date_converter | complete | 63 | 27 | 27 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 100.00% |
| quadratic | pairwise | 9 | 104 | 67 | 36 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 64.42% |
| quadratic | category | 19 | 104 | 94 | 7 | 0 | 0 | 3 | 0 | 0 | 0 | 0 | 0 | 90.38% |
| quadratic | metamorphic | 20 | 104 | 72 | 31 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 69.23% |
| quadratic | complete | 53 | 104 | 95 | 7 | 0 | 0 | 2 | 0 | 0 | 0 | 0 | 0 | 91.35% |
