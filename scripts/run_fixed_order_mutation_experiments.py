"""Run every baseline and the refinement with a fixed pytest test order."""

import argparse
from collections import Counter
from datetime import datetime
from importlib.metadata import version
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import run_mutation_experiments as mutation
from experiment_test_selection import (
    DATE_METAMORPHIC_FILE, REFINED_TEST_FILES, REFINEMENT_TEST_FILE, verify_date_metamorphic,
)


def write_json(path, data):
    path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if version("mutmut") != "3.8.0":
        raise RuntimeError("This experiment requires Mutmut 3.8.0")
    output = args.output or (mutation.ROOT / "results/fixed_order_mutation"
              / datetime.now().astimezone().strftime("%Y%m%dT%H%M%S.%f%z"))
    if output.exists():
        parser.error(f"output already exists: {output}")
    output.mkdir(parents=True)
    print(f"Saving fixed-order results to {output}", flush=True)
    reference = None
    baseline_tests = None
    runs = {}
    selections = {
        "complete-1": mutation.SELECTIONS["complete"],
        "complete-2": mutation.SELECTIONS["complete"],
        "complete-3": mutation.SELECTIONS["complete"],
        **{name: files for name, files in mutation.SELECTIONS.items() if name != "complete"},
        "refined": REFINED_TEST_FILES,
    }
    for name, selection in selections.items():
        print(f"Running {name}", flush=True)
        with TemporaryDirectory(prefix="fixed-order-mutation-") as directory:
            inventory, statuses, selected = mutation.experiment(
                Path(directory) / "workspace", name, selection, output=output, fixed_order=True,
            )
        if DATE_METAMORPHIC_FILE in selection:
            verify_date_metamorphic(selected)
        if "not checked" in statuses.values():
            raise RuntimeError(f"Unchecked mutants in {name}")
        if reference is None:
            reference = inventory
            baseline_tests = selected
        if inventory != reference:
            raise RuntimeError(f"Mutant inventory differs in {name}")
        if name.startswith("complete-") and selected != baseline_tests:
            raise RuntimeError(f"Complete test selection differs in {name}")
        if name == "refined":
            additions = selected - baseline_tests
            if not baseline_tests <= selected or not additions or not all(
                node.startswith(f"{REFINEMENT_TEST_FILE}::") for node in additions
            ):
                raise RuntimeError("Unexpected refinement selection")
        runs[name] = statuses, len(selected)

    complete = [runs[f"complete-{number}"][0] for number in range(1, 4)]
    changes = {}
    for mutant in sorted(complete[0]):
        sequence = [statuses[mutant] for statuses in complete]
        if len(set(sequence)) > 1:
            changes[mutant] = sequence
    reference_order = (output / "complete-1/test-order.json").read_bytes()
    if any((output / f"complete-{number}/test-order.json").read_bytes() != reference_order
           for number in (2, 3)):
        raise RuntimeError("Per-mutant complete collection order differs across repetitions")

    write_json(output / "inventory.json", reference)
    write_json(output / "complete-status-changes.json", changes)
    lines = [
        "# Fixed-order mutation experiments", "",
        f"Mutmut {version('mutmut')}, pytest {version('pytest')}. Four workers and original timeout defaults.",
        "Every run used a fresh workspace and ascending pytest node ID order.",
        "", f"Status changes across the three complete repetitions: **{len(changes)} of {len(complete[0])}**.",
        "The collected test sequence for each mutant matched across all three complete repetitions.",
        "", "Score = killed / all generated mutants.", "",
        "| Suite | Tests | Scope | Killed | Survived | Timeout | Other | Score |",
        "|---|---:|---|---:|---:|---:|---:|---:|",
    ]
    for name, (statuses, tests) in runs.items():
        for scope in (*mutation.MODULES, "combined"):
            counts = Counter(status for mutant, status in statuses.items()
                             if scope == "combined" or mutant.startswith(f"app.{scope}."))
            killed, survived, timeout = (counts[key] for key in ("killed", "survived", "timeout"))
            total = counts.total()
            lines.append(f"| {name} | {tests} | {scope} | {killed} | {survived} | {timeout} | "
                         f"{total - killed - survived - timeout} | {killed / total:.2%} |")
    lines += ["", "Every run records all mutant IDs and statuses in `results.txt` and "
              "the per-mutant pytest collection in `test-order.json`."]
    (output / "summary.md").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
