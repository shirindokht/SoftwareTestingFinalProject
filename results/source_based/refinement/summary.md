# Complete functional mutation experiment after refinement

Repeat with `.venv/bin/python scripts/run_mutation_refinement.py`.
The baseline and refinement use the same Mutmut version, configuration, and
mutant IDs and generated-code hashes. Only the refinement cases were added
to the functional test selection. Score is killed divided by all generated
mutants. Timeouts remain in the denominator and receive no kill credit.

Complete functional test selection: 116 before, 123 after.

| Module | Run | Total | Killed | Survived | Timeouts | Other | Score |
|---|---|---:|---:|---:|---:|---:|---:|
| date_converter | before | 27 | 27 | 0 | 0 | 0 | 100.00% |
| date_converter | after | 27 | 27 | 0 | 0 | 0 | 100.00% |
| quadratic | before | 104 | 95 | 7 | 2 | 0 | 91.35% |
| quadratic | after | 104 | 98 | 3 | 3 | 0 | 94.23% |
| combined | before | 131 | 122 | 7 | 2 | 0 | 93.13% |
| combined | after | 131 | 125 | 3 | 3 | 0 | 95.42% |

## Changed mutant outcomes

- `app.quadratic.x_solve_quadratic__mutmut_17`: killed → timeout
- `app.quadratic.x_solve_quadratic__mutmut_22`: survived → killed
- `app.quadratic.x_solve_quadratic__mutmut_45`: survived → killed
- `app.quadratic.x_solve_quadratic__mutmut_64`: survived → killed
- `app.quadratic.x_solve_quadratic__mutmut_83`: survived → killed

See [survivor analysis](survivor_analysis.md) for interpretation.
