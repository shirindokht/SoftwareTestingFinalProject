# Source-based execution time

Times are end-to-end wall-clock milliseconds for a fresh pytest process.
They include process startup, Python and pytest imports, collection,
test execution, reporting and exit. Application-only time was not measured.
Mean per test divides the suite mean by its case count and includes shared overhead.

Each group used 5 warm-up runs and 30 measured runs. All eight groups ran
sequentially in a freshly shuffled order each round with seed 465. Warm-ups
are in the CSV and excluded from all summary statistics. SD is the sample
standard deviation. Test node IDs were checked against the current mutation run before timing.
Expected failures and pairwise generation checks were excluded from every group.

Pytest plugin autoloading and its cache provider were disabled for all runs.
The benchmark used neither coverage nor mutation instrumentation.
Short suites are sensitive to startup costs, operating-system scheduling,
and machine load. These results do not establish application-call performance.

| Application | Technique | Tests | Mean (ms) | Median (ms) | SD (ms) | Min (ms) | Max (ms) | Mean/test (ms) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Quadratic | Pairwise | 9 | 185.818 | 186.009 | 4.391 | 175.914 | 199.096 | 20.646 |
| Quadratic | Category-partition | 19 | 188.347 | 188.660 | 5.801 | 178.279 | 204.192 | 9.913 |
| Quadratic | Metamorphic | 20 | 187.440 | 187.582 | 4.106 | 179.439 | 194.252 | 9.372 |
| Date Converter | Pairwise | 16 | 198.655 | 199.184 | 3.967 | 184.899 | 204.196 | 12.416 |
| Date Converter | Category-partition | 27 | 201.285 | 201.258 | 4.120 | 190.930 | 207.726 | 7.455 |
| Date Converter | Metamorphic | 13 | 194.184 | 194.071 | 4.241 | 181.292 | 201.693 | 14.937 |
| Both | Complete | 119 | 260.852 | 260.490 | 6.199 | 245.453 | 278.516 | 2.192 |
| Both | Refined complete | 126 | 263.497 | 262.576 | 7.890 | 252.797 | 292.239 | 2.091 |

See [raw measurements](raw_measurements.csv) and [environment](environment.txt).
Use a new output directory when repeating the experiment.

```bash
.venv/bin/python scripts/run_execution_timing.py --mutation-results results/final_results/mutation --output results/timing_repeat
```
