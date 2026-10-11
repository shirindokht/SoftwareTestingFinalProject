import subprocess
import sys
import time
import csv
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

groups = {
    "Pairwise": [
        "tests/test_quadratic_pairwise.py",
        "tests/test_date_pairwise.py"
    ],
    "Category-Partition": [
        "tests/test_quadratic_category.py",
        "tests/test_date_category.py"
    ],
    "Metamorphic": [
        "tests/test_quadratic_metamorphic.py",
        "tests/test_date_metamorphic.py"
    ]
}

results = []

for run in range(1, 11):
    for name, files in groups.items():
        start = time.perf_counter()

        result = subprocess.run(
            [sys.executable, "-m", "pytest", "-q", *files],
            cwd=ROOT,
            capture_output=True,
            text=True
        )

        elapsed = time.perf_counter() - start

        if result.returncode != 0:
            print(result.stdout, result.stderr)
            sys.exit("Tests failed!")

        results.append([name, run, elapsed])
        print(f"{name} - Run {run}: {elapsed:.3f}s")

output = ROOT / "results" / "repeated_execution_times.csv"

with open(output, "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["Technique", "Run", "Time_seconds"])
    writer.writerows(results)

print("\nFINAL RESULTS")

for name in groups:
    times = [r[2] for r in results if r[0] == name]
    print(
        f"{name}: Average = {statistics.mean(times):.3f}s, "
        f"Median = {statistics.median(times):.3f}s"
    )