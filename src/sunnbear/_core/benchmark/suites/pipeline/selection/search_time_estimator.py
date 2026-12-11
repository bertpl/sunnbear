"""`SearchTimeEstimator` models the wall-clock time of the max-div searches of suite selection."""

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
    iterations count once, not once per worker, because the workers run in parallel. The constants are measured on the
    maintainer's machine, at the selector class's `n_search_workers`, and hold only for that worker count.

    No other code reads the constants: the estimator gives every quantity that suite selection needs.

    Attributes:
        fixed_sec_per_search: alpha_0, the part of a search's time that does not grow with its iterations, mostly the
            start of its workers, in seconds. It is a constant of the fit: every search runs at least 1 iteration.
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

    def estimate_iterations_sec(self, n_candidates: int, *, iterations_per_worker: float) -> float:
        """Return the estimated seconds of the iterations of a search among `n_candidates` candidates.

        The seconds leave out the fixed time per search, which `estimate_search_sec` adds.
        """
        return iterations_per_worker * self.estimate_iteration_sec(n_candidates)

    def estimate_search_sec(self, n_candidates: int, *, iterations_per_worker: float) -> float:
        """Return the estimated seconds of a search among `n_candidates` candidates, at `iterations_per_worker`.

        The seconds are the fixed time per search plus those of the iterations.
        """
        return self.fixed_sec_per_search + self.estimate_iterations_sec(
            n_candidates, iterations_per_worker=iterations_per_worker
        )

    def compute_iterations_per_worker(self, n_candidates: int, *, target_sec: float) -> int:
        """Return the iterations per worker that make a search among `n_candidates` candidates take `target_sec`.

        The iterations fill what the fixed time per search leaves of `target_sec`. The count is rounded to the nearest
        whole number, and is at least 1, so the search's estimated time differs from `target_sec` by at most the time
        of half an iteration, unless `target_sec` is shorter than the fixed time and that half iteration.
        """
        return max(1, round((target_sec - self.fixed_sec_per_search) / self.estimate_iteration_sec(n_candidates)))
