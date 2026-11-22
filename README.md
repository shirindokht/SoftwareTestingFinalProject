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

Run mutation testing using the configuration in `pyproject.toml`:

```bash
python -m mutmut run
```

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
Metamorphic checks cover calendar day shifts and 400-year Gregorian
cycles within the supported year range.

```bash
java scripts/DateHelperReference.java 2000-02-29 1900-02-29 2026-04-31 2026-1-1 2026-01-01junk 10/10/2026 1970-01-01 1500-02-29 1582-10-10
.venv/bin/python -m pytest -q tests/test_date*.py
```

## Results

The [baseline structural coverage report](results/source_based/summary.md)
records 100% statement and 100% branch coverage across the two applications.
The [baseline mutation comparison](results/source_based/mutation/summary.md)
reports each technique separately. The [refined complete suite](results/source_based/refinement/summary.md)
had 125 passing tests and three expected failures. Its quadratic mutation
score rose from 95/104 (91.35%) to 98/104 (94.23%). The date converter
score was 27/27 (100%) in both complete mutation runs. Timeouts receive
zero kill credit and stay in the denominator.

### Final execution-time comparison

Each row summarizes 30 measured runs after five warm-ups. The six
baseline technique selections ran sequentially in a reproducibly shuffled
order using seed 465. Expected failures and pairwise generation checks
were excluded. Coverage and mutation instrumentation were disabled.

| Application | Technique | Tests | Mean (ms) | Median (ms) | SD (ms) | Min (ms) | Max (ms) | Mean/test (ms) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Quadratic | Pairwise | 9 | 86.109 | 85.230 | 4.962 | 83.569 | 112.042 | 9.568 |
| Quadratic | Category-partition | 19 | 87.279 | 87.142 | 0.961 | 85.926 | 89.740 | 4.594 |
| Quadratic | Metamorphic | 20 | 86.910 | 86.718 | 0.918 | 84.912 | 89.389 | 4.345 |
| Date Converter | Pairwise | 16 | 91.815 | 91.702 | 1.152 | 89.450 | 94.036 | 5.738 |
| Date Converter | Category-partition | 27 | 93.408 | 93.315 | 1.105 | 91.368 | 95.614 | 3.460 |
| Date Converter | Metamorphic | 10 | 89.217 | 89.093 | 1.031 | 87.123 | 90.845 | 8.922 |

Times were measured with `time.perf_counter()` around a fresh pytest
process on an Apple M4 MacBook Air with 16 GB RAM, macOS 26.5.2,
CPython 3.13.5, pytest 9.1.1, and AllPairSpy 2.5.1. SD is the sample
standard deviation. The measurements include process startup, imports,
collection, test execution, reporting, and exit. Mean per test divides
the suite mean by its case count and includes shared overhead.
Application-only runtime was outside the experiment.

See the [timing summary](results/source_based/timing/summary.md),
[raw timing CSV](results/source_based/timing/raw_measurements.csv), and
[environment details](results/source_based/timing/environment.txt).
Run from the repository root and choose a new output directory for each repeat.

```bash
.venv/bin/python -m pytest -q -rx tests/
.venv/bin/python scripts/run_execution_timing.py --output results/source_based/timing_repeat
```

The previous [coverage](results/legacy/coverage_results.md),
[mutation](results/legacy/mutation_results.md), and
[execution-time results](results/legacy/execution_times.md) are archived
in `results/legacy/`.
