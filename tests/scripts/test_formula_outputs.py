"""`scripts/formula_outputs.py` computes what a formula gives, and its file holds exactly those outputs."""

import math
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import max_div
import pytest

import sunnbear
from scripts import formula_outputs
from scripts.formula_outputs import (
    CandidateOutputs,
    FormulaOutputs,
    RecipeCounts,
    compute_formula_outputs,
    load_formula_outputs,
    save_formula_outputs,
)
from sunnbear._core.problems.core import (
    CRange,
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamProductGrid,
    ParamRecipe,
)
from sunnbear._core.problems.core.precomputed_param_tuples import PrecomputedParamTuples, PrecomputedParamTuplesStore
from tests.problems.helpers.example_formulas import ExampleCubic, ExampleOddPower


# ==================================================================================================
#  The outputs of 1 formula
# ==================================================================================================
def test_the_outputs_hold_the_functions_values_at_c_0_and_at_both_ends_of_the_c_range():
    """A test problem with a c-range gets the values at 5 x-values, each at 3 values of ``c``."""
    # --- act --------------------------
    outputs = FormulaOutputs.compute(ExampleCubic())

    # --- assert -----------------------
    assert (outputs.number, outputs.name) == (ExampleCubic.number, ExampleCubic.name)
    assert outputs.counts_per_recipe == (RecipeCounts(n_generated_tuples=6, n_valid_tuples=6),)
    assert len(outputs.candidate_outputs) == 6
    candidate_outputs = outputs.candidate_outputs[(0.0,)]
    c_range = candidate_outputs.c_range
    assert (candidate_outputs.a, candidate_outputs.b) == (-2.0, 2.0)
    assert candidate_outputs.function_values == tuple(
        x**3 - c for x in (-2.0, -1.0, 0.0, 1.0, 2.0) for c in (0.0, c_range.c_min, c_range.c_max)
    )


def test_the_counts_tell_the_valid_tuples_from_the_rejected_ones(monkeypatch):
    """A recipe's counts are its number of combinations, or its `n_tuples`, and how many of those are valid."""
    # --- arrange ----------------------
    axes = (ParamAxis("p1", 1.0, 7.0, 1.0),)
    # the 4 odd integers are valid, so all of them are picked without a max-div solve
    recipes = (ParamProductGrid(axes=axes), ParamProductGrid(axes=axes, n_tuples=4))
    monkeypatch.setattr(ExampleOddPower, "recipes", lambda _self: recipes)

    # --- act --------------------------
    outputs = FormulaOutputs.compute(ExampleOddPower())

    # --- assert -----------------------
    assert outputs.counts_per_recipe == (
        RecipeCounts(n_generated_tuples=7, n_valid_tuples=4),
        RecipeCounts(n_generated_tuples=4, n_valid_tuples=4),
    )
    assert len(outputs.candidate_outputs) == 4


def test_an_error_of_the_function_and_a_missing_c_range_are_outputs(isolated_formula_registry):
    """Without a c-range, the function is evaluated only at ``c = 0``, and an error gives the name of its class."""

    # --- arrange ----------------------
    class InverseSquare(Formula):
        """The function ``1/x^2 - c``, which raises an error at 0 and has no sign change on its interval."""

        number = (99, 901)
        name = "Inverse square"
        jit = False

        @staticmethod
        def parametrized_fun(x: float, c: float) -> float:
            """Return ``1/x^2 - c``."""
            return 1.0 / (x * x) - c

        def interval_bounds(self) -> tuple[float, float]:
            """Return the interval ``[-1, 1]``."""
            return (-1.0, 1.0)

        def recipes(self) -> tuple[ParamRecipe, ...]:
            """Return no recipes, because the formula has no parameters."""
            return ()

        test_cases = (FormulaTestCase.value(params={}, x=1.0, c=0.0, expected=1.0),)

    # --- act --------------------------
    outputs = FormulaOutputs.compute(InverseSquare())

    # --- assert -----------------------
    assert outputs.counts_per_recipe == ()
    assert outputs.candidate_outputs == {
        (): CandidateOutputs(
            a=-1.0,
            b=1.0,
            c_range="calibration_no_sign_change_within_limit_at_0",
            function_values=(1.0, 4.0, "ZeroDivisionError", 4.0, 1.0),
        )
    }


