"""The test suite runs in 2 modes, with numba's JIT off and on; tests that need compiled code skip with JIT off.

coverage.py cannot see inside a numba-compiled function, so CI runs the suite in both modes:

- **JIT off** (`NUMBA_DISABLE_JIT=1`): `@njit` returns the plain Python function, so coverage.py
  measures the lines inside sunnbear's numba-compiled functions.
- **JIT on** (default): the compiled code runs; coverage.py measures everything outside the
  numba-compiled functions.

The coverage gate applies to both modes' data combined.

A test marked `only_with_numba_jit` is skipped with JIT off, for 1 of 2 reasons:

- as plain Python it would run too slowly, e.g. when it calls into snuffled;
- it runs a max-div solve that calls a distance function of sunnbear, which crashes with JIT off
  (`tests.max_div_jit`).

Mark a test this way only when every line inside sunnbear's numba-compiled functions that the test
runs is also run by a test with JIT off, so that skipping it loses no coverage.

Pytest's option `--include-slow-tests` has 2 effects:

- a test marked `slow_test` runs; without the option, it is skipped in both modes;
- the tests of a formula run on every test problem of its recipes; without the option, `load_fixed_test_problems` gives
  them only the formula's few test problems in `fixed_test_problems.csv`.

Neither CI nor the Makefile passes the option, so pass it to pytest yourself.
"""

import os
from pathlib import Path

import max_div
import numba
import pytest

import sunnbear
from sunnbear._core.artifacts import ArtifactStore
from sunnbear._core.problems.core import FormulaRegistry
from sunnbear._core.problems.core.precomputed_param_tuples import PrecomputedParamTuplesStore
from sunnbear._core.problems.presentation import FormulaPresentationRegistry, SharedFunctionPresentationRegistry
from sunnbear._core.solvers.presentation import SolverPresentationRegistry
from sunnbear._core.utils.class_origin import is_sunnbear_module
from sunnbear.solvers import SolverConfigRegistry
from tests.problems.helpers import (
    # Importing `example_formulas` registers the example formulas that the tests of the framework use, in every test
    # process.
    example_formulas,
    fixed_test_problems,
)


@pytest.fixture
def isolated_formula_registry(monkeypatch):
    """Give the test its own copy of the formula registry, so the formulas and categories that a test defines don't stay
    registered after the test. The presentations of formulas and of shared functions that a test defines don't stay
    registered either.

    The copy holds only sunnbear's own formulas. It leaves out the example formulas of
    `tests.problems.helpers.example_formulas`, so that a test is free to define formulas or subcategories under the
    user-defined category.
    """
    sunnbear_formulas = {
        number: formula
        for number, formula in FormulaRegistry._formulas_by_number.items()
        if is_sunnbear_module(type(formula).__module__)
    }
    monkeypatch.setattr(FormulaRegistry, "_formulas_by_number", sunnbear_formulas)
    monkeypatch.setattr(FormulaRegistry, "_categories_by_number", dict(FormulaRegistry._categories_by_number))
    monkeypatch.setattr(FormulaRegistry, "_is_taxonomy_validated", False)
    monkeypatch.setattr(
        FormulaPresentationRegistry,
        "_presentations_by_formula_cls",
        dict(FormulaPresentationRegistry._presentations_by_formula_cls),
    )
    monkeypatch.setattr(
        SharedFunctionPresentationRegistry,
        "_presentations_by_command",
        dict(SharedFunctionPresentationRegistry._presentations_by_command),
    )


@pytest.fixture
def isolated_solver_registries(monkeypatch):
    """Give the test its own copy of the registries of solver configs and solver presentations, so the configs and
    presentations that a test defines don't stay registered after the test."""
    monkeypatch.setattr(SolverConfigRegistry, "_configs_by_id", dict(SolverConfigRegistry._configs_by_id))
    monkeypatch.setattr(
        SolverPresentationRegistry,
        "_presentations_by_solver_cls",
        dict(SolverPresentationRegistry._presentations_by_solver_cls),
    )


