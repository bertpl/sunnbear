"""`generate_mc_tuples_with_callback`, which `generate_mc_tuples` runs:

- builds nested sizes that are symmetric under rotations by 90 degrees, with means of exactly 0.5, exactly 1 tuple per
  LHS lane and per tile, and an entropy of at least `MIN_ENTROPY_BITS` in every value;
- reports each size, with the results of its solves in order;
- gives each size's solves the iterations per worker of `MCTuplesIterationBudgets`;
- builds the same set from the same arguments;
- has a default population that holds the same number of candidates in each LHS cell of a size's free lanes.
"""

import math

import numpy as np
import pytest

from sunnbear._core.benchmark.mc_tuples import (
    DEFAULT_N_POPULATION,
    MIN_ENTROPY_BITS,
    MCTuples,
    MCTuplesConstructionSettings,
    MCTuplesSize,
    MCTuplesSizeResult,
    MCTuplesSolveResult,
    generate_mc_tuples,
    generate_mc_tuples_with_callback,
)
from sunnbear._core.benchmark.mc_tuples.construction.cell_selection import MCTuplesCellSelectionSolve
from sunnbear._core.benchmark.mc_tuples.construction.iteration_budgets import MCTuplesIterationBudgets
from sunnbear._core.benchmark.mc_tuples.construction.refinement import MCTuplesRefinementSolve


def _take_the_starting_selection(self: MCTuplesCellSelectionSolve) -> MCTuplesSolveResult:
    """Replace `MCTuplesCellSelectionSolve.run`: return the random starting selection, without running max-div."""
    new = self.population.base_tuple_array[self.initial_new_selection]
    return MCTuplesSolveResult(
        name=self.name, base_tuple_array=np.vstack([self.required_base_tuple_array, new]), solution=None
    )


def _pick_each_cell_s_last_candidate(self: MCTuplesRefinementSolve) -> MCTuplesSolveResult:
    """Replace `MCTuplesRefinementSolve.run`: pick the last candidate of each LHS cell, without running max-div."""
    n_per_cell = self.n_random_candidates_per_cell + 1
    new = self.population.base_tuple_array[n_per_cell - 1 :: n_per_cell]
    return MCTuplesSolveResult(
        name=self.name, base_tuple_array=np.vstack([self.required_base_tuple_array, new]), solution=None
    )


def _assert_valid_nested_set(tuples: MCTuples, results: list[MCTuplesSizeResult]) -> None:
    """Assert that every reported size is a prefix of `tuples`, and that in each size:

    - the u values and the v values are the same set;
    - the u and v means are exactly 0.5;
    - each LHS lane and each tile holds exactly 1 tuple;
    - every value has an entropy of at least `MIN_ENTROPY_BITS`.
    """
    for result in results:
        size_tuples = tuples.first(result.size)
        assert result.tuples.tuple_array.tolist() == size_tuples.tuple_array.tolist()
        assert np.array_equal(np.sort(size_tuples.u), np.sort(size_tuples.v))
        assert math.fsum(size_tuples.u) / result.size == 0.5
        result.size.check_lhs_lanes_and_tiles(size_tuples.tuple_array)
        entropy_stats = size_tuples.entropy_stats()
        assert min(entropy_stats.min_entropy_bits_u, entropy_stats.min_entropy_bits_v) >= MIN_ENTROPY_BITS


