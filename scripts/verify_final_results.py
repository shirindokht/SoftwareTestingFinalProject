"""Check the final experiment tables against the stored raw artifacts."""

import argparse
from collections import Counter
import csv
import json
from pathlib import Path
from statistics import mean, median, stdev
import xml.etree.ElementTree as ET

from experiment_test_selection import verify_date_metamorphic
from run_mutation_experiments import NODEID


def rows(directory):
    lines = (directory / "summary.md").read_text().splitlines()
    return [line.strip("|").split(" | ") for line in lines if line.startswith("| ")]


def require_equal(actual, expected, context):
    if actual != expected:
        raise RuntimeError(f"{context}: {actual!r} != {expected!r}")


def verify_coverage(directory):
    slugs = (
        "complete", "refined", "quadratic_pairwise", "quadratic_category", "quadratic_metamorphic",
        "date_converter_pairwise", "date_converter_category", "date_converter_metamorphic",
        "pairwise_verification",
    )
    data_rows = [row for row in rows(directory) if row[0].strip().isdigit() or row[1].strip().isdigit()]
    for slug, row in zip(slugs, data_rows, strict=True):
        cases = list(ET.parse(directory / f"{slug}.xml").iter("testcase"))
        skipped = [case.find("skipped") for case in cases if case.find("skipped") is not None]
        xfailed = sum(item.get("type") == "pytest.xfail" for item in skipped)
        failed = sum(case.find("failure") is not None or case.find("error") is not None for case in cases)
        counts = [len(cases), len(cases) - len(skipped) - failed, xfailed, failed, len(skipped) - xfailed]
        fields = row if slug == "pairwise_verification" else row[1:]
        require_equal([int(cell) for cell in fields[:5]], counts, slug)
        if slug == "pairwise_verification":
            continue
        totals = json.loads((directory / f"{slug}.json").read_text())["totals"]
        lines, statements = totals["covered_lines"], totals["num_statements"]
        covered, branches = totals["covered_branches"], totals["num_branches"]
        expected = [
            f"{n}/{d} ({n / d:.2%})"
            for n, d in ((lines, statements), (covered, branches), (lines + covered, statements + branches))
        ]
        require_equal([cell.strip() for cell in fields[5:8]], expected, slug)


def verify_mutation(directory):
    runs = {}
    for path in directory.glob("*/results.txt"):
        statuses = dict(line.strip().split(": ", 1) for line in path.read_text().splitlines())
        audit = json.loads(path.with_name("test-order.json").read_text())
        require_equal(set(audit), {key for key in statuses if statuses[key] != "no tests"}, path)
        for mutant, order in audit.items():
            require_equal(order, sorted(order), mutant)
        selected = set(NODEID.findall(path.with_name("selection.txt").read_text()))
        if path.parent.name.startswith("complete-") or path.parent.name in {"refined", "metamorphic"}:
            verify_date_metamorphic(selected)
        runs[path.parent.name] = statuses, selected, audit
    require_equal(set(runs), {"complete-1", "complete-2", "complete-3", "pairwise", "category",
                              "metamorphic", "refined"}, "mutation runs")
    baseline, selected, audit = runs["complete-1"]
    for name, (statuses, _, _) in runs.items():
        require_equal(set(statuses), set(baseline), f"{name} inventory")
    for name in ("complete-2", "complete-3"):
        require_equal(runs[name][1:], (selected, audit), f"{name} selection and order")
    changes = {
        mutant: sequence for mutant in baseline
        if len(set(sequence := [runs[f"complete-{n}"][0][mutant] for n in range(1, 4)])) > 1
    }
    recorded = json.loads((directory / "complete-status-changes.json").read_text())
    require_equal(recorded, changes, "complete status changes")

    verified = set()
    for suite, tests, scope, *cells in rows(directory)[1:]:
        suite = suite.strip()
        statuses, selected, _ = runs[suite]
        counts = Counter(value for key, value in statuses.items()
                         if scope == "combined" or key.startswith(f"app.{scope}."))
        total = counts.total()
        expected = [counts[status] for status in ("killed", "survived", "timeout")]
        expected.append(total - sum(expected))
        require_equal(int(tests), len(selected), suite)
        require_equal(cells[-1].strip(), f"{counts['killed'] / total:.2%}", (suite, scope))
        require_equal(list(map(int, cells[:-1])), expected, (suite, scope))
        verified.add((suite, scope))
    require_equal(verified, {(suite, scope) for suite in runs
                             for scope in ("quadratic", "date_converter", "combined")}, "mutation rows")


def verify_timing(directory):
    selected = json.loads((directory / "selection.json").read_text())
    with (directory / "raw_measurements.csv").open(newline="") as file:
        samples = list(csv.DictReader(file))
    groups = set()
    for application, suite, count, *cells in rows(directory)[1:]:
        application = application.strip()
        group = f"{application} / {suite}"
        groups.add(group)
        subset = [row for row in samples if (row["application"], row["technique"]) == (application, suite)]
        require_equal(Counter(row["phase"] for row in subset), {"warmup": 5, "measured": 30}, group)
        require_equal({int(row["tests"]) for row in subset}, {int(count)}, group)
        require_equal(len(selected[group]), int(count), group)
        values = [float(row["elapsed_seconds"]) for row in subset if row["phase"] == "measured"]
        average = mean(values)
        stats = average, median(values), stdev(values), min(values), max(values), average / int(count)
        require_equal([cell.strip() for cell in cells], [f"{value * 1000:.3f}" for value in stats], group)
        if group == "Date Converter / Metamorphic" or application == "Both":
            verify_date_metamorphic(selected[group])
    require_equal(groups, set(selected), "timing rows")
    require_equal(len(samples), len(groups) * 35, "timing sample count")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results", type=Path)
    args = parser.parse_args()
    verify_coverage(args.results / "coverage")
    verify_mutation(args.results / "mutation")
    verify_timing(args.results / "timing")
    print("Verified coverage and pytest counts, all mutant status comparisons and scores, and all timing statistics.")


if __name__ == "__main__":
    main()