@pytest.fixture
def empty_fixed_test_problems_file(tmp_path, monkeypatch):
    """Let the functions of `fixed_test_problems` read and write a temporary file without rows, and give the example
    formulas a stable id, because the file identifies each formula by it."""
    path = tmp_path / "fixed_test_problems.csv"
    path.touch()
    monkeypatch.setattr(fixed_test_problems, "_FILE_PATH", path)
    monkeypatch.setattr(fixed_test_problems, "needs_every_test_problem", False)
    monkeypatch.setattr(example_formulas.ExampleCubic, "stable_id", "cubic")
    monkeypatch.setattr(example_formulas.ExampleOddPower, "stable_id", "oddpower")


@pytest.fixture
def temporary_precomputed_param_tuples_store(tmp_path, monkeypatch):
    """Let `PrecomputedParamTuplesStore` read and write an artifact that doesn't exist yet, in a temporary folder."""
    monkeypatch.setattr(ArtifactStore, "_builtin_artifacts_dir", staticmethod(lambda: tmp_path / "builtin"))
    monkeypatch.setattr(PrecomputedParamTuplesStore, "_loaded_tuples", None)


def pytest_addoption(parser: pytest.Parser) -> None:
    """Add the option `--include-slow-tests`, with which pytest also runs the tests marked `slow_test`, and runs the
    tests of a formula on every test problem of its recipes."""
    parser.addoption(
        "--include-slow-tests",
        action="store_true",
        help="also run the tests marked slow_test, and test each formula on every test problem of its recipes",
    )


def pytest_configure(config: pytest.Config) -> None:
    """Pass the option `--include-slow-tests` on to `load_fixed_test_problems`, and compile max-div's numba functions.

    The functions are compiled once, in the process that starts the test run, before any test runs.

    The compiled code is written to numba's disk cache, from which every xdist worker and every max-div worker
    process loads it; without this step, max-div compiles each function inside the first solve that calls it.

    A collect-only run runs no test, so it skips the compilation. A run without JIT skips it too, because
    `import_max_div_with_jit` has already compiled the functions in each process.
    """
    # xdist gives each worker the options of the test run, so the assignment also sets the variable in the workers
    fixed_test_problems.needs_every_test_problem = config.getoption("--include-slow-tests")

    is_xdist_worker = hasattr(config, "workerinput")
    if (not is_xdist_worker) and (not config.option.collectonly) and (not numba.config.DISABLE_JIT):
        max_div.numba_precompile()


def pytest_sessionstart(session: pytest.Session) -> None:
    """Fail the run when `SUNNBEAR_TESTS_NEEDS_INSTALLED_WHEEL` is `1` and sunnbear is not imported from site-packages.

    Without this check, a source checkout on `sys.path` would let every test import the checkout, so a
    run meant to test the built wheel would pass without testing it.
    """
    if (
        os.environ.get("SUNNBEAR_TESTS_NEEDS_INSTALLED_WHEEL") == "1"
        and "site-packages" not in Path(sunnbear.__file__).parts
    ):
        pytest.exit(f"sunnbear is imported from {sunnbear.__file__}, not from the installed wheel.", returncode=1)


def pytest_collection_modifyitems(config: pytest.Config, items: list[pytest.Item]) -> None:
    """Skip `only_with_numba_jit` tests when numba runs with JIT disabled, and `slow_test` tests unless pytest gets the
    option `--include-slow-tests`.

    The check for JIT reads `numba.config.DISABLE_JIT`, numba's own parsed value of `NUMBA_DISABLE_JIT`, so a
    value such as `0` does not skip tests.
    """
    if numba.config.DISABLE_JIT:
        skip_marker = pytest.mark.skip(reason="requires numba JIT (running with NUMBA_DISABLE_JIT)")
        for item in items:
            if "only_with_numba_jit" in item.keywords:
                item.add_marker(skip_marker)
    if not config.getoption("--include-slow-tests"):
        skip_marker = pytest.mark.skip(reason="slow test (running without --include-slow-tests)")
        for item in items:
            if "slow_test" in item.keywords:
                item.add_marker(skip_marker)
