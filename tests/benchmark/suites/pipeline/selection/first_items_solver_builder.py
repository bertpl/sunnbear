"""`FirstItemsSolverBuilder` replaces max-div's parallel solver builder in the tests of the suite selectors.

`record_distance_storage_choices` also records how the suite selectors ask max-div to store the distances.
"""

from collections.abc import Mapping
from types import SimpleNamespace

import pytest
from max_div.metrics import DistanceMetric
from max_div.solver import DistanceStorageType

# The suite selectors build their searches with the class at this path.
PARALLEL_SOLVER_BUILDER_PATH = (
    "sunnbear._core.benchmark.suites.pipeline.selection.suite_selector.ParallelMaxDivSolverBuilder"
)


class FirstItemsSolverBuilder:
    """`FirstItemsSolverBuilder` stands in for max-div's solver builder, and selects the first k items."""

    def __init__(self, max_div_problem: object) -> None:
        """Keep the problem, whose `k` sets the number of items to select."""
        self.max_div_problem = max_div_problem

    def with_seed(self, seed: int) -> "FirstItemsSolverBuilder":
        """Return the builder, which ignores the seed."""
        return self

    def with_distance_storage(
        self,
        storage_type: DistanceStorageType,
        *,
        per_distance: Mapping[DistanceMetric, DistanceStorageType] | None = None,
    ) -> "FirstItemsSolverBuilder":
        """Return the builder, which ignores the storage types."""
        return self

    def with_workers(self, target_duration: object, n_workers: int) -> "FirstItemsSolverBuilder":
        """Return the builder, which ignores the iterations and the workers."""
        return self

    def build(self) -> "FirstItemsSolverBuilder":
        """Return the builder, which also acts as its solver."""
        return self

    def solve(self, verbosity: object) -> SimpleNamespace:
        """Return a solution that selects the first k items."""
        return SimpleNamespace(i_selected=list(range(self.max_div_problem.k)))


def record_distance_storage_choices(
    monkeypatch: pytest.MonkeyPatch,
) -> list[tuple[DistanceStorageType, dict[str, DistanceStorageType]]]:
    """Return a list that collects the arguments of each `with_distance_storage` call of the suite selectors' searches.

    Each entry holds the call's `storage_type`, and its `per_distance` mapping with each metric replaced by its label.
    The searches run with `FirstItemsSolverBuilder`.
    """
    choices: list[tuple[DistanceStorageType, dict[str, DistanceStorageType]]] = []

    class RecordingSolverBuilder(FirstItemsSolverBuilder):
        """A `RecordingSolverBuilder` records the storage types that it gets."""

        def with_distance_storage(
            self,
            storage_type: DistanceStorageType,
            *,
            per_distance: Mapping[DistanceMetric, DistanceStorageType] | None = None,
        ) -> "RecordingSolverBuilder":
            """Record the storage types, and return the builder."""
            choices.append((storage_type, {metric.label: value for metric, value in (per_distance or {}).items()}))
            return self

    monkeypatch.setattr(PARALLEL_SOLVER_BUILDER_PATH, RecordingSolverBuilder)
    return choices
