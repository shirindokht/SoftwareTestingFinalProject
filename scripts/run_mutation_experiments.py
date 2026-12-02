"""Repeat the source-based Mutmut experiments in fresh temporary workspaces."""

from collections import Counter
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

from experiment_test_selection import BASELINE_TEST_FILES, DATE_METAMORPHIC_FILE

ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "results/source_based/mutation"
MODULES = ("date_converter", "quadratic")
SELECTIONS = {
    "pairwise": ["tests/test_date_pairwise.py", "tests/test_quadratic_pairwise.py"],
    "category": ["tests/test_date_category.py", "tests/test_quadratic_category.py"],
    "metamorphic": [DATE_METAMORPHIC_FILE, "tests/test_quadratic_metamorphic.py"],
    "complete": BASELINE_TEST_FILES,
}
EXCLUDED = (
    "test_selected_parameter_pairs_are_covered",
    "test_zero_constant_mathematical_roots",
    "test_tiny_discriminant_mathematical_roots",
)
FILTER = "not (" + " or ".join(EXCLUDED) + ")"
STATUSES = (
    "killed", "survived", "no tests", "not checked", "timeout", "skipped",
    "suspicious", "check was interrupted by user", "segfault", "caught by type check",
)
NODEID = re.compile(r"^tests/.+::.+$", re.MULTILINE)


def invoke(workspace, tool, *args, log=None):
    result = subprocess.run(
        [sys.executable, "-m", tool, *args], cwd=workspace,
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
        env={**os.environ, "PYTHONHASHSEED": "0", "NO_COLOR": "1"},
    )
    if log:
        log.write_text(result.stdout)
    if result.returncode:
        print(result.stdout)
        result.check_returncode()
    return result.stdout


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def experiment(workspace, name, selection, *, output=None, fixed_order=False):
    raw = (OUTPUT if output is None else output) / name
    raw.mkdir(exist_ok=True)
    for directory in ("app", "tests"):
        shutil.copytree(ROOT / directory, workspace / directory, ignore=shutil.ignore_patterns("__pycache__"))
    pytest_args = ["-k", FILTER]
    plugin_config = ""
    if fixed_order:
        plugin = ROOT / "scripts/fixed_mutation_order.py"
        shutil.copyfile(plugin, workspace / plugin.name)
        pytest_args.extend(["-p", plugin.stem])
        plugin_config = f'also_copy = {json.dumps([plugin.name])}\n'
    config = (
        '[tool.mutmut]\nsource_paths = ["app/"]\nmutate_only_covered_lines = false\n'
        + plugin_config
        + f'pytest_add_cli_args = {json.dumps(pytest_args)}\n'
        f'pytest_add_cli_args_test_selection = {json.dumps(selection)}\n'
    )
    (workspace / "pyproject.toml").write_text(config)
    (raw / "pyproject.toml").write_text(config)

    collected = invoke(
        workspace, "pytest", "--collect-only", "-q", *selection, *pytest_args,
        log=raw / "selection.txt",
    )
    selected = set(NODEID.findall(collected))
    if not selected or any(excluded in node for excluded in EXCLUDED for node in selected):
        raise RuntimeError(f"Invalid test selection for {name}")

    invoke(workspace, "mutmut", "run", "--max-children", "4", log=raw / "run.txt")
    results = invoke(workspace, "mutmut", "results", "--all", "true", log=raw / "results.txt")
    statuses = dict(line.strip().split(": ", 1) for line in results.splitlines() if line.strip())
    invoke(workspace, "mutmut", "export-cicd-stats")
    shutil.copyfile(workspace / "mutants/mutmut-cicd-stats.json", raw / "mutmut-cicd-stats.json")

    stats_path = workspace / "mutants/mutmut-stats.json"
    stats = json.loads(stats_path.read_text())
    observed = set(stats["duration_by_test"])
    if observed != selected:
        raise RuntimeError(f"Mutmut used different tests for {name}: {observed ^ selected}")
    for function, tests in stats["tests_by_mangled_function_name"].items():
        module = function.split(".")[1]
        prefix = "tests/test_date_" if module == "date_converter" else "tests/test_quadratic"
        if not all(test.startswith(prefix) for test in tests):
            raise RuntimeError(f"Cross-application test association for {function} in {name}")
    shutil.copyfile(stats_path, raw / "mutmut-stats.json")

    fingerprints = {}
    for module in MODULES:
        generated = workspace / f"mutants/app/{module}.py"
        meta = generated.with_suffix(".py.meta")
        shutil.copyfile(meta, raw / f"{module}.meta.json")
        keys = sorted(json.loads(meta.read_text())["exit_code_by_key"])
        if not keys or keys != sorted(key for key in statuses if key.startswith(f"app.{module}.")):
            raise RuntimeError(f"Mutant inventory mismatch for {module} in {name}")
        fingerprints[module] = {"generated_sha256": digest(generated), "ids": keys}
    if fixed_order:
        verify_fixed_order(workspace, raw, stats, statuses)
    return fingerprints, statuses, selected


