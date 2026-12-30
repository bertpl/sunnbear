"""`GridSubsetSelector` picks an evenly spread subset of a grid's cells with a max-div solve.

max-div is a library that picks, from a set of items, a subset whose items lie as far apart as possible, under
constraints on the picked items.

A cell is 1 combination of the axes' values, as 1 index per axis. The max-div problem of a grid with `d` axes is:

- **Items:** all cells of a small grid. For a large grid, `select_spread_grid_cells` first picks an evenly spread
  preselection of the cells, because the time of a solve grows with the number of items.
- **Vector of an item:** the cell's position in the unit cube, 1 number in ``[0, 1]`` per axis.
- **Objective:** the geometric mean, over the picked cells, of the Euclidean distance to the nearest other picked cell.

  max-div computes it with an approximate logarithm of its own, because the last bits of the exact logarithm depend on
  the platform's math library, so a solve could then pick other cells on another platform.
- **Constraints:**
  - all `2^d` corners of the grid are picked;
  - each index between the 2 ends of an axis is used at least as often as the indices of that axis are used on average,
    rounded down.

The solve starts from the corners, to which max-div adds 1 cell at a time, chosen at random but far from the cells that
it already holds (`_CornersFirstInitialization`).

The 2 ends of an axis have no constraint of their own, because the corners alone can already use them more often than
the other indices.

max-div can leave the constraint of an index unmet, for example where `n_tuples` is too small for all axes together.
That only makes the subset a little less even. A missing corner is an error.

max-div does not guarantee the same result on every platform, because the order in which its compiled code adds numbers
can differ. A few grids can therefore get other cells on another platform, or with another version of max-div or numba.
"""

import functools
import itertools
import math
import os
from dataclasses import dataclass
from fractions import Fraction
from typing import TYPE_CHECKING

import numpy as np
from max_div import Constraint, MaxDivProblem
from max_div.metrics import DistanceMetric, DiversityMetric
from max_div.solver import (
    DistanceStorageType,
    InitializationStrategy,
    MaxDivSolverBuilder,
    Verbosity,
    iterations,
)

from sunnbear._core.utils.sampling import MAX_SHARE_OF_SPREAD_GRID_CELLS, select_spread_grid_cells

if TYPE_CHECKING:
    # max-div exports no public name for the state that it passes to an initialization strategy
    from max_div._core.solver._solver_state import SolverState

# This environment variable, set to ``1``, switches to `GridSubsetSelectionSettings.for_tests`. Only the test suite
# sets it. An environment variable also reaches the processes that a test starts.
_FAST_SELECTION_ENV_VAR = "SUNNBEAR_TESTS_FAST_GRID_SUBSET_SELECTION"
# The constraint on the corners outweighs the constraints on the indices of the axes, so max-div meets it first.
_CORNER_CONSTRAINT_WEIGHT = 10.0
_SEED = 1


