"""`SuiteSelector` is the base class of the selectors, which each select the benchmark suites of 1 series by max-div.

A selector selects the largest suite of its series among the candidates that `build_series_candidate_pool` keeps for
the series, and each smaller suite among the members of the next larger one.
`SuiteSelector.select_diverse_problem_ids` runs each of these searches, and `SuiteSelector.compute_diversity_score`
scores a given set of candidates by the objective of the selector's series.

A search runs the selector's `n_search_workers` max-div workers in max-div's dynamic groups: the workers of a group
share their best selection at fixed iteration counts, and the groups merge as the search goes on, until 1 group holds
every worker.

A search is reproducible, because:

- it runs the selector's `n_search_workers` workers, whatever the machine;
- each worker has a budget of iterations, not of time, so the workers share their best selections at the same
  iteration counts in every run;
- the workers' seeds derive from the selector's seed.

A series' budget is a number of hours. `SuiteSelector.compute_iterations_per_worker_by_suite_size` turns it into the
iterations per worker of each search, with the selector class's `SearchTimeEstimator`.

The estimator's constants are fixed in the code, so the iterations per worker depend only on the hours, and on each
search's suite size and number of candidates, never on the machine.

Each search logs max-div's tabular progress rows to stdout. max-div prints a row at growing intervals of time, so the
number of rows grows only with the logarithm of the search's duration.
"""

import time
import warnings
from abc import ABC, abstractmethod
from collections.abc import Callable, Mapping, Sequence
from typing import ClassVar

import numpy as np
from max_div import (
    Constraint,
    MaxDivProblem,
    MaxDivSolverBuilder,
    ParallelMaxDivSolverBuilder,
    Verbosity,
    iterations,
)
from max_div.solver import ParallelSolvingWarning

from sunnbear._core.benchmark.suites.benchmark_suite import BenchmarkSuiteSeries
from sunnbear._core.benchmark.suites.pipeline.core import PipelineStopError
from sunnbear._core.problems.core import ProblemId

from .candidate_pool import CandidatePool
from .search_time_estimator import SearchTimeEstimator
from .search_timing import SearchTiming
from .suite_edi_bin_info import SuiteEdiBinInfo
from .suite_selection_details import SuiteSelectionDetails
from .suite_separation_info import SuiteSeparationInfo


