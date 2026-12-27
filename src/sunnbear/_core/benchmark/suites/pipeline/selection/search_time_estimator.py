"""`SearchTimeEstimator` models the wall-clock time of the max-div searches of suite selection."""

import math
from collections.abc import Mapping
from dataclasses import dataclass

# The iterations per worker of a search are rounded up to this many significant digits: the time model is not precise
# enough for more, and a round budget such as 1,040,000 reads better than 1,032,582 in a run's log.
ITERATIONS_SIGNIFICANT_DIGITS = 3


# ==================================================================================================
#  SearchTimeEstimator
# ==================================================================================================
@dataclass(frozen=True)
class SearchTimeEstimator:
    """A `SearchTimeEstimator` converts between the iterations per worker and the time of a selector class's searches.

    The time of a search at I iterations per worker is modeled as ``setup_sec + I * sec_per_worker_iteration``, with
    the `SearchTimeConstants` of the size of the suite that the search selects; every method raises `ValueError` for a
    suite size without constants.

    The constants of each suite size are measured, not derived from the size of the search's pool, because a search's
    setup and its time per iteration change with how max-div stores the pool's distances: a full matrix while it fits
    in memory, distances computed on demand beyond that. The exception is the time per iteration of the search for
    the largest suite, which a selector class may extrapolate to a larger pool.

    The constants hold only:

    - for the selector class's `n_search_workers`;
    - on the maintainer's machine;
    - with the max-div version of their measurement;
    - for the pool of their measurement. For every search but the largest, that pool is the members of the next
      larger suite, so its size is fixed; the pool of the search that selects the largest suite is the series'
      candidates, whose number grows with the catalog, so that search's constants need remeasuring or extrapolating
      as the catalog grows.

    No other code reads the constants: the estimator computes every search time and iteration count of suite selection.

    Attributes:
        constants_by_suite_size: The measured constants of each search, keyed by the size of the suite that it
            selects.
    """

    constants_by_suite_size: Mapping[int, "SearchTimeConstants"]

    def estimate_search_sec(self, suite_size: int, *, iterations_per_worker: float) -> float:
        """Return the estimated seconds of the search for a suite of `suite_size`, at `iterations_per_worker`."""
        constants = self._get_constants(suite_size)
        return constants.setup_sec + iterations_per_worker * constants.sec_per_worker_iteration

    def estimate_total_search_sec(self, iterations_per_worker_by_suite_size: Mapping[int, float]) -> float:
        """Return the estimated seconds of the searches that select the suites of each size, in all.

        `iterations_per_worker_by_suite_size` keys each search's iterations per worker by the size of the suite that it
        selects.
        """
        return sum(
            self.estimate_search_sec(size, iterations_per_worker=iterations_per_worker)
            for size, iterations_per_worker in iterations_per_worker_by_suite_size.items()
        )

    def compute_iterations_per_worker(self, suite_size: int, *, target_sec: float) -> int:
        """Return the iterations per worker that make the search that selects a suite of `suite_size` take `target_sec`.

        The setup time is subtracted from `target_sec`, and the iterations per worker are computed for the time that
        remains.

        The count is rounded up to `ITERATIONS_SIGNIFICANT_DIGITS` significant digits, and is at least 1. So the
        search's estimated time is at least `target_sec`, and exceeds it by at most:

        - a fraction ``10**(1 - ITERATIONS_SIGNIFICANT_DIGITS)`` of the time of its iterations, for a count of
          ``10**ITERATIONS_SIGNIFICANT_DIGITS`` or more;
        - less than the time of 1 iteration, for a smaller count.

        If `target_sec` is at most the setup time, the count is 1, and the estimated time exceeds `target_sec` by at
        least the time of 1 iteration.
        """
        constants = self._get_constants(suite_size)
        exact_iterations_per_worker = (target_sec - constants.setup_sec) / constants.sec_per_worker_iteration
        if exact_iterations_per_worker <= 1:
            return 1
        else:
            # `rounding_step` is the place value of the last kept significant digit, and at least 1, so a count below
            # ``10**ITERATIONS_SIGNIFICANT_DIGITS`` is rounded up to a whole number.
            rounding_step = 10 ** max(
                0, math.floor(math.log10(exact_iterations_per_worker)) + 1 - ITERATIONS_SIGNIFICANT_DIGITS
            )
            # Subtracting `1e-9` keeps a count that differs from a multiple of `rounding_step` only by floating-point
            # rounding error, such as 499.99999999999994, at that multiple, not 1 step above it.
            return rounding_step * math.ceil(exact_iterations_per_worker / rounding_step - 1e-9)

    def compute_iterations_per_worker_per_candidate(
        self, n_candidates_by_suite_size: Mapping[int, int], *, target_sec: float
    ) -> float:
        """Return the iterations per worker per candidate that make the given searches take `target_sec` in all.

        `n_candidates_by_suite_size` keys each search by the size of the suite that it selects. Each search's
        iterations per worker are the returned rate times its number of candidates, and each search also takes its
        setup time.

        The rate is not rounded, and it is 0 or negative when `target_sec` does not exceed the setup times of all
        searches.
        """
        total_setup_sec = sum(self._get_constants(size).setup_sec for size in n_candidates_by_suite_size)
        total_iterations_sec_at_1_iteration_per_worker_per_candidate = sum(
            n_candidates * self._get_constants(size).sec_per_worker_iteration
            for size, n_candidates in n_candidates_by_suite_size.items()
        )
        return (target_sec - total_setup_sec) / total_iterations_sec_at_1_iteration_per_worker_per_candidate

    # --------------------------------------------------------------------------
    #  Helpers
    # --------------------------------------------------------------------------
    def _get_constants(self, suite_size: int) -> "SearchTimeConstants":
        """Return the constants of the search that selects a suite of `suite_size`, or raise when none were measured."""
        if suite_size in self.constants_by_suite_size:
            return self.constants_by_suite_size[suite_size]
        else:
            raise ValueError(
                f"No search time constants were measured for suites of {suite_size} test problems; the selector "
                f"class's estimator needs constants for every suite size of its series."
            )


# ==================================================================================================
#  SearchTimeConstants
# ==================================================================================================
@dataclass(frozen=True)
class SearchTimeConstants:
    """`SearchTimeConstants` are the setup time and time per worker iteration of 1 search, fitted to measured times.

    Attributes:
        setup_sec: The part of the search's time that does not grow with its iterations, in seconds: mostly max-div
            starting its worker processes and building the distances of the search's pool. It is the intercept of the
            fit, not a measured time, because no search runs 0 iterations.
        sec_per_worker_iteration: The wall-clock time of 1 iteration of each worker, in seconds. The workers run in
            parallel, so the search's time grows with the iterations per worker, not with their total over all
            workers.
    """

    setup_sec: float
    sec_per_worker_iteration: float
