"""`scripts/update_precomputed_data.py` computes only the data that is missing or stale, unless it has to compute all
again."""

import importlib.metadata
import os
from concurrent.futures import ThreadPoolExecutor

import max_div
import mpmath
import pytest

from scripts import update_precomputed_data
from scripts.update_precomputed_data import (
    pick_test_problems,
    update_fixed_test_problems,
    update_precomputed_mpmath_values,
    update_precomputed_param_tuples,
)
from sunnbear._core.problems.core import ParamAxis, ParamProductGrid
from sunnbear._core.problems.core.precomputed_param_tuples import (
    PrecomputedParamTuples,
    PrecomputedParamTuplesEntry,
    PrecomputedParamTuplesStore,
)
from tests.problems.helpers.example_formulas import ExampleCubic, ExampleOddPower
from tests.problems.helpers.fixed_test_problems import load_fixed_test_problems, write_fixed_test_problems
from tests.problems.helpers.mpmath_comparison import MpmathComparisonSpec


@pytest.fixture(autouse=True)
def no_other_processes(monkeypatch):
    """Let the script use threads in place of processes, which take seconds to start, and leave out the compilation of
    max-div, because no test here needs a max-div solve."""
    monkeypatch.setattr(update_precomputed_data, "ProcessPoolExecutor", ThreadPoolExecutor)
    monkeypatch.setattr(max_div, "numba_precompile", lambda: None)


# ==================================================================================================
#  The parameter tuples of the recipes with an `n_tuples`
# ==================================================================================================
# These recipes have as many valid combinations as their `n_tuples`, so all are picked without a max-div solve.
_KEPT_RECIPE, _STALE_RECIPE, _MISSING_RECIPE, _UNUSED_RECIPE = (
    ParamProductGrid(axes=(ParamAxis("p1", start, start + 1.0, 1.0),), n_tuples=2) for start in (0.0, 10.0, 20.0, 30.0)
)
# Every recipe above has this pool hash, because the hash covers only the indices of the valid combinations.
_POOL_HASH = ExampleCubic().param_tuple_builder.build_pool(_KEPT_RECIPE).compute_hash()


def _entry_of_cubic(recipe, combination_indices, *, pool_hash: str = _POOL_HASH) -> PrecomputedParamTuplesEntry:
    """Return an entry for `recipe` of a formula with the stable id "cubic", from its present pool by default."""
    return PrecomputedParamTuplesEntry.from_recipe(
        recipe, formula_stable_id="cubic", pool_hash=pool_hash, combination_indices=combination_indices
    )


@pytest.fixture
def cubic(monkeypatch) -> ExampleCubic:
    """Return a formula with the stable id "cubic", and let `find_stale_recipes` work in this process."""
    monkeypatch.setattr(ExampleCubic, "stable_id", "cubic")
    monkeypatch.setattr(os, "cpu_count", lambda: 1)
    return ExampleCubic()


@pytest.mark.parametrize(
    "needs_recompute_all, combination_indices_of_kept_recipe, n_picked", [(False, (1, 1), 2), (True, (0, 1), 3)]
)
def test_the_update_picks_missing_and_stale_tuples_and_removes_unused_ones(
    temporary_precomputed_param_tuples_store,
    capsys,
    monkeypatch,
    cubic,
    needs_recompute_all,
    combination_indices_of_kept_recipe,
    n_picked,
):
    """Only missing and stale tuples are picked, unless all are picked again, and unused ones are removed. A recipe
    without an `n_tuples` gets no entry."""
    # --- arrange ----------------------
    recipe_without_subset = ParamProductGrid(axes=_KEPT_RECIPE.axes)
    recipes = (_KEPT_RECIPE, recipe_without_subset, _STALE_RECIPE, _MISSING_RECIPE)
    monkeypatch.setattr(ExampleCubic, "recipes", lambda _self: recipes)
    stored_entries = (
        _entry_of_cubic(_KEPT_RECIPE, (1, 1)),  # picking them again gives other indices
        _entry_of_cubic(_STALE_RECIPE, (1, 1), pool_hash="of another pool"),
        _entry_of_cubic(_UNUSED_RECIPE, (1, 1)),
    )
    PrecomputedParamTuplesStore.save(PrecomputedParamTuples(entries=stored_entries))

    # --- act --------------------------
    update_precomputed_param_tuples([cubic], needs_recompute_all=needs_recompute_all)

    # --- assert -----------------------
    assert PrecomputedParamTuplesStore.load().entries == (
        _entry_of_cubic(_KEPT_RECIPE, combination_indices_of_kept_recipe),
        _entry_of_cubic(_STALE_RECIPE, (0, 1)),
        _entry_of_cubic(_MISSING_RECIPE, (0, 1)),
    )
    output = capsys.readouterr().out
    assert f"3 recipes, {n_picked} of them picked now; 1 removed" in output
    assert "is installed" not in output


@pytest.mark.parametrize("needs_recompute_all, n_saves", [(False, 0), (True, 1)])
def test_unchanged_tuples_are_saved_only_if_all_are_picked_again(
    temporary_precomputed_param_tuples_store, monkeypatch, cubic, needs_recompute_all, n_saves
):
    """Without anything to pick or to remove, the artifact is not written. Picking all tuples again always writes it."""
    # --- arrange ----------------------
    precomputed_param_tuples = PrecomputedParamTuples(entries=(_entry_of_cubic(_KEPT_RECIPE, (0, 1)),))
    monkeypatch.setattr(ExampleCubic, "recipes", lambda _self: (_KEPT_RECIPE,))
    PrecomputedParamTuplesStore.save(precomputed_param_tuples)
    saved_tuples = []
    monkeypatch.setattr(PrecomputedParamTuplesStore, "save", saved_tuples.append)

    # --- act --------------------------
    update_precomputed_param_tuples([cubic], needs_recompute_all=needs_recompute_all)

    # --- assert -----------------------
    assert saved_tuples == n_saves * [precomputed_param_tuples]


