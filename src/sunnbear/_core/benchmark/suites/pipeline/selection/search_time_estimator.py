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

    The time of a search among N candidates at I iterations per worker is modeled as
    ``setup_sec + I * N * sec_per_candidate``. The `SearchTimeConstants` of the size of the suite
    that the search selects give both constants; the 2nd one depends on the range of pool sizes that N lies in.

    Every method raises `ValueError` for a suite size without constants.

    The constants hold only:

    - for the selector class's `n_search_workers`;
    - on the maintainer's machine;
    - with the max-div version of their measurement.

    No other code reads the constants: the estimator computes every search time and iteration count of suite selection.

    Attributes:
        constants_by_suite_size: The measured constants of each search, keyed by the size of the suite that it
            selects.
    """

    constants_by_suite_size: Mapping[int, "SearchTimeConstants"]

    def estimate_search_sec(self, suite_size: int, *, n_candidates: int, iterations_per_worker: float) -> float:
        """Return the estimated seconds of the search for a suite of `suite_size` among `n_candidates` candidates."""
        constants = self._get_constants(suite_size)
        return constants.setup_sec + iterations_per_worker * constants.compute_sec_per_worker_iteration(n_candidates)

    def compute_iterations_per_worker(self, suite_size: int, *, n_candidates: int, target_sec: float) -> int:
        """Return the iterations per worker that make the search for a suite of `suite_size` take `target_sec`.

        The search selects the suite among `n_candidates` candidates.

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
        exact_iterations_per_worker = (target_sec - constants.setup_sec) / constants.compute_sec_per_worker_iteration(
            n_candidates
        )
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
            n_candidates * self._get_constants(size).compute_sec_per_worker_iteration(n_candidates)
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
    """`SearchTimeConstants` are the setup time and the iteration times of 1 search, fitted to measured times.

    The time of 1 iteration of each worker is modeled as proportional to the number of candidates, at a time per
    candidate that depends on how max-div gets the distances between them.

    max-div stores each distance that the objective reads in a matrix, while all matrices together fit in half of the
    machine's memory. It computes the other distances on demand, which takes longer. So the time per candidate is
    constant within a range of pool sizes, and rises where 1 matrix fewer fits.

    The bounds of the ranges are constants of the maintainer's machine, not read from the machine that runs the search,
    so that the iterations of a search, and with them its suite, do not depend on the machine.

    The search of a smaller suite selects among the members of the next larger suite, so its pool has a fixed size, and
    1 value measured at that size is enough.

    Attributes:
        setup_sec: The part of the search's time that does not grow with its iterations, in seconds: mostly max-div
            starting its worker processes and building the distances of the search's pool. For the search of the
            largest suite, it also grows with the number of candidates; the constant ignores that, because the setup
            is a small part of that search's time.
        iteration_times: The time per iteration in each range of pool sizes, 1 `IterationTime` per range, by ascending
            `max_n_candidates`; the last one holds for every larger pool.
    """

    setup_sec: float
    iteration_times: tuple["IterationTime", ...]

    def __post_init__(self) -> None:
        """Check that the ranges of `iteration_times` ascend and cover every pool size.

        Raises:
            ValueError: If the values of `max_n_candidates` do not ascend to infinity.
        """
        bounds = [iteration_time.max_n_candidates for iteration_time in self.iteration_times]
        if bounds != sorted(bounds) or not bounds or bounds[-1] != math.inf:
            raise ValueError(f"The values of `max_n_candidates` must ascend to infinity, got {bounds}.")

    def compute_sec_per_worker_iteration(self, n_candidates: int) -> float:
        """Return the seconds of 1 iteration of each worker in a search among `n_candidates` candidates."""
        iteration_time = next(
            iteration_time for iteration_time in self.iteration_times if n_candidates <= iteration_time.max_n_candidates
        )
        return n_candidates * iteration_time.sec_per_candidate


# ==================================================================================================
#  IterationTime
# ==================================================================================================
@dataclass(frozen=True, kw_only=True)
class IterationTime:
    """An `IterationTime` is the time of 1 iteration of each worker, for the pools of a range of sizes.

    Attributes:
        sec_per_candidate: The wall-clock seconds of 1 iteration of each worker, divided by the number of candidates.
            The workers run in parallel, so a search's time grows with the iterations per worker, not with their total
            over all workers.
        max_n_candidates: The largest pool that `sec_per_candidate` holds for; by default, there is no largest pool.
    """

    sec_per_candidate: float
    max_n_candidates: float = math.inf
