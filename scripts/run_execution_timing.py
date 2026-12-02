"""Measure end-to-end pytest wall time for technique and complete suites."""

import argparse
from collections import defaultdict
import csv
import json
from importlib.metadata import version
import os
from pathlib import Path
import platform
import random
import re
import statistics
import subprocess
import sys
import time

from experiment_test_selection import (
    BASELINE_TEST_FILES, DATE_METAMORPHIC_FILE, REFINED_TEST_FILES, verify_date_metamorphic,
)
from run_mutation_experiments import FILTER, NODEID

ROOT = Path(__file__).resolve().parent.parent
TECHNIQUES = (
    ("pairwise", "Pairwise"),
    ("category", "Category-partition"),
    ("metamorphic", "Metamorphic"),
)
APPLICATIONS = (("quadratic", "Quadratic"), ("date", "Date Converter"))
WARMUPS = 5
TRIALS = 30
SEED = 465


def pytest_environment():
    env = {
        name: value for name, value in os.environ.items()
        if not name.startswith(("PYTEST_", "COV_CORE_", "COVERAGE_"))
    }
    env.update(PYTEST_DISABLE_PLUGIN_AUTOLOAD="1", PYTHONHASHSEED="0")
    return env


def run(command, env):
    return subprocess.run(
        command, cwd=ROOT, env=env, text=True, stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    )


def checked_output(result):
    if result.returncode:
        raise RuntimeError(result.stdout)
    return result.stdout


def platform_output(*command):
    result = subprocess.run(command, capture_output=True, text=True)
    return result.stdout.strip() if result.returncode == 0 else ""


def environment_report():
    lines = [
        f"Architecture: {platform.machine()}",
        f"Kernel: {platform.system()} {platform.release()}",
        f"Python: {platform.python_implementation()} {platform.python_version()}",
        f"Logical CPUs visible to Python: {os.cpu_count()}",
    ]
    if platform.system() == "Darwin":
        lines.extend(platform_output("sw_vers").splitlines())
        hardware = platform_output("system_profiler", "SPHardwareDataType", "-detailLevel", "mini")
        labels = ("Model Name:", "Model Identifier:", "Chip:", "Total Number of Cores:", "Memory:")
        lines.extend(line.strip() for line in hardware.splitlines() if line.strip().startswith(labels))
    else:
        lines.append(f"Operating system: {platform.platform()}")
        lines.append(f"Processor: {platform.processor() or 'unavailable'}")
    for package in ("pytest", "allpairspy", "pytest-cov", "coverage", "mutmut"):
        lines.append(f"{package}: {version(package)}")
    return "\n".join(lines) + "\n"


def selections(env, mutation_results):
    commands = {}
    counts = {}
    groups = []
    for prefix, application in APPLICATIONS:
        for suffix, technique in TECHNIQUES:
            source = f"tests/test_{prefix}_{suffix}.py"
            groups.append(((application, technique), (source,), suffix))
    groups.extend([
        (("Both", "Complete"), BASELINE_TEST_FILES, "complete-1"),
        (("Both", "Refined complete"), REFINED_TEST_FILES, "refined"),
    ])
    observed = {}
    for key, sources, mutation_run in groups:
        command = [
            sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider",
            *sources, "-k", FILTER,
        ]
        selected = set(NODEID.findall(checked_output(run(command + ["--collect-only"], env))))
        if DATE_METAMORPHIC_FILE in sources:
            verify_date_metamorphic(selected)
        recorded = (mutation_results / mutation_run / "selection.txt").read_text()
        expected = {
            node for node in NODEID.findall(recorded)
            if node.partition("::")[0] in sources
        }
        if not expected or selected != expected:
            raise RuntimeError(f"Mutation selection mismatch for {key}: {selected ^ expected}")
        commands[key], counts[key] = command, len(selected)
        observed[" / ".join(key)] = sorted(selected)
    return commands, counts, observed


def measure(output, commands, counts, env):
    samples = defaultdict(list)
    rng = random.Random(SEED)
    with (output / "raw_measurements.csv").open("x", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(("phase", "round", "position", "application", "technique", "tests", "elapsed_seconds"))
        for phase, rounds in (("warmup", WARMUPS), ("measured", TRIALS)):
            for round_number in range(1, rounds + 1):
                order = list(commands)
                rng.shuffle(order)
                for position, key in enumerate(order, start=1):
                    start = time.perf_counter()
                    result = run(commands[key], env)
                    elapsed = time.perf_counter() - start
                    result_text = checked_output(result)
                    if not re.search(rf"^{counts[key]} passed(?:, \d+ deselected)? in ", result_text, re.MULTILINE):
                        raise RuntimeError(f"Unexpected pytest outcome for {key}:\n{result_text}")
                    writer.writerow((phase, round_number, position, *key, counts[key], f"{elapsed:.9f}"))
                    if phase == "measured":
                        samples[key].append(float(f"{elapsed:.9f}"))
    return samples


def write_summary(output, counts, samples):
    lines = [
        "# Source-based execution time",
        "",
        "Times are end-to-end wall-clock milliseconds for a fresh pytest process.",
        "They include process startup, Python and pytest imports, collection,",
        "test execution, reporting and exit. Application-only time was not measured.",
        "Mean per test divides the suite mean by its case count and includes shared overhead.",
        "",
        "Each group used 5 warm-up runs and 30 measured runs. All eight groups ran",
        "sequentially in a freshly shuffled order each round with seed 465. Warm-ups",
        "are in the CSV and excluded from all summary statistics. SD is the sample",
        "standard deviation. Test node IDs were checked against the current mutation run before timing.",
        "Expected failures and pairwise generation checks were excluded from every group.",
        "",
        "Pytest plugin autoloading and its cache provider were disabled for all runs.",
        "The benchmark used neither coverage nor mutation instrumentation.",
        "Short suites are sensitive to startup costs, operating-system scheduling,",
        "and machine load. These results do not establish application-call performance.",
        "",
        "| Application | Technique | Tests | Mean (ms) | Median (ms) | SD (ms) | Min (ms) | Max (ms) | Mean/test (ms) |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for key, count in counts.items():
        values = samples[key]
        mean = statistics.mean(values)
        stats = (mean, statistics.median(values), statistics.stdev(values), min(values), max(values), mean / count)
        lines.append(
            "| " + " | ".join((*key, str(count), *(f"{value * 1000:.3f}" for value in stats))) + " |"
        )
    lines.extend([
        "",
        "See [raw measurements](raw_measurements.csv) and [environment](environment.txt).",
        "Use a new output directory when repeating the experiment.",
        "",
        "```bash",
        ".venv/bin/python scripts/run_execution_timing.py --mutation-results results/final_results/mutation --output results/timing_repeat",
        "```",
        "",
    ])
    (output / "summary.md").write_text("\n".join(lines))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--mutation-results", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        parser.error(f"output already exists: {args.output}. Choose a new directory with --output.")
    env = pytest_environment()
    commands, counts, observed = selections(env, args.mutation_results)
    args.output.mkdir(parents=True)
    (args.output / "selection.json").write_text(json.dumps(observed, indent=2) + "\n")
    (args.output / "environment.txt").write_text(environment_report())
    samples = measure(args.output, commands, counts, env)
    write_summary(args.output, counts, samples)
    print(f"Saved {sum(map(len, samples.values()))} measured runs to {args.output}")


if __name__ == "__main__":
    main()