def test_the_update_reports_another_version_of_max_div(temporary_precomputed_param_tuples_store, capsys, monkeypatch):
    """A max-div version other than the one that picked the stored tuples is reported, and nothing is picked again."""
    # --- arrange ----------------------
    PrecomputedParamTuplesStore.save(PrecomputedParamTuples(entries=()))
    version_of_last_save = importlib.metadata.version("max-div")
    monkeypatch.setattr(importlib.metadata, "version", lambda _name: "999.0.0")

    # --- act --------------------------
    update_precomputed_param_tuples([], needs_recompute_all=False)

    # --- assert -----------------------
    output = capsys.readouterr().out
    assert f"last saved with max-div {version_of_last_save}, and 999.0.0 is installed" in output
    assert "0 of them picked now" in output


# ==================================================================================================
#  The fixed test problems
# ==================================================================================================
@pytest.mark.parametrize(
    "values, expected_values",
    [
        pytest.param((3.0, 0.0, 8.0, 5.0, 4.0, 1.0, 2.0, 7.0, 6.0), [0.0, 2.0, 4.0, 6.0, 8.0], id="9_candidates"),
        pytest.param((1.0,), [1.0], id="1_candidate"),
    ],
)
def test_the_picked_test_problems_reach_5_evenly_spread_values_of_each_parameter(values, expected_values):
    """The candidates with the 5 evenly spread values are picked, each once, and a single candidate is always picked."""
    # --- arrange ----------------------
    formula = ExampleCubic()
    candidates = [formula.build_candidate((value,)) for value in values]

    # --- act --------------------------
    picked_test_problems = pick_test_problems(candidates)

    # --- assert -----------------------
    assert sorted(test_problem.id.param_values[0] for test_problem in picked_test_problems) == expected_values


@pytest.mark.parametrize("formula_numbers_to_pick_again, is_cubic_kept", [((), True), ((ExampleCubic.number,), False)])
def test_the_update_picks_test_problems_of_formulas_without_any(
    empty_fixed_test_problems_file, capsys, formula_numbers_to_pick_again, is_cubic_kept
):
    """Test problems are picked for a formula that has none. Those of another formula stay as they are, unless its
    number is given."""
    # --- arrange ----------------------
    cubic, odd_power = ExampleCubic(), ExampleOddPower()
    write_fixed_test_problems([cubic.build_candidate((0.5,))])

    # --- act --------------------------
    update_fixed_test_problems([cubic, odd_power], formula_numbers_to_pick_again=formula_numbers_to_pick_again)

    # --- assert -----------------------
    param_values = [test_problem.id.param_values[0] for test_problem in load_fixed_test_problems(cubic)]
    assert (param_values == [0.5]) is is_cubic_kept
    assert load_fixed_test_problems(odd_power)
    assert "ExampleOddPower (99.802): picked" in capsys.readouterr().out


# ==================================================================================================
#  mpmath's values
# ==================================================================================================
def test_the_update_computes_missing_and_stale_values_of_mpmath(empty_fixed_test_problems_file, monkeypatch, capsys):
    """mpmath's values of a formula are computed if they are missing, if its fixed test problems changed, or if
    `needs_recompute_all` is True. The values of a formula without a spec are removed."""
    # --- arrange ----------------------
    cubic = ExampleCubic()
    spec = MpmathComparisonSpec(
        formula_number=cubic.number,
        mpmath_function=lambda x, c, p1: mpmath.mpf(x) ** 3 - p1 * mpmath.mpf(x) - c,
        x_values_at_each_c=(0.5,),
        is_compared_at_c_0_only=True,
    )
    stored_values = {"no_spec": None}

    def write_values(values_by_stable_id):
        """Store only these values, in place of the values in the files."""
        stored_values.clear()
        stored_values.update(values_by_stable_id)

    monkeypatch.setattr(update_precomputed_data, "collect_mpmath_comparison_specs", lambda: [spec])
    monkeypatch.setattr(update_precomputed_data, "load_precomputed_mpmath_values", lambda: dict(stored_values))
    monkeypatch.setattr(update_precomputed_data, "write_precomputed_mpmath_values", write_values)

    # --- act / assert -----------------
    for p1, needs_recompute_all, n_computed, n_removed in (
        (0.0, False, 1, 1),  # the values are missing
        (0.0, False, 0, 0),  # the values are up to date
        (1.0, False, 1, 0),  # the values are stale, because they belong to another test problem
        (1.0, True, 1, 0),  # the values are up to date, but all are computed again
    ):
        write_fixed_test_problems([cubic.build_candidate((p1,))])
        update_precomputed_mpmath_values(needs_recompute_all=needs_recompute_all)
        assert f"1 formulas, {n_computed} computed now; {n_removed} removed" in capsys.readouterr().out
        assert stored_values.keys() == {"cubic"}
        [(param_values, [mpmath_value])] = stored_values["cubic"].values_by_param_values.items()
        assert param_values == (p1,)
        assert mpmath_value[:3] == (0.5, 0.0, 0.125 - 0.5 * p1)