# ==================================================================================================
#  GridSubsetSelector
# ==================================================================================================
@dataclass(frozen=True, kw_only=True)
class GridSubsetSelector:
    """`GridSubsetSelector` picks `n_tuples` cells of a grid, as the module docstring describes.

    Attributes:
        positions_per_axis: The position in ``[0, 1]`` of each index of each axis, 0 for the first index and 1 for the
            last. Each axis has at least 2 indices.
        n_tuples: The number of cells to pick: at least the number of corners, `2^d`, and at most the number of cells of
            the grid.
        settings: The settings that trade the evenness of the picked cells for the time of the solve.
    """

    positions_per_axis: tuple[tuple[float, ...], ...]
    n_tuples: int
    settings: "GridSubsetSelectionSettings"

    # --------------------------------------------------------------------------
    #  Main API
    # --------------------------------------------------------------------------
    @functools.cache  # noqa: B019 -- the few hundred selectors of the catalog are small, and equal ones share 1 result
    def select_cells(self) -> tuple[tuple[int, ...], ...]:
        """Return the picked cells, each as 1 index per axis: the corners first, then the others in a fixed order.

        The solve has a fixed seed and a fixed number of iterations, so equal selectors pick the same cells on 1
        machine. Each process caches the cells of the selectors that it ran.

        Raises:
            RuntimeError: If max-div leaves out a corner of the grid.
        """
        if self.n_tuples == self._n_corners:
            return self._corners
        else:
            cells = self._build_items()
            if self.n_tuples < len(cells):
                cells = cells[self._solve_max_div_problem(cells)]
            return tuple(map(tuple, cells.tolist()))

    # --------------------------------------------------------------------------
    #  Helpers
    # --------------------------------------------------------------------------
    @property
    def _shape(self) -> tuple[int, ...]:
        """Return the number of indices of each axis."""
        return tuple(len(positions) for positions in self.positions_per_axis)

    @property
    def _corners(self) -> tuple[tuple[int, ...], ...]:
        """Return the corner cells of the grid, the last axis varying fastest."""
        return tuple(itertools.product(*((0, n_values - 1) for n_values in self._shape)))

    @property
    def _n_corners(self) -> int:
        """Return the number of corners of the grid, `2^d`."""
        return 2 ** len(self._shape)

    def _build_items(self) -> np.ndarray:
        """Return the cells that max-div picks from, 1 row of indices per cell, the corners first.

        If a preselection holds less than the share `MAX_SHARE_OF_SPREAD_GRID_CELLS` of the grid's cells, max-div picks
        from that preselection. Otherwise, it picks from all cells of the grid. A preselection holds at least `n_tuples`
        cells.
        """
        n_cells = math.prod(self._shape)
        preselection_size = max(self.settings.preselection_size, self.n_tuples)
        if preselection_size < MAX_SHARE_OF_SPREAD_GRID_CELLS * n_cells:
            return select_spread_grid_cells(n_selected=preselection_size, shape=self._shape, include_corners=True)
        else:
            flat_corners = np.ravel_multi_index(tuple(np.transpose(self._corners)), self._shape)
            flat_cells = np.concatenate([flat_corners, np.setdiff1d(np.arange(n_cells), flat_corners)])
            return np.stack(np.unravel_index(flat_cells, self._shape), axis=1)

    def _solve_max_div_problem(self, cells: np.ndarray) -> np.ndarray:
        """Return the indices of the rows of `cells` that max-div picks, ascending."""
        # max-div computes in float32
        positions = np.stack(
            [np.array(positions)[cells[:, i_axis]] for i_axis, positions in enumerate(self.positions_per_axis)], axis=1
        ).astype(np.float32)
        problem = MaxDivProblem.new(
            positions,
            self.n_tuples,
            distance_metric=DistanceMetric.l2_euclidean(),
            diversity_metric=DiversityMetric.approx_geomean_separation(),
            constraints=self._build_constraints(cells),
        )
        # a distance over a few axes costs little to compute, so a distance matrix would mostly cost memory
        solver = (
            MaxDivSolverBuilder(problem)
            .with_preset(iterations(self.settings.n_iterations_per_tuple * self.n_tuples))
            .set_initialization_strategy(_CornersFirstInitialization(n_corners=self._n_corners))
            .with_distance_storage(DistanceStorageType.LAZY)
            .with_seed(_SEED)
            .build()
        )
        i_selected = np.sort(np.asarray(solver.solve(verbosity=Verbosity.SILENT).i_selected))
        if not np.array_equal(i_selected[: self._n_corners], np.arange(self._n_corners)):
            raise RuntimeError(
                f"max-div left out a corner of the grid of shape {self._shape}, for n_tuples={self.n_tuples}."
            )
        else:
            return i_selected

    def _build_constraints(self, cells: np.ndarray) -> list[Constraint]:
        """Return the constraint on the corners, and 1 lower limit per index between the ends of an axis.

        The limit of an index is the average number of cells per index, rounded down. The corners alone use each end of
        an axis `2^d/2` times, so the average depends on that number:

        - if it is at most `n_tuples/n_values`, the average is `n_tuples/n_values`, taken over all indices of the axis;
        - if it is larger, the average is ``(n_tuples - 2^d)/(n_values - 2)``: the cells that are not corners, divided
          over the indices between the ends.

        The average that applies is always the smaller of these 2 values.

        The limit of an index never exceeds the number of items that use the index, because there are at least
        `n_tuples` items, and they use the indices of each axis evenly.
        """
        constraints = [
            Constraint(range(self._n_corners), self._n_corners, self._n_corners, weight=_CORNER_CONSTRAINT_WEIGHT)
        ]
        for i_axis, n_values in enumerate(self._shape):
            if n_values > 2:
                average_n_cells = min(
                    Fraction(self.n_tuples, n_values), Fraction(self.n_tuples - self._n_corners, n_values - 2)
                )
                if average_n_cells >= 1:
                    for index in range(1, n_values - 1):
                        i_items = np.flatnonzero(cells[:, i_axis] == index).tolist()
                        constraints.append(Constraint(i_items, math.floor(average_n_cells), self.n_tuples))
        return constraints