def verify_fixed_order(workspace, raw, stats, statuses):
    files = (workspace / "mutants/fixed-order-audit").glob("*.json")
    observed = {path.stem: json.loads(path.read_text()) for path in files}
    associations = stats["tests_by_mangled_function_name"]
    expected = {
        mutant: sorted(associations[mutant.rsplit("__mutmut_", 1)[0]])
        for mutant, status in statuses.items() if status != "no tests"
    }
    if not expected or observed != expected:
        mismatches = sorted(key for key in observed.keys() | expected.keys()
                            if observed.get(key) != expected.get(key))
        raise RuntimeError(f"Unexpected per-mutant pytest collection order: {mismatches}")
    (raw / "test-order.json").write_text(json.dumps(observed, sort_keys=True) + "\n")


def write_summary(runs):
    lines = [
        "# Source-based mutation testing", "",
        "Repeat with `.venv/bin/python scripts/run_mutation_experiments.py`.",
        "Each suite starts from fresh app and test copies and an empty Mutmut cache.",
        "The generated module hashes and mutant IDs match across all four suites.",
        "The complete selection excludes three expected failures and both pairwise",
        "generation checks. Each experiment's executed test IDs are checked against",
        "its pytest collection.", "",
        "Score = killed / all generated mutants. Every mutant remains in the denominator.",
        "Timeouts, mutants with no associated tests, and all other non-kill statuses",
        "receive no kill credit. No equivalent mutants were removed.", "",
        "| Application | Suite | Tests | Total | Killed | Survived | No tests | Not checked | Timeout | Skipped | Suspicious | Interrupted | Segfault | Type check | Score |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for module in MODULES:
        prefix = "date" if module == "date_converter" else module
        for name, (statuses, selected) in runs.items():
            counts = Counter(value for key, value in statuses.items() if key.startswith(f"app.{module}."))
            if set(counts) - set(STATUSES):
                raise RuntimeError(f"Unexpected statuses: {set(counts) - set(STATUSES)}")
            total = counts.total()
            tests = sum(
                node.startswith((f"tests/test_{prefix}_", f"tests/test_{prefix}.py::"))
                for node in selected
            )
            values = [module, name, tests, total, *(counts[status] for status in STATUSES),
                      f"{counts['killed'] / total:.2%}"]
            lines.append("| " + " | ".join(map(str, values)) + " |")
    (OUTPUT / "summary.md").write_text("\n".join(lines) + "\n")


def main():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    version = invoke(ROOT, "mutmut", "--version")
    (OUTPUT / "tooling.txt").write_text(
        f"Python {sys.version.split()[0]}\n" + version
        + invoke(ROOT, "mutmut", "run", "--help")
        + invoke(ROOT, "mutmut", "results", "--help")
        + "\nRepository Mutmut configuration\n" + (ROOT / "pyproject.toml").read_text()
        + "\nVerified in installed configuration.py: source_paths, mutate_only_covered_lines, "
          "pytest_add_cli_args, pytest_add_cli_args_test_selection. Default timeout_multiplier "
          "15.0, timeout_constant 1.0, process_isolation fork. Worker limit 4.\n"
    )
    runs = {}
    reference = None
    with TemporaryDirectory(prefix="mutation-experiments-") as tmp:
        workspaces = {}
        for name, selection in SELECTIONS.items():
            print(f"Running {name}", flush=True)
            workspace = Path(tmp) / name
            workspaces[name] = workspace
            fingerprints, statuses, selected = experiment(workspace, name, selection)
            if reference is None:
                reference = fingerprints
            if fingerprints != reference:
                raise RuntimeError(f"Generated mutants differ in {name}")
            runs[name] = (statuses, selected)
        (OUTPUT / "inventory.json").write_text(json.dumps(reference, indent=2) + "\n")

        surviving = {}
        for name, (statuses, _) in runs.items():
            for mutant, status in statuses.items():
                if status == "survived":
                    surviving.setdefault(mutant, []).append(name)
        with (OUTPUT / "surviving_diffs.txt").open("w") as diffs:
            for mutant, names in sorted(surviving.items()):
                diffs.write(f"Survived in {', '.join(names)}\n")
                diffs.write(invoke(workspaces[names[-1]], "mutmut", "show", mutant) + "\n")
    write_summary(runs)


if __name__ == "__main__":
    main()