# ==================================================================================================
#  generate_mc_tuples_with_callback and generate_mc_tuples
# ==================================================================================================
@pytest.mark.only_with_numba_jit
def test_the_construction_builds_nested_symmetric_sizes_and_reports_each_size():
    """A construction up to size 64 builds sizes 4, 16 and 64 as a valid nested set (`_assert_valid_nested_set`),
    and reports each size in order, with the cell selection's and the refinement's results.

    Only the structure is asserted: the few iterations of a test leave the spread far from a full run's.
    """
    # --- arrange ----------------------
    results: list[MCTuplesSizeResult] = []
    settings = MCTuplesConstructionSettings(
        iteration_budget_factor=0.01, n_workers=2, max_size=MCTuplesSize.SIZE_64, n_population=2**14
    )

    # --- act --------------------------
    tuples = generate_mc_tuples_with_callback(settings, on_size_finished=results.append)

    # --- assert -----------------------
    assert tuples.size == 64
    assert [int(result.size) for result in results] == [4, 16, 64]
    _assert_valid_nested_set(tuples, results)
    for result in results:
        assert [solve_result.name for solve_result in result.solve_results] == ["cell selection", "refinement"]
        assert result.solve_results[-1].base_tuple_array.shape == (int(result.size) // 4, 2)
        assert all(solve_result.solution.score_checkpoints for solve_result in result.solve_results)


def test_the_construction_selects_and_refines_each_size_and_builds_the_next_on_it(monkeypatch):
    """With both solves replaced by stubs that run no max-div, the construction builds a valid nested set, and for
    each size the refinement moves every new base tuple of the cell selection within its LHS cell of the largest size
    and keeps the size below's base tuples."""
    # --- arrange ----------------------
    monkeypatch.setattr(MCTuplesCellSelectionSolve, "run", _take_the_starting_selection)
    monkeypatch.setattr(MCTuplesRefinementSolve, "run", _pick_each_cell_s_last_candidate)
    results: list[MCTuplesSizeResult] = []
    settings = MCTuplesConstructionSettings(
        iteration_budget_factor=1.0, max_size=MCTuplesSize.SIZE_64, n_population=2**12
    )

    # --- act --------------------------
    tuples = generate_mc_tuples_with_callback(settings, on_size_finished=results.append)

    # --- assert -----------------------
    assert tuples.size == 64
    assert [int(result.size) for result in results] == [4, 16, 64]
    _assert_valid_nested_set(tuples, results)
    for result in results:
        n_required_base_tuples = result.size.n_required // 4
        cell_selection_base_tuple_array, refinement_base_tuple_array = (
            solve_result.base_tuple_array for solve_result in result.solve_results
        )
        assert np.array_equal(
            cell_selection_base_tuple_array[:n_required_base_tuples],
            refinement_base_tuple_array[:n_required_base_tuples],
        )
        assert not np.any(
            cell_selection_base_tuple_array[n_required_base_tuples:]
            == refinement_base_tuple_array[n_required_base_tuples:]
        )
        assert np.array_equal(
            max(MCTuplesSize).lhs_lane_indices(cell_selection_base_tuple_array),
            max(MCTuplesSize).lhs_lane_indices(refinement_base_tuple_array),
        )


def test_generate_mc_tuples_returns_the_largest_size_with_means_of_exactly_0_5(monkeypatch):
    """`generate_mc_tuples` returns the largest size, with means of exactly 0.5."""
    # --- arrange ----------------------
    monkeypatch.setattr(MCTuplesCellSelectionSolve, "run", _take_the_starting_selection)
    monkeypatch.setattr(MCTuplesRefinementSolve, "run", _pick_each_cell_s_last_candidate)

    # --- act --------------------------
    tuples = generate_mc_tuples(iteration_budget_factor=1.0, max_size=MCTuplesSize.SIZE_64, n_population=2**12)

    # --- assert -----------------------
    assert tuples.size == 64
    assert [math.fsum(values) / 64 for values in (tuples.u, tuples.v)] == [0.5, 0.5]


def test_the_construction_gives_each_solve_the_iterations_of_the_iteration_budgets(monkeypatch):
    """Each size's solves get the iterations per worker that `MCTuplesIterationBudgets` returns at the settings'
    factor."""
    # --- arrange ----------------------
    n_iterations: list[tuple[str, int, int]] = []

    def _record_cell_selection_iterations(self: MCTuplesCellSelectionSolve) -> MCTuplesSolveResult:
        """Record the cell selection's size and iterations, then run the cell selection stub."""
        n_iterations.append((self.name, int(self.size), self.n_iterations_per_worker))
        return _take_the_starting_selection(self)

    def _record_refinement_iterations(self: MCTuplesRefinementSolve) -> MCTuplesSolveResult:
        """Record the refinement's size and iterations, then run the refinement stub."""
        n_iterations.append((self.name, int(self.size), self.n_iterations_per_worker))
        return _pick_each_cell_s_last_candidate(self)

    monkeypatch.setattr(MCTuplesCellSelectionSolve, "run", _record_cell_selection_iterations)
    monkeypatch.setattr(MCTuplesRefinementSolve, "run", _record_refinement_iterations)
    settings = MCTuplesConstructionSettings(
        iteration_budget_factor=2.5, max_size=MCTuplesSize.SIZE_64, n_population=2**12
    )
    budgets = MCTuplesIterationBudgets(iteration_budget_factor=2.5)

    # --- act --------------------------
    generate_mc_tuples_with_callback(settings)

    # --- assert -----------------------
    assert n_iterations == [
        (name, int(size), n)
        for size in MCTuplesSize.up_to(MCTuplesSize.SIZE_64)
        for name, n in (
            ("cell selection", budgets.n_cell_selection_iterations_per_worker(size)),
            ("refinement", budgets.n_refinement_iterations_per_worker(size)),
        )
    ]


@pytest.mark.only_with_numba_jit
def test_2_constructions_with_the_same_arguments_give_the_same_set():
    """Repeating a construction with the same seed and worker count gives the same set, because every max-div worker
    runs a budget of iterations, not of time."""
    # --- act --------------------------
    tuple_arrays = [
        generate_mc_tuples(
            iteration_budget_factor=0.01, n_workers=2, max_size=MCTuplesSize.SIZE_16, n_population=2**12
        ).tuple_array
        for _ in range(2)
    ]

    # --- assert -----------------------
    assert np.array_equal(tuple_arrays[0], tuple_arrays[1])


@pytest.mark.parametrize(
    "arguments, message",
    [
        ({"iteration_budget_factor": 0.0}, "iteration_budget_factor must be above 0"),
        ({"iteration_budget_factor": 1.0, "n_workers": 0}, "n_workers must be at least 1"),
        ({"iteration_budget_factor": 1.0, "max_size": 100}, "must be one of"),
        ({"iteration_budget_factor": 1.0, "n_population": 0}, "n_population must be at least 1"),
        (
            {"iteration_budget_factor": 1.0, "n_refinement_random_candidates_per_cell": 0},
            "n_refinement_random_candidates_per_cell must be",
        ),
    ],
)
def test_generate_mc_tuples_rejects_invalid_arguments(arguments, message):
    """A factor that is not above 0, no workers, an unknown size, an empty population or no refinement candidates raise
    a `ValueError`."""
    # --- act / assert -----------------
    with pytest.raises(ValueError, match=message):
        generate_mc_tuples(**arguments)


DEFAULT_N_POPULATION_PER_LHS_CELL_BY_SIZE = {
    MCTuplesSize.SIZE_4: 36_864,
    MCTuplesSize.SIZE_16: 4096,
    MCTuplesSize.SIZE_64: 256,
    MCTuplesSize.SIZE_256: 16,
    MCTuplesSize.SIZE_1024: 1,
}


def test_the_default_population_cases_name_every_size():
    """The expected numbers of candidates per LHS cell of the default population cover every `MCTuplesSize`."""
    # --- act / assert -----------------
    assert set(DEFAULT_N_POPULATION_PER_LHS_CELL_BY_SIZE) == set(MCTuplesSize)


@pytest.mark.parametrize("size, n_population_per_lhs_cell", list(DEFAULT_N_POPULATION_PER_LHS_CELL_BY_SIZE.items()))
def test_the_default_population_holds_a_whole_number_of_candidates_per_lhs_cell(size, n_population_per_lhs_cell):
    """`DEFAULT_N_POPULATION` holds 1 candidate for each LHS cell where 2 free lanes of the largest size cross, and a
    whole number of candidates for each such LHS cell of a smaller size, so that every LHS cell gets the same number."""
    # --- act / assert -----------------
    assert n_population_per_lhs_cell * size.n_free_lower_half_lhs_lanes**2 == DEFAULT_N_POPULATION
