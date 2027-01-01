"""`scripts/update_precomputed_data.py` computes only the data that is missing or stale, unless it has to compute all
again."""

from concurrent.futures import ThreadPoolExecutor

import max_div
import mpmath
import pytest

from scripts import update_precomputed_data
from scripts.update_precomputed_data import (
    pick_test_problems,
    update_fixed_test_problems,
    update_precomputed_mpmath_values,
    update_precomputed_param_grid_subsets,
)
from sunnbear._core.problems.core import ParamAxis, ParamSubsetGrid
from sunnbear._core.problems.core.params import (
    PrecomputedParamGridSubset,
    load_precomputed_param_grid_subsets,
    write_precomputed_param_grid_subsets,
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
#  The parameter tuples of the subset grids
# ==================================================================================================
@pytest.mark.parametrize("needs_recompute_all, tuple_indices_of_kept_grid", [(False, (3, 4)), (True, (0, 9))])
def test_the_update_adds_missing_subsets_and_removes_unused_ones(
    tmp_path, capsys, needs_recompute_all, tuple_indices_of_kept_grid
):
    """The subset that the file lacks is added, and the one that no recipe has is removed. The tuples of a subset that
    the file already has stay as they are, unless all are picked again."""
    # --- arrange ----------------------
    path = tmp_path / "subsets.json"
    # picking the 2 tuples of a grid again would give the corners of its only axis, which are the indices 0 and 9
    kept_grid, missing_grid, unused_grid = (
        ParamSubsetGrid(axes=(ParamAxis(param_name, 0.0, 9.0, 1.0),), n_tuples=2) for param_name in ("a", "b", "c")
    )
    write_precomputed_param_grid_subsets(
        path, [PrecomputedParamGridSubset(axes=grid.axes, tuple_indices=(3, 4)) for grid in (kept_grid, unused_grid)]
    )

    # --- act --------------------------
    update_precomputed_param_grid_subsets(
        path, [kept_grid, missing_grid, missing_grid], needs_recompute_all=needs_recompute_all
    )

    # --- assert -----------------------
    assert load_precomputed_param_grid_subsets(path) == [
        PrecomputedParamGridSubset(axes=kept_grid.axes, tuple_indices=tuple_indices_of_kept_grid),
        PrecomputedParamGridSubset(axes=missing_grid.axes, tuple_indices=(0, 9)),
    ]
    assert "1 removed" in capsys.readouterr().out


def test_the_update_writes_a_new_file(tmp_path):
    """Without a file, the update picks the tuples of every recipe."""
    # --- arrange ----------------------
    path = tmp_path / "subsets.json"
    subset_grid = ParamSubsetGrid(axes=(ParamAxis("a", 0.0, 9.0, 1.0),), n_tuples=2)

    # --- act --------------------------
    update_precomputed_param_grid_subsets(path, [subset_grid], needs_recompute_all=False)

    # --- assert -----------------------
    assert load_precomputed_param_grid_subsets(path) == [
        PrecomputedParamGridSubset(axes=subset_grid.axes, tuple_indices=(0, 9))
    ]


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
