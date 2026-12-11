"""`SearchTimeEstimator` models the wall-clock time of the max-div searches of suite selection."""

from collections.abc import Sequence
from dataclasses import dataclass


# ==================================================================================================
#  SearchTimeEstimator
# ==================================================================================================
@dataclass(frozen=True)
class SearchTimeEstimator:
    """A `SearchTimeEstimator` converts between the iterations per worker and the time of a selector class's searches.

    The time of a search among N candidates, at I iterations per worker, is modeled as::

        fixed_sec_per_search + I * (sec_per_iteration_at_zero_candidates + sec_per_iteration_per_pool_candidate * N)

    or T = alpha_0 + alpha_1*I + alpha_2*I*N, where each index counts the factors that its constant multiplies. The
    time grows with the iterations per worker, not with their total over all workers, because the workers run in
    parallel.

    The constants are measured on the maintainer's machine, at the selector class's `n_search_workers`, and hold only
    for that worker count. No other code reads the constants: the estimator computes every search time and iteration
    count of suite selection.

    Attributes:
        fixed_sec_per_search: alpha_0, the part of a search's time that does not grow with its iterations, mostly the
            start of its workers, in seconds. alpha_0 is the intercept of the fit, not a measured time, because no
            search runs 0 iterations.
        sec_per_iteration_at_zero_candidates: alpha_1, the part of an iteration's time that does not grow with the
            number of candidates, in seconds.
        sec_per_iteration_per_pool_candidate: alpha_2, the growth of an iteration's time per candidate of the
            search's pool, in seconds.
    """

    fixed_sec_per_search: float
    sec_per_iteration_at_zero_candidates: float
    sec_per_iteration_per_pool_candidate: float

    def estimate_iteration_sec(self, n_candidates: int) -> float:
        """Return the estimated seconds of 1 iteration of 1 worker, in a search among `n_candidates` candidates."""
        return self.sec_per_iteration_at_zero_candidates + self.sec_per_iteration_per_pool_candidate * n_candidates

    def estimate_search_sec(self, n_candidates: int, *, iterations_per_worker: float) -> float:
        """Return the estimated seconds of a search among `n_candidates` candidates, at `iterations_per_worker`."""
        return self.fixed_sec_per_search + iterations_per_worker * self.estimate_iteration_sec(n_candidates)

    def compute_iterations_per_worker(self, n_candidates: int, *, target_sec: float) -> int:
        """Return the iterations per worker that make a search among `n_candidates` candidates take `target_sec`.

        The iterations take the part of `target_sec` that remains after the fixed time per search.

        The count is rounded to the nearest whole number, and is at least 1, so the search's estimated time differs
        from `target_sec` by at most the time of half an iteration, unless `target_sec` is shorter than the fixed time
        per search plus the time of half an iteration.
        """
        return max(1, round((target_sec - self.fixed_sec_per_search) / self.estimate_iteration_sec(n_candidates)))

    def compute_iterations_per_worker_per_candidate(
        self, n_candidates_per_search: Sequence[int], *, target_sec: float
    ) -> float:
        """Return the iterations per worker per candidate that make the given searches take `target_sec` in all.

        `n_candidates_per_search` holds the number of candidates of each search. Each search's iterations per worker
        are the returned rate times its number of candidates, and each search also takes the fixed time per search.
        """
        fixed_sec = self.fixed_sec_per_search * len(n_candidates_per_search)
        iterations_sec_at_1_iteration_per_worker_per_candidate = sum(
            n_candidates * self.estimate_iteration_sec(n_candidates) for n_candidates in n_candidates_per_search
        )
        return (target_sec - fixed_sec) / iterations_sec_at_1_iteration_per_worker_per_candidate
