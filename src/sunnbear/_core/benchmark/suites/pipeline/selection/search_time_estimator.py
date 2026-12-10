"""`SearchTimeEstimator` estimates the wall-clock time of 1 iteration of a max-div search of suite selection."""

from dataclasses import dataclass


# ==================================================================================================
#  SearchTimeEstimator
# ==================================================================================================
@dataclass(frozen=True)
class SearchTimeEstimator:
    """A `SearchTimeEstimator` estimates the time of 1 iteration of the searches of 1 selector class.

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
