"""`MCTuplesGenerator`, which `generate_mc_tuples` runs:

- builds nested sizes that are symmetric under rotations by 90 degrees, with means of exactly 0.5, exactly 1 tuple per
  LHS lane and per tile, and an entropy of at least `MIN_ENTROPY_BITS` in every value;
- reports each size;
- gives each size's 2 solves `iteration_budget_factor` and their base iteration budgets;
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
    MCTuplesGenerator,
    MCTuplesSize,
    MCTuplesSizeResult,
    generate_mc_tuples,
)
from sunnbear._core.benchmark.mc_tuples.construction.refinement import MCTuplesRefinementSolve
from sunnbear._core.benchmark.mc_tuples.construction.selection import MCTuplesSelectionSolve


def _take_the_starting_selection(self: MCTuplesSelectionSolve) -> tuple[np.ndarray, None]:
    """Replace `MCTuplesSelectionSolve.run`: return the random starting selection, without running max-div."""
    new = self._initial_new_selection()
    return np.vstack([self.required_base_tuple_array, self.population.base_tuple_array[new]]), None


def _pick_each_cell_s_last_candidate(self: MCTuplesRefinementSolve) -> tuple[np.ndarray, None]:
    """Replace `MCTuplesRefinementSolve.run`: pick the last candidate of each LHS cell, without running max-div."""
    n_per_cell = self.n_random_candidates_per_cell + 1
    new = self.population.base_tuple_array[n_per_cell - 1 :: n_per_cell]
    return np.vstack([self.required_base_tuple_array, new]), None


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
#  MCTuplesGenerator and generate_mc_tuples
# ==================================================================================================
@pytest.mark.only_with_numba_jit
def test_generator_builds_nested_symmetric_sizes_and_reports_each_size():
    """A construction up to size 64 builds sizes 4, 16 and 64 as a valid nested set (`_assert_valid_nested_set`),
    and reports each size in order.

    Only the structure is asserted: the few iterations of a test leave the spread far from a full run's.
    """
    # --- arrange ----------------------
    results: list[MCTuplesSizeResult] = []

    # --- act --------------------------
    generator = MCTuplesGenerator(n_workers=2, n_population=2**14, on_size_finished=results.append)
    tuples = generator.generate(iteration_budget_factor=0.006, max_size=MCTuplesSize.SIZE_64)

    # --- assert -----------------------
    assert tuples.size == 64
    assert [int(result.size) for result in results] == [4, 16, 64]
    _assert_valid_nested_set(tuples, results)
    assert all(result.refined_base_tuple_array.shape == (int(result.size) // 4, 2) for result in results)
    assert all(result.selection_solution.score_checkpoints for result in results)
    assert all(result.refinement_solution.score_checkpoints for result in results)


def test_generator_selects_and_refines_each_size_and_builds_the_next_on_it(monkeypatch):
    """With both solves replaced by stubs that run no max-div, the generator builds a valid nested set, and for each
    size it moves every selected new base tuple within its LHS cell of the largest size and keeps the size below's base
    tuples."""
    # --- arrange ----------------------
    monkeypatch.setattr(MCTuplesSelectionSolve, "run", _take_the_starting_selection)
    monkeypatch.setattr(MCTuplesRefinementSolve, "run", _pick_each_cell_s_last_candidate)
    results: list[MCTuplesSizeResult] = []

    # --- act --------------------------
    generator = MCTuplesGenerator(n_population=2**12, on_size_finished=results.append)
    tuples = generator.generate(iteration_budget_factor=1.0, max_size=MCTuplesSize.SIZE_64)

    # --- assert -----------------------
    assert tuples.size == 64
    assert [int(result.size) for result in results] == [4, 16, 64]
    _assert_valid_nested_set(tuples, results)
    for result in results:
        n_required_base_tuples = result.size.n_required // 4
        selected, refined = result.selected_base_tuple_array, result.refined_base_tuple_array
        assert np.array_equal(selected[:n_required_base_tuples], refined[:n_required_base_tuples])
        assert not np.any(selected[n_required_base_tuples:] == refined[n_required_base_tuples:])
        assert np.array_equal(max(MCTuplesSize).lhs_lane_indices(selected), max(MCTuplesSize).lhs_lane_indices(refined))
        assert result.selected_tuple_array.shape == (int(result.size), 2)


def test_generate_mc_tuples_returns_the_largest_size_with_means_of_exactly_0_5(monkeypatch):
    """`generate_mc_tuples` returns the largest size, with means of exactly 0.5."""
    # --- arrange ----------------------
    monkeypatch.setattr(MCTuplesSelectionSolve, "run", _take_the_starting_selection)
    monkeypatch.setattr(MCTuplesRefinementSolve, "run", _pick_each_cell_s_last_candidate)

    # --- act --------------------------
    tuples = generate_mc_tuples(iteration_budget_factor=1.0, max_size=MCTuplesSize.SIZE_64, n_population=2**12)

    # --- assert -----------------------
    assert tuples.size == 64
    assert [math.fsum(values) / 64 for values in (tuples.u, tuples.v)] == [0.5, 0.5]


def test_generator_gives_each_solve_the_factor_on_its_base_iteration_budget(monkeypatch):
    """Each size's solves get the factor passed to `generate` and a base budget per worker of `1600 + 32 * size`
    iterations for the selection and `16000` for the refinement."""
    # --- arrange ----------------------
    budgets: list[tuple[str, int, float, int]] = []

    def _record_selection_budget(self: MCTuplesSelectionSolve) -> tuple[np.ndarray, None]:
        """Record the selection's size, factor and base budget, then run the selection stub."""
        budgets.append(
            ("selection", int(self.size), self.settings.iteration_budget_factor, self._base_iteration_budget)
        )
        return _take_the_starting_selection(self)

    def _record_refinement_budget(self: MCTuplesRefinementSolve) -> tuple[np.ndarray, None]:
        """Record the refinement's size, factor and base budget, then run the refinement stub."""
        budgets.append(
            ("refinement", int(self.size), self.settings.iteration_budget_factor, self._base_iteration_budget)
        )
        return _pick_each_cell_s_last_candidate(self)

    monkeypatch.setattr(MCTuplesSelectionSolve, "run", _record_selection_budget)
    monkeypatch.setattr(MCTuplesRefinementSolve, "run", _record_refinement_budget)

    # --- act --------------------------
    MCTuplesGenerator(n_population=2**12).generate(iteration_budget_factor=2.5, max_size=MCTuplesSize.SIZE_64)

    # --- assert -----------------------
    assert budgets == [
        (solve, size, 2.5, base_iteration_budget)
        for size in (4, 16, 64)
        for solve, base_iteration_budget in (("selection", 1600 + 32 * size), ("refinement", 16000))
    ]


@pytest.mark.only_with_numba_jit
def test_2_constructions_with_the_same_arguments_give_the_same_set():
    """Repeating a construction with the same seed and worker count gives the same set, because every max-div worker
    runs a budget of iterations, not of time."""
    # --- act --------------------------
    tuple_arrays = [
        MCTuplesGenerator(n_workers=2, n_population=2**12)
        .generate(iteration_budget_factor=0.006, max_size=MCTuplesSize.SIZE_16)
        .tuple_array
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
