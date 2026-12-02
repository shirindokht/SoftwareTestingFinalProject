"""Run independent pytest-cov experiments and write their measured results."""

import argparse
import json
import os
from pathlib import Path
import shlex
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

from experiment_test_selection import (
    BASELINE_TEST_FILES, DATE_METAMORPHIC_FILE, REFINED_TEST_FILES, verify_date_metamorphic,
)

ROOT = Path(__file__).resolve().parent.parent
VERIFICATION = "test_selected_parameter_pairs_are_covered"


def run(output, slug, selection, temporary, target=None):
    junit = output / f"{slug}.xml"
    command = [
        sys.executable, "-m", "pytest", "-q", "-r", "xXfEs",
        *selection, "--junitxml", str(junit),
    ]
    report = output / f"{slug}.json"
    if target:
        command.extend([
            f"--cov={target}", "--cov-branch", "--cov-report=term-missing",
            f"--cov-report=json:{report}",
        ])

    result = subprocess.run(
        command, cwd=ROOT, text=True, stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        env={**os.environ, "COVERAGE_FILE": str(temporary / ".coverage")},
    )
    junit_option = command.index("--junitxml")
    log_command = command[:junit_option] + command[junit_option + 2:]
    display_command = [".venv/bin/python", *log_command[1:]]
    (output / f"{slug}.txt").write_text(
        f"$ {shlex.join(display_command)}\n\n{result.stdout}"
    )
    print(f"{slug}: pytest exit {result.returncode}")
    result.check_returncode()

    passed = xfailed = failed = skipped = 0
    cases = list(ET.parse(junit).iter("testcase"))
    if DATE_METAMORPHIC_FILE in selection:
        verify_date_metamorphic(
            f"{DATE_METAMORPHIC_FILE}::{case.get('name')}"
            for case in cases
            if case.get("classname") == "tests.test_date_metamorphic"
            and all(case.find(tag) is None for tag in ("failure", "error", "skipped"))
        )
    for case in cases:
        skip = case.find("skipped")
        if case.find("failure") is not None or case.find("error") is not None:
            failed += 1
        elif skip is None:
            passed += 1
        elif skip.get("type") == "pytest.xfail":
            xfailed += 1
        else:
            skipped += 1
    data = json.loads(report.read_text()) if target else None
    return (passed, xfailed, failed, skipped), data


def ratio(covered, total):
    if not total:
        return "N/A"
    return f"{covered}/{total} ({covered / total:.2%})"


def coverage_row(name, outcomes, data):
    totals = data["totals"]
    statements = totals["num_statements"]
    covered = totals["covered_lines"]
    branches = totals["num_branches"]
    covered_branches = totals["covered_branches"]

    missing_lines = []
    missing_branches = []
    for path, file_data in data["files"].items():
        lines = file_data["missing_lines"]
        arcs = file_data["missing_branches"]
        if lines:
            missing_lines.append(f"`{path}` " + ", ".join(map(str, lines)))
        if arcs:
            missing_branches.append(
                f"`{path}` " + ", ".join(f"{start}→{end}" for start, end in arcs)
            )

    passed, xfailed, failed, skipped = outcomes
    cells = [
        name, sum(outcomes), passed, xfailed, failed, skipped,
        ratio(covered, statements), ratio(covered_branches, branches),
        ratio(covered + covered_branches, statements + branches),
        "; ".join(missing_lines) or "None",
        "; ".join(missing_branches) or "None",
    ]
    return "| " + " | ".join(map(str, cells)) + " |"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    output = args.output.resolve()
    if output.exists():
        parser.error(f"output already exists: {output}")
    output.mkdir(parents=True)
    with tempfile.TemporaryDirectory(prefix="structural-coverage-") as directory:
        temporary = Path(directory)
        full, full_data = run(output, "complete", BASELINE_TEST_FILES, temporary, "app")
        refined, refined_data = run(output, "refined", REFINED_TEST_FILES, temporary, "app")
        rows = [
            coverage_row("Both applications · Complete suite", full, full_data),
            coverage_row("Both applications · Refined complete suite", refined, refined_data),
        ]
        unexpected_failures = full[2] + refined[2]
        for application, test_prefix in (("quadratic", "quadratic"), ("date_converter", "date")):
            for suffix, technique in (
                ("pairwise", "Pairwise"),
                ("category", "Category-partition"),
                ("metamorphic", "Metamorphic"),
            ):
                selection = [f"tests/test_{test_prefix}_{suffix}.py"]
                if suffix == "pairwise":
                    selection.extend(["-k", f"not {VERIFICATION}"])
                outcomes, data = run(
                    output,
                    f"{application}_{suffix}", selection, temporary, f"app.{application}"
                )
                unexpected_failures += outcomes[2]
                label = application.replace("_", " ").capitalize()
                rows.append(coverage_row(f"{label} · {technique}", outcomes, data))

        verification, _ = run(
            output,
            "pairwise_verification",
            ["tests/test_quadratic_pairwise.py", "tests/test_date_pairwise.py", "-k", VERIFICATION],
            temporary,
        )

    summary = [
        "# Source-based structural coverage",
        "",
        "Repeat from the repository root with `.venv/bin/python scripts/run_structural_coverage.py --output results/coverage_repeat`.",
        "Each coverage run uses pytest-cov with branch measurement enabled and fresh coverage data.",
        "Statement and branch percentages use their respective counts. Combined coverage divides",
        "the sum of covered statements and branches by the sum of measurable statements and branches.",
        "Both complete runs include expected-failure paths and both pairwise generation verification tests.",
        "Each technique run measures only its application module. Pairwise technique counts include",
        "generated application cases. The two generation verification tests also run independently.",
        "Negative branch endpoints denote exits from the scope starting at the corresponding line.",
        "The date converter's exception handler appears in statement coverage. Coverage.py does",
        "not count the try-to-except transition as a separate branch in this module.",
        "",
        "| Application and run | Selected | Passed | Xfailed | Unexpected failures or errors | Skipped | Statements | Branches | Combined | Missing statements | Uncovered branches |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|",
        *rows,
        "",
        "## Pairwise generation verification",
        "",
        "| Selected | Passed | Xfailed | Unexpected failures or errors | Skipped |",
        "|---:|---:|---:|---:|---:|",
        "| " + " | ".join(map(str, (sum(verification), *verification))) + " |",
        "",
    ]
    (output / "summary.md").write_text("\n".join(summary))
    return int(bool(unexpected_failures or verification[2]))


if __name__ == "__main__":
    sys.exit(main())