# ==================================================================================================
#  The file
# ==================================================================================================
def test_reading_the_file_gives_equal_outputs(tmp_path):
    """Every float is read back with the same bits, NaN and infinity included."""
    # --- arrange ----------------------
    with_c_range = CandidateOutputs(
        a=0.1, b=1 / 3, c_range=CRange(-1e-300, 5e-324), function_values=(math.nan, math.inf, -math.inf, 0.1 + 0.2)
    )
    without_c_range = CandidateOutputs(a=-1.0, b=1.0, c_range="a reason", function_values=("ValueError", 1e308))
    outputs = FormulaOutputs(
        number=(99, 801),
        name="Example cubic",
        counts_per_recipe=(RecipeCounts(n_generated_tuples=3, n_valid_tuples=2),),
        candidate_outputs={(0.1, 2.0): with_c_range, (0.3, 4.0): without_c_range},
    )
    path = tmp_path / "outputs.json"

    # --- act --------------------------
    save_formula_outputs(path, {"cubic": outputs})
    [(stable_id, loaded_outputs)] = load_formula_outputs(path).items()

    # --- assert -----------------------
    assert stable_id == "cubic"
    assert (loaded_outputs.number, loaded_outputs.name) == (outputs.number, outputs.name)
    assert loaded_outputs.counts_per_recipe == outputs.counts_per_recipe
    assert loaded_outputs.candidate_outputs.keys() == outputs.candidate_outputs.keys()
    for param_values, candidate_outputs in outputs.candidate_outputs.items():
        assert loaded_outputs.candidate_outputs[param_values].is_equal_to(candidate_outputs)


# ==================================================================================================
#  The outputs of several formulas
# ==================================================================================================
@pytest.fixture
def no_other_processes(monkeypatch):
    """Let the script use threads in place of processes, which take seconds to start."""
    monkeypatch.setattr(formula_outputs, "ProcessPoolExecutor", ThreadPoolExecutor)


@pytest.mark.parametrize("n_tuples, n_precompilations", [(None, 0), (4, 1)])
def test_max_div_is_compiled_only_for_a_recipe_without_precomputed_tuples(
    no_other_processes, temporary_precomputed_param_tuples_store, monkeypatch, n_tuples, n_precompilations
):
    """The outputs are returned by stable id, and max-div is compiled once if it has to pick tuples."""
    # --- arrange ----------------------
    PrecomputedParamTuplesStore.save(PrecomputedParamTuples(entries=()))
    precompilations = []
    monkeypatch.setattr(max_div, "numba_precompile", lambda: precompilations.append(1))
    monkeypatch.setattr(ExampleOddPower, "stable_id", "oddpower")
    recipe = ParamProductGrid(axes=(ParamAxis("p1", 1.0, 7.0, 2.0),), n_tuples=n_tuples)
    monkeypatch.setattr(ExampleOddPower, "recipes", lambda _self: (recipe,))

    # --- act --------------------------
    outputs_by_stable_id = compute_formula_outputs([ExampleOddPower()])

    # --- assert -----------------------
    assert outputs_by_stable_id.keys() == {"oddpower"}
    assert len(outputs_by_stable_id["oddpower"].candidate_outputs) == 4
    assert len(precompilations) == n_precompilations


def test_a_formula_without_a_stable_id_is_an_error():
    """2 versions of a formula are matched by its stable id, so the script can't compare a formula without one."""
    with pytest.raises(ValueError, match=r"ExampleCubic \(99\.801\) has no stable_id"):
        compute_formula_outputs([ExampleCubic()])


@pytest.mark.parametrize("is_sunnbear_beside_the_script", [True, False])
def test_the_script_runs_only_with_the_sunnbear_beside_it(tmp_path, monkeypatch, is_sunnbear_beside_the_script):
    """The script writes its file, but raises an error if it would compute the outputs of another version."""
    # --- arrange ----------------------
    if is_sunnbear_beside_the_script:
        root_folder = Path(sunnbear.__file__).resolve().parents[1]
    else:
        root_folder = tmp_path
    path = tmp_path / "outputs.json"
    monkeypatch.setattr(formula_outputs, "_ROOT_FOLDER", root_folder)
    monkeypatch.setattr(formula_outputs, "shipped_formulas", list)
    monkeypatch.setattr(formula_outputs, "ProcessPoolExecutor", ThreadPoolExecutor)
    monkeypatch.setattr(sys, "argv", ["formula_outputs", str(path)])

    # --- act / assert -----------------
    if is_sunnbear_beside_the_script:
        formula_outputs.main()
        assert load_formula_outputs(path) == {}
    else:
        with pytest.raises(RuntimeError, match="sunnbear is imported from"):
            formula_outputs.main()
