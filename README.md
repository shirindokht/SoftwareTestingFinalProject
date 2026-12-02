# Automated Test Case Generation

## Project Overview

This project compares three software testing techniques:

- Combinatorial (Pairwise) Testing
- Category-Partition Testing
- Metamorphic Testing

The techniques are applied to two Python programs:

1. Quadratic Equation Solver
2. Date Format Converter

## Tools

- Python 3.13
- Pytest
- AllPairSpy
- pytest-cov
- Mutmut

## Installation

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

## Running Tests

Run all tests:

```bash
python -m pytest -q tests/
```

Measure code coverage:

```bash
python -m pytest -q tests/ --cov=app --cov-branch --cov-report=term-missing
```

Use the fixed-order runner in [Reproducing the experiments](#reproducing-the-experiments) for mutation comparisons.

## Source-based quadratic solver

The Python solver follows `../original_case_studies/Quadratic.java`. It computes
the discriminant as `b*b - 4*a*c`, applies the source precision check, and
uses the same Newton starting estimate and absolute stopping threshold of
`1e-8`. For real roots it computes `q = -0.5 * (b + sign(b) * sqrt(D))`
with `sign(0) = -1`, then returns `q/a` and `c/q`. For negative discriminants
it uses the source formulas for the real and imaginary parts of the conjugates.

Python exposes a function that converts coefficients with `float()` and
rejects a zero leading coefficient, as the Java console does before calling
the solver. Java's prompts, locale-sensitive text round-trip validation,
and decimal display formatting are specific to its console interface.
Python returns a tuple of floats or complex numbers and collapses equal
computed real roots to one entry. Java suppresses duplicate formatted
strings and narrows integral display values to 32-bit integers, which
can clip large roots. Python explicitly rejects all nonfinite discriminants
to prevent Newton iteration on infinity and raises `NotEnoughPrecisionError`
if a computed root or component overflows.

The source precision check rejects every solvable quadratic with `c == 0`
and can also reject finite cases when rounding makes the discriminant equal
to `b*b`. The absolute Newton threshold can give poor relative accuracy
for tiny nonzero discriminants. Discriminant rounding can also obscure
whether roots are repeated or distinct. Strict expected-failure tests
check the actual mathematical roots for two zero-constant cases and a
tiny-discriminant case. Separate assertions record the source exception
behavior for reproducibility.

The category-partition suite documents its choices and constraints in the
test module. The metamorphic suite uses nonzero coefficient scaling,
variable reflection, and coefficient reversal on moderate inputs whose
source and transformed equations pass the solver's precision guard.
The pairwise suite includes rejected inputs as observable API cases and
checks its generated rows against every Cartesian product of two selected
coefficient domains.

Run the source-based quadratic suites with:

```bash
.venv/bin/python -m pytest -q -rx tests/test_quadratic*.py
```

## Source-based date converter

The professor-provided `../original_case_studies/DateHelper.java` credits
`kosh20111`. The Python adaptation follows its `parseDate` and
`getDesiredFormat(DateFormats, long)` pattern using the matching
`D_YYYYMMDD` and `S_DDMMYYYY` formats. It parses into a Python
`datetime` and formats its calendar fields with explicit zero padding.
The converter handles date-only strings and has no Android, time zone,
or epoch-millisecond dependency.

The converter requires the full ASCII shape `YYYY-MM-DD`, validates
dates in the proleptic Gregorian calendar for years 0001 through 9999,
and returns `DD/MM/YYYY`. It raises `ValueError` for non-string input,
incorrect text shape, and impossible calendar dates, with a distinct
message for each case. These are intentional differences from the
source's locale-dependent, lenient `SimpleDateFormat` and epoch-zero
fallback. Explicit padding keeps low years four digits on all platforms.

A standalone excerpt in `scripts/DateHelperReference.java` retains the
relevant source methods. Its harness fixes the locale to US and the time
zone to UTC. With OpenJDK 11, the reference produced these examples:

| Input | Java reference output | Python converter |
|---|---|---|
| `2000-02-29` | `29/02/2000` | `29/02/2000` |
| `1900-02-29` | `01/03/1900` | Calendar error |
| `2026-04-31` | `01/05/2026` | Calendar error |
| `2026-1-1` and `2026-01-01junk` | `01/01/2026` | Format error |
| `10/10/2026` | Parse exception logged, then `01/01/1970` from the zero fallback | Format error |
| `1970-01-01` | `01/01/1970` from a successful parse that also returned zero | `01/01/1970` |
| `1500-02-29` | `29/02/1500` under the pre-cutover Julian calendar | Calendar error |
| `1582-10-10` | `20/10/1582` at the Gregorian cutover | `10/10/1582` |

The source can silently normalize impossible dates, ignore trailing text,
or give callers the same numeric result for successful and failed
parses. The Python tests use exact reference dates and an independent
`calendar.monthrange` validity oracle to enforce the strict contract.
Those source defects are intentionally corrected in this adaptation,
so the date suite uses ordinary regression assertions for them.

The category-partition suite records its choices and constraints in the
test module. Pairwise coverage is checked across the selected year,
month, and day values, including combinations expected to be rejected.
The 13 metamorphic cases exercise three relations within the supported
year range. Six verify calendar day shifts, four verify 400-year Gregorian
cycles, and three replace the month with a valid month while preserving the
day and year.

```bash
java scripts/DateHelperReference.java 2000-02-29 1900-02-29 2026-04-31 2026-1-1 2026-01-01junk 10/10/2026 1970-01-01 1500-02-29 1582-10-10
.venv/bin/python -m pytest -q tests/test_date*.py
```

## Results

The [final results](results/final_results/) contain the updated
[coverage report](results/final_results/coverage/summary.md),
[fixed-order mutation report](results/final_results/mutation/summary.md),
and [timing report](results/final_results/timing/summary.md).

| Suite | Coverage outcomes | Statement / branch coverage | Mutation and timing cases | Mutation score | Mean / median time (ms) |
|---|---|---|---:|---:|---:|
| Date Converter metamorphic | 13 passed | 66.67% / 50.00% | 13 | 15/27 (55.56%) | 194.184 / 194.071 |
| Complete | 121 passed, 3 xfailed | 100% / 100% | 119 | 123/131 (93.89%) | 260.852 / 260.490 |
| Refined complete | 128 passed, 3 xfailed | 100% / 100% | 126 | 127/131 (96.95%) | 263.497 / 262.576 |

The mutation score divides kills by all generated mutants. All 131 statuses
and each mutant's collected test order matched across three independent
complete runs. The Date Converter score was 27/27 in both complete suites.

Timing used 30 measured pytest processes per group after five warm-ups.
The values include startup, imports, collection, execution, and reporting.
The six technique-suite means were roughly twice the historical means
across both applications. These measurements do not isolate the runtime
effect of the three added cases. The timing report includes all eight
groups and links to the raw CSV and environment details.

## Reproducing the experiments

From the repository root, choose a new output directory. Run the commands
sequentially so mutation testing does not compete for CPU during timing.

```bash
out=results/final_results_repeat
.venv/bin/python scripts/run_structural_coverage.py --output "$out/coverage"
.venv/bin/python scripts/run_fixed_order_mutation_experiments.py --output "$out/mutation"
.venv/bin/python scripts/run_execution_timing.py --mutation-results "$out/mutation" --output "$out/timing"
.venv/bin/python scripts/verify_final_results.py "$out"
```

The coverage runs retain the three expected failures and the two pairwise
generation checks in the complete suites. Mutation and timing exclude
those five cases. Timing checks its selected node IDs against the current
mutation run. Mutmut 3.8.0 uses four workers, its original timeout defaults,
and a pytest hook that sorts each mutant's selected tests by full node ID.

Historical outputs are available in
[the source-based results](results/source_based/summary.md),
[the earlier fixed-order runs](results/fixed_order_mutation/README.md),
and [the legacy results](results/legacy/).
