# Execution-Time Analysis

## Initial Measurements

| Technique | Tests | Pytest Time (s) | Total Time (s) |
|---|---|---|---|
| Pairwise | 25 | 0.02 | 0.211 |
| Category-Partition | 19 | 0.01 | 0.211 |
| Metamorphic | 18 | 0.01 | 0.203 |

All tests passed.

Measurements were collected using pytest and
the terminal time command.

These are single-run results. Repeated measurements
are needed for a reliable performance comparison.


## Repeated Execution-Time Measurements

Each testing technique was executed 10 times.

| Technique | Average (s) | Median (s) |
|---|---|---|
| Pairwise | 0.111 | 0.106 |
| Category-Partition | 0.103 | 0.103 |
| Metamorphic | 0.104 | 0.103 |

The measurements include Python and Pytest startup time.

Category-Partition had the lowest average time,
but the differences between techniques were small.

Raw measurements are saved in:
results/repeated_execution_times.csv