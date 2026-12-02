# Fixed-order baseline and refined mutation experiments

Run the baseline pairwise, Category-Partition, metamorphic and complete
functional suites and the refined complete suite with Mutmut 3.8.0.

```sh
.venv/bin/python scripts/run_fixed_order_mutation_experiments.py
```

The runner executes the complete functional baseline three times. Every
experiment gets an independent temporary workspace and fresh Mutmut and pytest
caches. A new timestamped directory holds the results. The complete and refined
selections use the original exclusions, and the runner verifies that the
refined selection adds only tests from the refinement file. The experiments
use four workers, fork isolation, `timeout_multiplier = 15.0`, and
`timeout_constant = 1.0`, matching the original baseline defaults.

## How pytest controls the run order

Mutmut 3.8.0 has no native ordering setting or per-mutant ordering callback in
its configuration or CLI. The installed fork runner sorts the associated
test IDs by their measured durations and supplies them to pytest. Changing
the order of files in `pytest_add_cli_args_test_selection` cannot supersede
that per-mutant sort.

Mutmut supports forwarding pytest arguments and copying supplemental files
into the mutation workspace. The shared experiment helper copies
`scripts/fixed_mutation_order.py` into the temporary workspace and generates
these options alongside the existing selection filter.

```toml
[tool.mutmut]
also_copy = ["fixed_mutation_order.py"]
pytest_add_cli_args = ["-p", "fixed_mutation_order"]
```

The explicit pytest plugin uses `pytest_collection_modifyitems` to sort
the retained items by ascending, case-sensitive, full pytest node ID, including
parameter IDs. The wrapper runs its sort after the ordinary selection hooks.
The policy is uniform across apps, suites, and mutants. It uses public pytest
hooks, with no changes to installed packages. Pytest still stops at the first
failure because Mutmut passes `-x`.

The collection audit captures the final ordered list for each tested mutant.
The shared helper compares that list with the sorted test associations in
Mutmut's own stats. The runner compares the complete suite's audit across
all three repetitions and compares the status of every generated mutant.
The audit covers planned execution order. A failing or hanging test can
prevent later items from running.

See [Mutmut's pytest argument configuration](https://mutmut.readthedocs.io/en/latest/#modifying-pytest-arguments)
and [pytest's collection hook](https://docs.pytest.org/en/stable/reference/reference.html#pytest.hookspec.pytest_collection_modifyitems).

## Recorded verification

The [seven-run summary](20261201T161832.719288-0500/summary.md) includes
the baseline and refined results. Across the three complete baseline runs,
all 131 mutant statuses and every mutant's collected sequence matched.
In each repetition, the collected sequence differed from a duration sort
for all 131 mutants.
Each repetition had 123 kills, seven survivors and one timeout for a score
of 93.89%. Both solver mutants 17 and 18 were killed. Newton mutant 15
was the timeout. The [status comparison](20261201T161832.719288-0500/complete-status-changes.json)
is an empty mapping because every status matched.

The fixed schedule removes duration measurements from the choice of which
associated test executes first. Mutmut still uses measured durations to
calculate timeout budgets, so process scheduling and load can matter for
a test that runs close to its deadline. The three-run result applies to
this environment and the recorded suite selection.
