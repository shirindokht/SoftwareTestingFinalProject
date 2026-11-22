# Source-based execution time

Times are end-to-end wall-clock milliseconds for a fresh pytest process.
They include process startup, Python and pytest imports, collection,
test execution, reporting and exit. Application-only time was not measured.
Mean per test divides the suite mean by its case count and includes shared overhead.

Each group used 5 warm-up runs and 30 measured runs. All six groups ran
sequentially in a freshly shuffled order each round with seed 465. Warm-ups
are in the CSV and excluded from all summary statistics. SD is the sample
standard deviation. Baseline test node IDs were checked before timing.
Expected failures, pairwise generation checks, direct tests, and refinement
tests were outside the timed selections.

Pytest plugin autoloading and its cache provider were disabled for all runs.
The benchmark used neither coverage nor mutation instrumentation.
Short suites are sensitive to startup costs, operating-system scheduling,
and machine load. These results do not establish application-call performance.

| Application | Technique | Tests | Mean (ms) | Median (ms) | SD (ms) | Min (ms) | Max (ms) | Mean/test (ms) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Quadratic | Pairwise | 9 | 86.109 | 85.230 | 4.962 | 83.569 | 112.042 | 9.568 |
| Quadratic | Category-partition | 19 | 87.279 | 87.142 | 0.961 | 85.926 | 89.740 | 4.594 |
| Quadratic | Metamorphic | 20 | 86.910 | 86.718 | 0.918 | 84.912 | 89.389 | 4.345 |
| Date Converter | Pairwise | 16 | 91.815 | 91.702 | 1.152 | 89.450 | 94.036 | 5.738 |
| Date Converter | Category-partition | 27 | 93.408 | 93.315 | 1.105 | 91.368 | 95.614 | 3.460 |
| Date Converter | Metamorphic | 10 | 89.217 | 89.093 | 1.031 | 87.123 | 90.845 | 8.922 |

See [raw measurements](raw_measurements.csv) and [environment](environment.txt).
Use a new output directory when repeating the experiment.

```bash
.venv/bin/python scripts/run_execution_timing.py --output results/source_based/timing_repeat
```
