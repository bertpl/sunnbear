"""`SearchTimeEstimator` estimates the wall-clock time of a max-div search of suite selection, from 2 constants."""

from dataclasses import dataclass


# ==================================================================================================
#  SearchTimeEstimator
# ==================================================================================================
@dataclass(frozen=True)
class SearchTimeEstimator:
    """A `SearchTimeEstimator` estimates how long the searches of 1 selector class take, at that class's workers.

    The time of 1 iteration of 1 worker, in a search among N candidates, is modeled as::

        sec_per_iteration_at_zero_candidates + sec_per_iteration_per_pool_candidate * N

    A search's time is its iterations per worker times that, because its workers run side by side. The 2 constants are
    measured on the maintainer's machine, at the selector class's `n_search_workers`, and hold only for that worker
    count. Suite selection turns a budget in hours into iteration counts with them, so they set how long a run takes,
    never which suites it selects: a run on any machine selects the same suites.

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