# ==================================================================================================
#  GridSubsetSelectionSettings
# ==================================================================================================
@dataclass(frozen=True, kw_only=True)
class GridSubsetSelectionSettings:
    """`GridSubsetSelectionSettings` holds the settings that trade the evenness of a subset for the time of its solve.

    Other settings pick other cells, so the parameter tuples of the catalog depend on them.

    Attributes:
        preselection_size: The number of cells of the preselection of a large grid.
        n_iterations_per_tuple: The number of max-div iterations per picked cell.
    """

    preselection_size: int
    n_iterations_per_tuple: int

    # --------------------------------------------------------------------------
    #  Factory methods
    # --------------------------------------------------------------------------
    @classmethod
    def from_environment(cls) -> "GridSubsetSelectionSettings":
        """Return the settings of the catalog, or those of the tests if the test suite's environment variable is set."""
        if os.environ.get(_FAST_SELECTION_ENV_VAR) == "1":
            return cls.for_tests()
        else:
            return cls.for_catalog()

    @classmethod
    def for_catalog(cls) -> "GridSubsetSelectionSettings":
        """Return the settings that pick the parameter tuples of sunnbear's test problems."""
        return cls(preselection_size=10_000, n_iterations_per_tuple=10)

    @classmethod
    def for_tests(cls) -> "GridSubsetSelectionSettings":
        """Return faster settings, for tests that need valid tuples of a recipe, but not the best-spread ones."""
        return cls(preselection_size=1_000, n_iterations_per_tuple=1)


# ==================================================================================================
#  _CornersFirstInitialization
# ==================================================================================================
class _CornersFirstInitialization(InitializationStrategy):
    """`_CornersFirstInitialization` starts a solve from the corners, and lets max-div add the other cells 1 by 1.

    By default, max-div starts a constrained solve from a selection that an interior-point solver finds. The rounding
    errors of that solver can differ between 2 equal solves on the same machine, which can then pick different cells.
    This strategy uses no such solver.
    """

    def __init__(self, *, n_corners: int) -> None:
        """Hold the number of corners, which are the first items of the max-div problem."""
        super().__init__()
        self._n_corners = n_corners
        self._strategy_for_other_cells = InitializationStrategy.constraint_aware_diverse(batch_size=1, nc=1)

    def set_seed(self, seed: int | np.int64) -> None:
        """Set the seed of the random choices."""
        super().set_seed(seed)
        self._strategy_for_other_cells.set_seed(seed)

    def get_next_samples(self, state: "SolverState", k_remaining: int | np.int32) -> np.ndarray:
        """Return the corners for an empty selection, and otherwise the next cell."""
        if state.n_selected == 0:
            return np.arange(self._n_corners, dtype=np.int32)
        else:
            return self._strategy_for_other_cells.get_next_samples(state, k_remaining)
