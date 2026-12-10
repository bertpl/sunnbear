"""`SearchTimeEstimator` models the wall-clock time of the max-div searches of suite selection."""

from dataclasses import dataclass


# ==================================================================================================
#  SearchTimeEstimator
# ==================================================================================================
@dataclass(frozen=True)
class SearchTimeEstimator:
    """A `SearchTimeEstimator` converts between the iterations per worker and the time of a selector class's searches.

    It estimates a search's seconds from its iterations per worker, and gives the iterations per worker of a target
    time.

    The time of 1 iteration of 1 worker, in a search among N candidates, is modeled as::

        sec_per_iteration_at_zero_candidates + sec_per_iteration_per_pool_candidate * N

    A search's time is its iterations per worker times the time of 1 iteration, because its workers run in parallel.
    Its constants are measured on the maintainer's machine, at the selector class's `n_search_workers`, and hold only
    for that worker count.

    Attributes:
        sec_per_iteration_at_zero_candidates: The part of an iteration's time that does not grow with the number of
            candidates, in seconds.
        sec_per_iteration_per_pool_candidate: The growth of an iteration's time per candidate of the search's pool, in
            seconds.
    """

    sec_per_iteration_at_zero_candidates: float
    sec_per_iteration_per_pool_candidate: float

    def estimate_iteration_sec(self, n_candidates: int) -> float:
        """Return the estimated seconds of 1 iteration of 1 worker, in a search among `n_candidates` candidates."""
        return self.sec_per_iteration_at_zero_candidates + self.sec_per_iteration_per_pool_candidate * n_candidates

    def estimate_search_sec(self, n_candidates: int, *, iterations_per_worker: int) -> float:
        """Return the estimated seconds of a search among `n_candidates` candidates, at `iterations_per_worker`."""
        return iterations_per_worker * self.estimate_iteration_sec(n_candidates)

    def compute_iterations_per_worker(self, n_candidates: int, *, target_sec: float) -> int:
        """Return the iterations per worker that make a search among `n_candidates` candidates take `target_sec`.

        The count is at least 1 and otherwise rounded to the nearest whole number, so the search's estimated time lies
        within half an iteration of `target_sec` whenever that target is at least half an iteration.
        """
        return max(1, round(target_sec / self.estimate_iteration_sec(n_candidates)))