# ==================================================================================================
#  SuiteSelector
# ==================================================================================================
class SuiteSelector(ABC):
    """A `SuiteSelector` selects the benchmark suites of 1 series, each smaller suite inside the next larger one.

    A subclass sets `series`, `n_search_workers` and `search_time_estimator`, and implements:

    - `_build_max_div_problem`, which holds the objective of the series' searches;
    - `_select_suite_details`, which selects 1 suite under the constraints of the series.

    A subclass may also override:

    - `build_series_candidate_pool`, to narrow the series' candidates;
    - `compute_diversity_score` and `_build_suite_selection_details`, when its max-div problem holds items beyond the
      candidates, or its suites record more than the base details;
    - `_set_distance_storage`, to set how max-div stores the distances of the series' searches;
    - `_select_largest_suite_details`, to change how its largest suite is selected; a search among other candidates
      than those that `build_series_candidate_pool` keeps also needs an override of
      `count_search_candidates_by_suite_size`.

    A selector only selects: its `BenchmarkSuiteSeries` creates each suite from the selected candidates.

    Attributes:
        series: The series whose suites the selector selects.
        n_search_workers: The number of max-div workers of each search, whatever the machine, so that the selection
            does not depend on the number of CPUs. More workers than cores run more iterations per second in total on
            the a-series' largest searches, although each worker runs slower.
        search_time_estimator: The estimator of the time of the series' searches, with constants measured for each
            suite size of the series; the constants hold only under the conditions that `SearchTimeEstimator` lists,
            among them this class's `n_search_workers`.
        min_search_share_of_series_hours: Each search's minimum share of the series' hours, so that the searches of
            the smaller suites do not get only a few seconds.
    """

    series: ClassVar[BenchmarkSuiteSeries]
    n_search_workers: ClassVar[int]
    search_time_estimator: ClassVar[SearchTimeEstimator]
    min_search_share_of_series_hours: ClassVar[float] = 0.01

    def __init__(
        self,
        *,
        seed: int,
        iterations_per_worker_by_suite_size: Mapping[int, int],
        on_search_start: Callable[[str, float], None] | None = None,
        on_search_finish: Callable[[SearchTiming], None] | None = None,
    ) -> None:
        """Create the selector, whose max-div searches all use `seed`.

        Args:
            seed: The seed of each max-div search; 2 selectors with the same arguments select the same suites.
            iterations_per_worker_by_suite_size: The iterations of each max-div worker in the search of each suite
                size; `compute_iterations_per_worker_by_suite_size` gives the counts that make the searches take a
                budget in hours. Each search starts `n_search_workers` worker processes, whatever the machine. The
                mapping holds a count for every suite size that `select_suite_details` searches; the search of a
                missing size raises `KeyError`.
            on_search_start: Called before each search with its suite's name and its modeled seconds, which the class's
                `SearchTimeEstimator` gives; ``None`` for no call.
            on_search_finish: Called after each search with its `SearchTiming`; ``None`` for no call.
        """
        self.seed = seed
        self.iterations_per_worker_by_suite_size = iterations_per_worker_by_suite_size
        self.on_search_start = on_search_start
        self.on_search_finish = on_search_finish

    # --------------------------------------------------------------------------
    #  Main API
    # --------------------------------------------------------------------------
    def select_suite_details(
        self, candidate_pool: CandidatePool, *, largest_suite_size: int
    ) -> list[SuiteSelectionDetails]:
        """Return the selection details of the series' suites up to `largest_suite_size`, from the largest down.

        The largest suite is selected among the candidates of `candidate_pool` that `build_series_candidate_pool`
        keeps. The suite of each smaller size that the series declares is selected among the members of the next larger
        suite.

        Raises:
            ValueError: If `build_series_candidate_pool` keeps fewer candidates than the largest suite needs.
            PipelineStopError: If a selection does not hold as many candidates as its suite needs, as
                `select_diverse_problem_ids` describes.
        """
        series_candidate_pool = self.build_series_candidate_pool(candidate_pool)
        selection_details = self._select_largest_suite_details(series_candidate_pool, size=largest_suite_size)
        all_selection_details = [selection_details]
        for size in self._list_smaller_suite_sizes(largest_suite_size=largest_suite_size):
            selection_details = self._select_suite_details(
                series_candidate_pool.subset(selection_details.benchmark_suite.problem_ids), size=size
            )
            all_selection_details.append(selection_details)
        return all_selection_details

    def select_diverse_problem_ids(
        self, candidate_pool: CandidatePool, *, selection_size: int, constraints: Sequence[Constraint] = ()
    ) -> tuple[ProblemId, ...]:
        """Return the most diverse selection of `selection_size` candidates of `candidate_pool`.

        max-div searches by the objective of `_build_max_div_problem`, under `constraints`. max-div meets every
        constraint that can be met; when the constraints cannot all be met, it returns the selection that comes closest
        to them.

        The problem of `_build_max_div_problem` may hold items beyond the candidates, in rows after theirs; the
        returned selection leaves those items out.

        The search is reported in this order:

        - `on_search_start` is called before the search, with its suite's name and its modeled seconds;
        - the search prints max-div's tabular progress rows to stdout;
        - `on_search_finish` is called once the search ends, with the search's `SearchTiming`.

        Args:
            candidate_pool: The candidates to select from.
            selection_size: The number of candidates to select.
            constraints: max-div constraints on the rows of `candidate_pool`'s feature matrix.

        Returns:
            The ids of the selected candidates, in the order of `candidate_pool`.

        Raises:
            ValueError: If `candidate_pool` holds fewer than `selection_size` candidates, or if the distances that
                max-div stores do not fit in the machine's memory.
            KeyError: If `iterations_per_worker_by_suite_size` holds no count for `selection_size`.
            PipelineStopError: If the selection does not hold `selection_size` candidates, as when a search
                with items beyond the candidates leaves 1 of those items out and selects a candidate in its place.
        """
        problem_ids = candidate_pool.feature_matrix.problem_ids
        if len(problem_ids) < selection_size:
            raise ValueError(f"A pool of {len(problem_ids)} candidates cannot fill a selection of {selection_size}.")
        else:
            # --- search -------------------------
            iterations_per_worker = self.iterations_per_worker_by_suite_size[selection_size]
            suite_name = self.series.name_format.format(size=selection_size)
            modeled_sec = self.search_time_estimator.estimate_search_sec(
                selection_size, n_candidates=len(problem_ids), iterations_per_worker=iterations_per_worker
            )
            if self.on_search_start is not None:
                self.on_search_start(suite_name, modeled_sec)
            t_start = time.perf_counter()
            max_div_problem = self._build_max_div_problem(candidate_pool, k=selection_size, constraints=constraints)
            with warnings.catch_warnings():
                # max-div warns when the workers outnumber the cores, and `n_search_workers` may set more workers than
                # most machines have cores, on purpose.
                warnings.simplefilter("ignore", ParallelSolvingWarning)
                solver = (
                    self._set_distance_storage(
                        ParallelMaxDivSolverBuilder(max_div_problem), max_div_problem, suite_size=selection_size
                    )
                    .with_seed(self.seed)
                    .with_workers(iterations(iterations_per_worker), n_workers=self.n_search_workers)
                    .build()
                )
                i_selected = solver.solve(verbosity=Verbosity.TABULAR).i_selected
            if self.on_search_finish is not None:
                self.on_search_finish(
                    SearchTiming(
                        suite_name=suite_name,
                        n_candidates=len(problem_ids),
                        n_workers=self.n_search_workers,
                        iterations_per_worker=iterations_per_worker,
                        measured_sec=time.perf_counter() - t_start,
                        modeled_sec=modeled_sec,
                    )
                )

            # --- check --------------------------
            selected_problem_ids = tuple(problem_ids[idx] for idx in sorted(i_selected) if idx < len(problem_ids))
            if len(selected_problem_ids) != selection_size:
                raise PipelineStopError(
                    f"The selection holds {len(selected_problem_ids)} candidates, where the search asked for "
                    f"{selection_size}."
                )
            else:
                return selected_problem_ids

    def compute_diversity_score(self, candidate_pool: CandidatePool) -> float:
        """Return the diversity score of all candidates of `candidate_pool`, by the objective of the series.

        max-div scores the selection that holds all candidates without searching, so the score equals the score that
        the search of `select_diverse_problem_ids` assigns to a selection of exactly these candidates.

        A selector whose max-div problem holds items beyond the candidates must override this method, because the
        selection of all candidates leaves those items out.
        """
        n_candidates = len(candidate_pool.feature_matrix.problem_ids)
        max_div_problem = self._build_max_div_problem(candidate_pool, k=n_candidates, constraints=())
        solution = (
            MaxDivSolverBuilder(max_div_problem)
            .with_initial_selection(np.arange(n_candidates))
            .build()
            .solve(verbosity=Verbosity.SILENT)
        )
        return float(solution.score.diversity)

    @classmethod
    def build_series_candidate_pool(cls, candidate_pool: CandidatePool) -> CandidatePool:
        """Return the pool of the candidates of `candidate_pool` that a suite of the series may hold: all of them."""
        return candidate_pool

    @classmethod
    def count_series_candidates(cls, candidate_pool: CandidatePool) -> int:
        """Return the number of candidates of `candidate_pool` that `build_series_candidate_pool` keeps."""
        return len(cls.build_series_candidate_pool(candidate_pool).feature_matrix.problem_ids)

    @classmethod
    def count_search_candidates_by_suite_size(
        cls, candidate_pool: CandidatePool, *, largest_suite_size: int
    ) -> dict[int, int]:
        """Return the number of candidates of each search of `select_suite_details`, by suite size.

        The largest suite, of `largest_suite_size`, is searched among the candidates of `candidate_pool` that
        `build_series_candidate_pool` keeps, and each smaller suite among the members of the next larger suite. The
        sizes come in the order of the searches, from the largest down.

        A subclass that overrides `_select_largest_suite_details` with a search among other candidates overrides this
        method too, so that the counts still match the searches of `select_suite_details`.
        """
        suite_sizes = [largest_suite_size, *cls._list_smaller_suite_sizes(largest_suite_size=largest_suite_size)]
        n_series_candidates = cls.count_series_candidates(candidate_pool)
        return dict(zip(suite_sizes, [n_series_candidates, *suite_sizes[:-1]], strict=True))

    @classmethod
    def compute_iterations_per_worker_by_suite_size(
        cls, candidate_pool: CandidatePool, *, largest_suite_size: int, selection_hours: float
    ) -> dict[int, int]:
        """Return the iterations per worker of the search of each suite size, for `selection_hours` in all.

        The searches are those of `count_search_candidates_by_suite_size`. Each search gets a target time, which the
        class's `search_time_estimator` turns into iterations per worker with its `compute_iterations_per_worker`:

        - the searches share the hours that remain after their setup times, so that each search's iterations per
          worker are proportional to its number of candidates;
        - a search whose share would fall below its minimum search time, `min_search_share_of_series_hours` times the
          hours, gets that minimum instead, and the other searches share the rest of the hours, so the searches still
          take `selection_hours` in all;
        - `compute_iterations_per_worker` rounds each search's iterations up to `ITERATIONS_SIGNIFICANT_DIGITS`
          significant digits, so the searches can take slightly more than `selection_hours`.

        Only the hours, the suite sizes, the candidate counts and the class's constants decide the iterations per
        worker, so a rerun selects the same suites.
        """
        # --- searches ---------------------------
        search_time_estimator = cls.search_time_estimator
        n_candidates_by_suite_size = cls.count_search_candidates_by_suite_size(
            candidate_pool, largest_suite_size=largest_suite_size
        )

        # --- target times -----------------------
        series_sec = 3600 * selection_hours
        min_search_sec = cls.min_search_share_of_series_hours * series_sec
        target_sec_by_suite_size: dict[int, float] = {}
        # A search whose share falls below the minimum search time gets that minimum, and the other searches share what
        # remains. This repeats until no remaining search falls below the minimum search time.
        while len(target_sec_by_suite_size) < len(n_candidates_by_suite_size):
            sharing_n_candidates_by_suite_size = {
                size: n_candidates
                for size, n_candidates in n_candidates_by_suite_size.items()
                if size not in target_sec_by_suite_size
            }
            iterations_per_worker_per_candidate = search_time_estimator.compute_iterations_per_worker_per_candidate(
                sharing_n_candidates_by_suite_size,
                target_sec=series_sec - min_search_sec * len(target_sec_by_suite_size),
            )
            sharing_target_sec_by_suite_size = {
                size: search_time_estimator.estimate_search_sec(
                    size,
                    n_candidates=n_candidates,
                    iterations_per_worker=iterations_per_worker_per_candidate * n_candidates,
                )
                for size, n_candidates in sharing_n_candidates_by_suite_size.items()
            }
            suite_sizes_below_min = [
                size for size, target_sec in sharing_target_sec_by_suite_size.items() if target_sec < min_search_sec
            ]
            if suite_sizes_below_min:
                target_sec_by_suite_size.update(dict.fromkeys(suite_sizes_below_min, min_search_sec))
            else:
                target_sec_by_suite_size.update(sharing_target_sec_by_suite_size)

        # --- iterations per worker --------------
        return {
            size: search_time_estimator.compute_iterations_per_worker(
                size, n_candidates=n_candidates, target_sec=target_sec_by_suite_size[size]
            )
            for size, n_candidates in n_candidates_by_suite_size.items()
        }

    @classmethod
    def estimate_total_search_sec(
        cls, candidate_pool: CandidatePool, *, iterations_per_worker_by_suite_size: Mapping[int, int]
    ) -> float:
        """Return the estimated total seconds of the series' searches for `candidate_pool`.

        `iterations_per_worker_by_suite_size` holds the iterations per worker of every search of
        `select_suite_details`, so its largest key is the size of the series' largest suite.
        """
        n_candidates_by_suite_size = cls.count_search_candidates_by_suite_size(
            candidate_pool, largest_suite_size=max(iterations_per_worker_by_suite_size)
        )
        return sum(
            cls.search_time_estimator.estimate_search_sec(
                size,
                n_candidates=n_candidates_by_suite_size[size],
                iterations_per_worker=iterations_per_worker,
            )
            for size, iterations_per_worker in iterations_per_worker_by_suite_size.items()
        )

    # --------------------------------------------------------------------------
    #  Helpers
    # --------------------------------------------------------------------------
    def _select_largest_suite_details(
        self, series_candidate_pool: CandidatePool, *, size: int
    ) -> SuiteSelectionDetails:
        """Return the selection details of the series' largest suite, of `size`, from `series_candidate_pool`."""
        return self._select_suite_details(series_candidate_pool, size=size)

    @abstractmethod
    def _select_suite_details(self, candidate_pool: CandidatePool, *, size: int) -> SuiteSelectionDetails:
        """Return the selection details of the series' suite of `size`, selected from `candidate_pool`.

        The suite's diversity score is the score of its own test problems.
        """

    def _build_suite_selection_details(
        self, suite_test_problems: CandidatePool, *, edi_bin_info: SuiteEdiBinInfo | None = None
    ) -> SuiteSelectionDetails:
        """Return the selection details of the suite that holds the candidates of `suite_test_problems`.

        The suite's diversity score and separations are computed from its own test problems.
        """
        return SuiteSelectionDetails(
            benchmark_suite=self.series.create_suite(suite_test_problems.feature_matrix.problem_ids),
            diversity=self.compute_diversity_score(suite_test_problems),
            edi_bin_info=edi_bin_info,
            separation_info=SuiteSeparationInfo.from_candidate_pool(suite_test_problems),
        )

    @classmethod
    def _list_smaller_suite_sizes(cls, *, largest_suite_size: int) -> list[int]:
        """Return the sizes of the series below `largest_suite_size`, from the largest down."""
        return sorted((size for size in cls.series.sizes if size < largest_suite_size), reverse=True)

    @abstractmethod
    def _build_max_div_problem(
        self, candidate_pool: CandidatePool, *, k: int, constraints: Sequence[Constraint]
    ) -> MaxDivProblem:
        """Return the max-div problem of selecting `k` candidates of `candidate_pool` under `constraints`.

        The problem holds the objective of the series' searches, and the vector that max-div receives for each
        candidate. It may hold items beyond the candidates, in rows after theirs; a constraint must then make every
        selection hold all of them, because `select_diverse_problem_ids` stops the pipeline when a selection does not
        hold exactly `k` candidates.
        """

    def _set_distance_storage(
        self, solver_builder: ParallelMaxDivSolverBuilder, max_div_problem: MaxDivProblem, *, suite_size: int
    ) -> ParallelMaxDivSolverBuilder:
        """Return `solver_builder` with the storage of the series' distances set; by default, max-div chooses it.

        Without a setting, max-div stores the distances of a metric in a matrix with 32 bits per distance, as long as
        all such matrices together take at most half of the machine's memory. It computes the distances of a
        metric on demand if the matrix of that metric would exceed this limit.

        A subclass overrides this method for each search whose 32-bit matrices may together take more than half of the
        machine's memory. The constants of `SearchTimeEstimator` hold for every pool size only if the pool size has no
        effect on whether max-div reads the distances from a matrix or computes them on demand.

        Args:
            solver_builder: The builder of the search's solver.
            max_div_problem: The search's problem, as `_build_max_div_problem` returns it; it holds the search's
                distance metrics.
            suite_size: The size of the suite that the search selects.
        """
        return solver_builder
