"""Repeat the complete Mutmut run and compare it with the saved baseline."""

from collections import Counter
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import tomllib

import run_mutation_experiments as mutation
from experiment_test_selection import REFINED_TEST_FILES, REFINEMENT_TEST_FILE

BASELINE = mutation.OUTPUT
OUTPUT = mutation.ROOT / "results/source_based/refinement"


def mutmut_config(path):
    return tomllib.loads(path.read_text())["tool"]["mutmut"]


def main():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    mutation.invoke(mutation.ROOT, "pytest", "-q", "-r", "xX", *REFINED_TEST_FILES, log=OUTPUT / "pytest.txt")
    version = mutation.invoke(mutation.ROOT, "mutmut", "--version")
    baseline_version = (BASELINE / "tooling.txt").read_text().splitlines()[1]
    if version.strip() != baseline_version:
        raise RuntimeError(f"Baseline used {baseline_version}, found {version.strip()}")
    (OUTPUT / "tooling.txt").write_text(version)
    mutation.OUTPUT = OUTPUT
    with TemporaryDirectory(prefix="mutation-refinement-") as directory:
        workspace = Path(directory) / "workspace"
        inventory, statuses, selected = mutation.experiment(
            workspace, "complete", REFINED_TEST_FILES
        )
        if inventory != json.loads((BASELINE / "inventory.json").read_text()):
            raise RuntimeError("Generated mutant inventory differs from the baseline")
        current_config = mutmut_config(OUTPUT / "complete/pyproject.toml")
        baseline_config = mutmut_config(BASELINE / "complete/pyproject.toml")
        if current_config.pop("pytest_add_cli_args_test_selection") != list(REFINED_TEST_FILES):
            raise RuntimeError("Mutation configuration has the wrong refined selection")
        baseline_config.pop("pytest_add_cli_args_test_selection")
        if current_config != baseline_config:
            raise RuntimeError("Mutation settings beyond test selection differ from the baseline")
        (OUTPUT / "inventory.json").write_text(json.dumps(inventory, indent=2) + "\n")

        before_selected = set(mutation.NODEID.findall(
            (BASELINE / "complete/selection.txt").read_text()
        ))
        additions = set(mutation.NODEID.findall(mutation.invoke(
            workspace, "pytest", "--collect-only", "-q", REFINEMENT_TEST_FILE,
        )))
        if not additions or selected != before_selected | additions:
            raise RuntimeError("The selected tests differ beyond the refinement file")
        before = dict(
            line.strip().split(": ", 1)
            for line in (BASELINE / "complete/results.txt").read_text().splitlines()
        )
        if set(before) != set(statuses):
            raise RuntimeError("Before and after result IDs differ")
        with (OUTPUT / "remaining_diffs.txt").open("w") as report:
            for mutant, status in sorted(statuses.items()):
                if status != "killed":
                    report.write(mutation.invoke(workspace, "mutmut", "show", mutant) + "\n")

    lines = [
        "# Complete functional mutation experiment after refinement", "",
        "Repeat with `.venv/bin/python scripts/run_mutation_refinement.py`.",
        "The baseline and refinement use the same Mutmut version, mutation settings,",
        "mutant IDs, and generated-code hashes. Only the refinement cases were added",
        "to the functional test selection. Score is killed divided by all generated",
        "mutants. Timeouts remain in the denominator and receive no kill credit.", "",
        f"Complete functional test selection: {len(before_selected)} before, {len(selected)} after.",
        "", "| Module | Run | Total | Killed | Survived | Timeouts | Other | Score |",
        "|---|---|---:|---:|---:|---:|---:|---:|",
    ]
    for module in (*mutation.MODULES, "combined"):
        for label, results in (("before", before), ("after", statuses)):
            counts = Counter(
                status for mutant, status in results.items()
                if module == "combined" or mutant.startswith(f"app.{module}.")
            )
            total = counts.total()
            killed, survived, timeout = (counts[key] for key in ("killed", "survived", "timeout"))
            other = total - killed - survived - timeout
            lines.append(
                f"| {module} | {label} | {total} | {killed} | {survived} | {timeout} | "
                f"{other} | {killed / total:.2%} |"
            )
    lines.extend(["", "## Changed mutant outcomes", ""])
    lines.extend(
        f"- `{mutant}`: {before[mutant]} → {statuses[mutant]}"
        for mutant in sorted(statuses) if before[mutant] != statuses[mutant]
    )
    lines.extend(["", "See [survivor analysis](survivor_analysis.md) for interpretation.", ""])
    (OUTPUT / "summary.md").write_text("\n".join(lines))


if __name__ == "__main__":
    main()
