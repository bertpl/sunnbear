"""`FirstItemsSolverBuilder` replaces max-div's parallel solver builder in the tests of the suite selectors."""

from types import SimpleNamespace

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

    def with_distance_storage(self, storage_type: object) -> "FirstItemsSolverBuilder":
        """Return the builder, which ignores the storage type."""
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
