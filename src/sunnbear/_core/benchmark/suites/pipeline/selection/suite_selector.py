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

A series' budget is a number of hours. `SuiteSelector.compute_iterations_per_candidate` turns it into iterations per
candidate with the class's `SearchTimeEstimator`, whose constants are fixed in the code, so the iteration counts depend
only on the hours and on the number of candidates of each search, never on the machine.

Each search logs max-div's tabular progress rows to stdout. max-div prints a row at growing intervals of time, so the
number of rows grows only with the logarithm of the search's duration.
"""

import time
import warnings
from abc import ABC, abstractmethod
from collections.abc import Callable, Sequence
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

    A subclass sets `series`, `n_search_workers` and `search_time_estimator`, whose constants hold only for that
    `n_search_workers`, and implements:

    - `_build_max_div_problem`, which holds the objective of the series' searches;
    - `_select_suite_details`, which selects 1 suite under the constraints of the series.

    A subclass may also override:

    - `build_series_candidate_pool`, to narrow the series' candidates;
    - `compute_diversity_score` and `_build_suite_selection_details`, when its max-div problem holds items beyond the
      candidates, or its suites record more than the base details;
    - `_select_largest_suite_details`, to change how its largest suite is selected; a search among other candidates
      than those that `build_series_candidate_pool` keeps also needs an override of `list_search_candidate_counts`.

    A selector only selects: its `BenchmarkSuiteSeries` creates each suite from the selected candidates.

    Attributes:
        series: The series whose suites the selector selects.
        n_search_workers: The number of max-div workers of each search, whatever the machine, so that the selection
            does not depend on the number of CPUs. More workers than cores run more iterations per second in total on
            the a-series' largest searches, although each worker runs slower.
        search_time_estimator: The estimator of the time of the series' searches, whose constants hold only for
            `n_search_workers`.
    """

    series: ClassVar[BenchmarkSuiteSeries]
    n_search_workers: ClassVar[int]
    search_time_estimator: ClassVar[SearchTimeEstimator]

    def __init__(
        self,
        *,
        seed: int,
        iterations_per_candidate: float,
        on_search_finish: Callable[[SearchTiming], None] | None = None,
    ) -> None:
        """Create the selector, whose max-div searches all use `seed`.

        Args:
            seed: The seed of each max-div search; 2 selectors with the same arguments select the same suites.
            iterations_per_candidate: The iterations of each max-div worker per candidate of a search;
                `compute_iterations_per_candidate` gives the value that makes the searches take a budget in hours.
                Each search starts `n_search_workers` worker processes, whatever the machine.
            on_search_finish: Called after each search with its `SearchTiming`; ``None`` for no call.
        """
        self.seed = seed
        self.iterations_per_candidate = iterations_per_candidate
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

        The search prints max-div's tabular progress rows to stdout, and `on_search_finish` is called once it ends, with
        the search's `SearchTiming`.

        Args:
            candidate_pool: The candidates to select from.
            selection_size: The number of candidates to select.
            constraints: max-div constraints on the rows of `candidate_pool`'s feature matrix.

        Returns:
            The ids of the selected candidates, in the order of `candidate_pool`.

        Raises:
            ValueError: If `candidate_pool` holds fewer than `selection_size` candidates.
            PipelineStopError: If the selection does not hold `selection_size` candidates, as when a search
                with items beyond the candidates leaves 1 of those items out and selects a candidate in its place.
        """
        problem_ids = candidate_pool.feature_matrix.problem_ids
        if len(problem_ids) < selection_size:
            raise ValueError(f"A pool of {len(problem_ids)} candidates cannot fill a selection of {selection_size}.")
        else:
            # --- search -------------------------
            t_start = time.perf_counter()
            iterations_per_worker = self.compute_search_iterations_per_worker(
                len(problem_ids), iterations_per_candidate=self.iterations_per_candidate
            )
            max_div_problem = self._build_max_div_problem(candidate_pool, k=selection_size, constraints=constraints)
            with warnings.catch_warnings():
                # max-div warns when the workers outnumber the cores, and `n_search_workers` may set more workers than
                # most machines have cores, on purpose.
                warnings.simplefilter("ignore", ParallelSolvingWarning)
                solver = (
                    ParallelMaxDivSolverBuilder(max_div_problem)
                    .with_seed(self.seed)
                    .with_workers(iterations(iterations_per_worker), n_workers=self.n_search_workers)
                    .build()
                )
                i_selected = solver.solve(verbosity=Verbosity.TABULAR).i_selected
            if self.on_search_finish is not None:
                self.on_search_finish(
                    SearchTiming(
                        suite_name=self.series.name_format.format(size=selection_size),
                        n_candidates=len(problem_ids),
                        n_workers=self.n_search_workers,
                        iterations_per_worker=iterations_per_worker,
                        measured_sec=time.perf_counter() - t_start,
                        modeled_sec=self.estimate_search_sec(
                            len(problem_ids), iterations_per_candidate=self.iterations_per_candidate
                        ),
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
    def list_search_candidate_counts(cls, candidate_pool: CandidatePool, *, largest_suite_size: int) -> list[int]:
        """Return the number of candidates of each search of `select_suite_details`, in the order of the searches.

        The largest suite, of `largest_suite_size`, is searched among the candidates of `candidate_pool` that
        `build_series_candidate_pool` keeps, and each smaller suite among the members of the next larger suite.

        A subclass that overrides `_select_largest_suite_details` with a search among other candidates overrides this
        method too, so that the list still matches the searches of `select_suite_details`.
        """
        n_series_candidates = cls.count_series_candidates(candidate_pool)
        suite_sizes = [largest_suite_size, *cls._list_smaller_suite_sizes(largest_suite_size=largest_suite_size)]
        return [n_series_candidates, *suite_sizes[:-1]]

    @classmethod
    def compute_iterations_per_candidate(
        cls, candidate_pool: CandidatePool, *, largest_suite_size: int, selection_hours: float
    ) -> float:
        """Return the iterations per candidate that make the series' searches take `selection_hours` in all.

        The searches are those of `list_search_candidate_counts`. With `r` the iterations per candidate, a search among
        `n` candidates runs `r*n` iterations per worker, and `search_time_estimator` gives `t(n)` seconds per iteration.

        The searches then take `r * sum(n * t(n))` seconds in all, and this method solves
        `3600*selection_hours = r * sum(n * t(n))` for `r`. The rounding of `compute_search_iterations_per_worker` makes
        the searches take slightly less.
        """
        series_sec_at_1_iteration_per_candidate = sum(
            n_candidates * cls.search_time_estimator.estimate_iteration_sec(n_candidates)
            for n_candidates in cls.list_search_candidate_counts(candidate_pool, largest_suite_size=largest_suite_size)
        )
        return 3600 * selection_hours / series_sec_at_1_iteration_per_candidate

    @classmethod
    def compute_search_iterations_per_worker(cls, n_candidates: int, *, iterations_per_candidate: float) -> int:
        """Return the number of iterations per max-div worker of a search among `n_candidates` candidates.

        The budget is `iterations_per_candidate` per candidate, rounded down, and at least 1 iteration.
        """
        return max(1, int(iterations_per_candidate * n_candidates))

    @classmethod
    def estimate_search_sec(cls, n_candidates: int, *, iterations_per_candidate: float) -> float:
        """Return the seconds of a search among `n_candidates` candidates, as estimated by `search_time_estimator`.

        The search runs the iterations per worker that `compute_search_iterations_per_worker` gives for
        `iterations_per_candidate`, each of the time that `search_time_estimator` gives for `n_candidates` candidates.
        """
        iterations_per_worker = cls.compute_search_iterations_per_worker(
            n_candidates, iterations_per_candidate=iterations_per_candidate
        )
        return iterations_per_worker * cls.search_time_estimator.estimate_iteration_sec(n_candidates)

    @classmethod
    def estimate_series_sec(
        cls, candidate_pool: CandidatePool, *, largest_suite_size: int, iterations_per_candidate: float
    ) -> float:
        """Return the seconds of all searches of `list_search_candidate_counts`, as `estimate_search_sec` gives them."""
        return sum(
            cls.estimate_search_sec(n_candidates, iterations_per_candidate=iterations_per_candidate)
            for n_candidates in cls.list_search_candidate_counts(candidate_pool, largest_suite_size=largest_suite_size)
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
