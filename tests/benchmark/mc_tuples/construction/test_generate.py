"""`generate_mc_tuples_with_callback`, which `generate_mc_tuples` runs:

- builds nested sizes that are symmetric under rotations by 90 degrees, with means of exactly 0.5, exactly 1 tuple per
  LHS lane and per tile, and an entropy of at least `MIN_ENTROPY_BITS` in every value;
- reports each size, with the results of its 3 solves in order;
- gives each size's solves the iterations per worker of `MCTuplesIterationBudgets`;
- builds the same set from the same arguments.
"""

import math

import numpy as np
import pytest

from sunnbear._core.benchmark.mc_tuples import (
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


def _pick_each_square_s_last_candidate(self: MCTuplesRefinementSolve) -> MCTuplesSolveResult:
    """Replace `MCTuplesRefinementSolve.run`: pick the last candidate of each square, without running max-div."""
    n_candidates_per_block = self.n_candidates_per_base_tuple + 1
    new = self.population.base_tuple_array[n_candidates_per_block - 1 :: n_candidates_per_block]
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
    and reports each size in order, with the results of the cell selection and the 2 refinements.

    Only the structure is asserted: the few iterations of a test leave the spread far from a full run's.
    """
    # --- arrange ----------------------
    results: list[MCTuplesSizeResult] = []
    settings = MCTuplesConstructionSettings(
        iteration_budget_factor=0.01,
        n_workers=2,
        max_size=MCTuplesSize.SIZE_64,
        n_cell_selection_candidates_per_free_cell=2,
        n_refinement_candidates_per_base_tuple=16,
    )

    # --- act --------------------------
    tuples = generate_mc_tuples_with_callback(settings, on_size_finished=results.append)

    # --- assert -----------------------
    assert tuples.size == 64
    assert [int(result.size) for result in results] == [4, 16, 64]
    _assert_valid_nested_set(tuples, results)
    for result in results:
        assert [solve_result.name for solve_result in result.solve_results] == [
            "cell selection",
            "refinement 1",
            "refinement 2",
        ]
        assert result.base_tuple_array.shape == (int(result.size) // 4, 2)
        assert all(solve_result.solution.score_checkpoints for solve_result in result.solve_results)


def test_the_construction_selects_and_refines_each_size_and_builds_the_next_on_it(monkeypatch):
    """With the solves replaced by stubs that run no max-div, the construction builds a valid nested set, and for each
    size every refinement moves each new base tuple of the solve before it within its LHS cell of the size, and keeps
    the size below's base tuples."""
    # --- arrange ----------------------
    monkeypatch.setattr(MCTuplesCellSelectionSolve, "run", _take_the_starting_selection)
    monkeypatch.setattr(MCTuplesRefinementSolve, "run", _pick_each_square_s_last_candidate)
    results: list[MCTuplesSizeResult] = []
    settings = MCTuplesConstructionSettings(
        iteration_budget_factor=1.0, max_size=MCTuplesSize.SIZE_64, n_cell_selection_candidates_per_free_cell=1
    )

    # --- act --------------------------
    tuples = generate_mc_tuples_with_callback(settings, on_size_finished=results.append)

    # --- assert -----------------------
    assert tuples.size == 64
    assert [int(result.size) for result in results] == [4, 16, 64]
    _assert_valid_nested_set(tuples, results)
    for result in results:
        n_required_base_tuples = result.size.n_required // 4
        assert len(result.solve_results) == 3
        for before, after in zip(result.solve_results[:-1], result.solve_results[1:], strict=True):
            assert np.array_equal(
                before.base_tuple_array[:n_required_base_tuples], after.base_tuple_array[:n_required_base_tuples]
            )
            assert not np.any(
                before.base_tuple_array[n_required_base_tuples:] == after.base_tuple_array[n_required_base_tuples:]
            )
            assert np.array_equal(
                result.size.lhs_lane_indices(before.base_tuple_array),
                result.size.lhs_lane_indices(after.base_tuple_array),
            )


def test_generate_mc_tuples_returns_the_largest_size_with_means_of_exactly_0_5(monkeypatch):
    """`generate_mc_tuples` returns the largest size, with means of exactly 0.5."""
    # --- arrange ----------------------
    monkeypatch.setattr(MCTuplesCellSelectionSolve, "run", _take_the_starting_selection)
    monkeypatch.setattr(MCTuplesRefinementSolve, "run", _pick_each_square_s_last_candidate)

    # --- act --------------------------
    tuples = generate_mc_tuples(
        iteration_budget_factor=1.0, max_size=MCTuplesSize.SIZE_64, n_cell_selection_candidates_per_free_cell=1
    )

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
        return _pick_each_square_s_last_candidate(self)

    monkeypatch.setattr(MCTuplesCellSelectionSolve, "run", _record_cell_selection_iterations)
    monkeypatch.setattr(MCTuplesRefinementSolve, "run", _record_refinement_iterations)
    settings = MCTuplesConstructionSettings(
        iteration_budget_factor=2.5, max_size=MCTuplesSize.SIZE_64, n_cell_selection_candidates_per_free_cell=1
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
            ("refinement 1", budgets.n_refinement_iterations_per_worker(size)),
            ("refinement 2", budgets.n_refinement_iterations_per_worker(size)),
        )
    ]


@pytest.mark.only_with_numba_jit
def test_2_constructions_with_the_same_arguments_give_the_same_set():
    """Repeating a construction with the same seed and worker count gives the same set, because every max-div worker
    runs a budget of iterations, not of time."""
    # --- act --------------------------
    tuple_arrays = [
        generate_mc_tuples(
            iteration_budget_factor=0.01,
            n_workers=2,
            max_size=MCTuplesSize.SIZE_16,
            n_cell_selection_candidates_per_free_cell=4,
            n_refinement_candidates_per_base_tuple=16,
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
        (
            {"iteration_budget_factor": 1.0, "n_cell_selection_candidates_per_free_cell": 0},
            "n_cell_selection_candidates_per_free_cell must be at least 1",
        ),
        (
            {"iteration_budget_factor": 1.0, "n_refinement_candidates_per_base_tuple": 0},
            "n_refinement_candidates_per_base_tuple must be at least 1",
        ),
    ],
)
def test_generate_mc_tuples_rejects_invalid_arguments(arguments, message):
    """A factor that is not above 0, no workers, an unknown size, or no candidates per free cell or per base tuple raise
    a `ValueError`."""
    # --- act / assert -----------------
    with pytest.raises(ValueError, match=message):
        generate_mc_tuples(**arguments)
