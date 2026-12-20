"""This module defines the state accessors, 1 class per stage of the benchmark suite pipeline.

A stage sees the state only through its accessor. `PipelineStateAccessor` is the base class of every accessor. An
accessor reads and writes the `PipelineStateStorage` of the run, and is the contract that its stage adheres to:

- it gives the ids of the candidates that no stage has dropped, and the information of earlier stages on those
  candidates only;
- it writes its stage's information once, and raises `ValueError` when that information covers other candidates than
  the ones that the writing method's docstring names;
- it takes its stage's drops, through `PipelineStateAccessor.reject` for an invalid candidate and
  `PipelineStateAccessor.drop` for a valid one that the stage does not keep.
"""

from collections.abc import Collection, Mapping, Sequence
from typing import ClassVar

from sunnbear._core.benchmark.protocol import DEFAULT_N_BISECTION_FEVALS
from sunnbear._core.benchmark.suites.benchmark_suite import BenchmarkSuite, BenchmarkSuiteDetailedResults
from sunnbear._core.benchmark.suites.pipeline.core import PipelineStageId
from sunnbear._core.benchmark.suites.pipeline.selection import (
    CandidatePool,
    DifficultyTier,
    EdiBinMapping,
    SuiteSelectionDetails,
)
from sunnbear._core.problems.core import CRange, ProblemId

from .candidate_registry import CandidateDrop
from .stage_information import CharacterizationResults, IntervalBounds
from .storage import PipelineStateStorage


# ==================================================================================================
#  PipelineStateAccessor
# ==================================================================================================
class PipelineStateAccessor:
    """A `PipelineStateAccessor` gives 1 stage the candidates that no stage has dropped, and takes the stage's drops.

    Class attributes:
        stage_id: The `PipelineStageId` of the accessor's stage.
    """

    stage_id: ClassVar[PipelineStageId]

    def __init__(self, storage: PipelineStateStorage) -> None:
        """Create the accessor of the run whose information `storage` holds."""
        self._storage = storage

    @property
    def remaining_problem_ids(self) -> tuple[ProblemId, ...]:
        """Return the ids of the candidates that no stage has dropped, in the order of candidate generation."""
        return self._storage.candidate_registry.remaining_problem_ids

    def reject(self, problem_id: ProblemId, reason: str) -> None:
        """Drop the candidate `problem_id` as invalid, for `reason`.

        Raises:
            ValueError: If `problem_id` is not a candidate of the run, or a stage has dropped it already.
        """
        self._storage.candidate_registry.record_drop(
            problem_id, CandidateDrop(stage_id=self.stage_id, reason=reason, is_rejection=True)
        )

    def drop(self, problem_id: ProblemId, reason: str) -> None:
        """Drop the valid candidate `problem_id`, which the stage does not keep, for `reason`.

        Raises:
            ValueError: If `problem_id` is not a candidate of the run, or a stage has dropped it already.
        """
        self._storage.candidate_registry.record_drop(
            problem_id, CandidateDrop(stage_id=self.stage_id, reason=reason, is_rejection=False)
        )

    # --------------------------------------------------------------------------
    #  Helpers
    # --------------------------------------------------------------------------
    def _check_not_written(self, *, is_written: bool) -> None:
        """Check that a piece of the stage's information is not written yet.

        Raises:
            ValueError: If `is_written` is true.
        """
        if is_written:
            raise ValueError(f"{type(self).__name__} writes each piece of its stage's information once.")

    def _check_covers(self, problem_ids: Collection[ProblemId], expected_problem_ids: Collection[ProblemId]) -> None:
        """Check that the information to be written covers the candidates `expected_problem_ids`, no more and no fewer.

        Raises:
            ValueError: If `problem_ids` differs from `expected_problem_ids`.
        """
        n_unexpected = len(set(problem_ids) - set(expected_problem_ids))
        n_missing = len(set(expected_problem_ids) - set(problem_ids))
        if n_unexpected or n_missing:
            raise ValueError(
                f"{type(self).__name__} takes information on {len(expected_problem_ids)} candidates: {n_unexpected} "
                f"other candidates given, {n_missing} missing."
            )

    def _restrict_to_remaining[V](self, information: Mapping[ProblemId, V]) -> dict[ProblemId, V]:
        """Return the entries of `information` for the candidates that no stage has dropped, in the registry's order."""
        return {problem_id: information[problem_id] for problem_id in self.remaining_problem_ids}


# ==================================================================================================
#  CandidateGenerationStateAccessor
# ==================================================================================================
class CandidateGenerationStateAccessor(PipelineStateAccessor):
    """`CandidateGenerationStateAccessor` registers the run's candidates."""

    stage_id = PipelineStageId.CANDIDATE_GENERATION

    def add_candidates(self, interval_bounds: Mapping[ProblemId, IntervalBounds]) -> None:
        """Register the candidates of `interval_bounds`, in its order, with their interval bounds.

        Raises:
            ValueError: If the candidates were added before.
        """
        self._check_not_written(is_written=self._storage.interval_bounds is not None)
        self._storage.candidate_registry.add(list(interval_bounds))
        self._storage.interval_bounds = dict(interval_bounds)


# ==================================================================================================
#  CandidateValidationStateAccessor
# ==================================================================================================
class CandidateValidationStateAccessor(PipelineStateAccessor):
    """`CandidateValidationStateAccessor` gives the candidates' interval bounds, and takes the valid ones' c-ranges."""

    stage_id = PipelineStageId.CANDIDATE_VALIDATION

    def interval_bounds(self) -> dict[ProblemId, IntervalBounds]:
        """Return the interval bounds of each candidate that no stage has dropped."""
        return self._restrict_to_remaining(self._storage.interval_bounds or {})

    def set_c_ranges(self, c_ranges: Mapping[ProblemId, CRange]) -> None:
        """Store the c-range of each candidate that no stage has dropped.

        The stage calls this after it has recorded its rejections.

        Raises:
            ValueError: If the c-ranges were stored before, or do not cover exactly those candidates.
        """
        self._check_not_written(is_written=self._storage.c_ranges is not None)
        self._check_covers(c_ranges.keys(), self.remaining_problem_ids)
        self._storage.c_ranges = self._restrict_to_remaining(c_ranges)


# ==================================================================================================
#  CharacterizationStateAccessor
# ==================================================================================================
class CharacterizationStateAccessor(PipelineStateAccessor):
    """`CharacterizationStateAccessor` gives the candidates' c-ranges, and takes the stage's results."""

    stage_id = PipelineStageId.CHARACTERIZATION

    def c_ranges(self) -> dict[ProblemId, CRange]:
        """Return the c-range of each candidate that no stage has dropped."""
        return self._restrict_to_remaining(self._storage.c_ranges or {})

    def set_characterization_results(self, results: CharacterizationResults) -> None:
        """Store the stage's results on each candidate that no stage has dropped.

        The stage calls this after it has recorded its rejections.

        Raises:
            ValueError: If the results were stored before, or their raw features, empirical difficulty indices (EDIs),
                incorrect solves or largest ``n_fevals_eff`` values do not cover exactly those candidates.
        """
        self._check_not_written(is_written=self._storage.characterization_results is not None)
        self._check_covers(results.raw_feature_matrix.problem_ids, self.remaining_problem_ids)
        self._check_covers(results.edis.keys(), self.remaining_problem_ids)
        self._check_covers(results.n_incorrect_solves_per_config.keys(), self.remaining_problem_ids)
        self._check_covers(results.max_resulting_n_fevals_eff_per_config.keys(), self.remaining_problem_ids)
        self._storage.characterization_results = results


# ==================================================================================================
#  SuiteSelectionStateAccessor
# ==================================================================================================
class SuiteSelectionStateAccessor(PipelineStateAccessor):
    """`SuiteSelectionStateAccessor` gives the candidate pool, and takes suite selection's information.

    That information is the difficulty tiers, the EDI bin mapping and the suites' selection details.
    """

    stage_id = PipelineStageId.SUITE_SELECTION

    def candidate_pool(self) -> CandidatePool:
        """Return the pool of the candidates that no stage has dropped.

        The pool holds their scaled features and their EDIs from characterization; every solve of characterization uses
        `DEFAULT_N_BISECTION_FEVALS`.

        Raises:
            ValueError: If characterization stored no results, or stored no scales because it kept fewer than 2
                candidates.
        """
        results = self._storage.characterization_results
        if results is None:
            raise ValueError("The candidate pool needs the results of characterization, which stored none.")
        scaled_feature_matrix = results.build_scaled_feature_matrix(self.remaining_problem_ids)
        if scaled_feature_matrix is None:
            raise ValueError(
                "The candidate pool needs the scales of characterization, which stored none because it kept fewer than "
                "2 candidates."
            )
        else:
            return CandidatePool.from_feature_matrix(
                scaled_feature_matrix, edis=results.edis, n_bisection_fevals=DEFAULT_N_BISECTION_FEVALS
            )

    def set_difficulty_tiers(self, difficulty_tiers: Mapping[ProblemId, DifficultyTier]) -> None:
        """Store the tier of each candidate that no stage has dropped.

        The stage calls this before it records its drops.

        Raises:
            ValueError: If the tiers were stored before, or do not cover exactly those candidates.
        """
        self._check_not_written(is_written=self._storage.difficulty_tiers is not None)
        self._check_covers(difficulty_tiers.keys(), self.remaining_problem_ids)
        self._storage.difficulty_tiers = self._restrict_to_remaining(difficulty_tiers)

    def set_edi_bin_mapping(self, edi_bin_mapping: EdiBinMapping) -> None:
        """Store the mapping that gives the EDI bins of the run's suites.

        Raises:
            ValueError: If the mapping was stored before.
        """
        self._check_not_written(is_written=self._storage.edi_bin_mapping is not None)
        self._storage.edi_bin_mapping = edi_bin_mapping

    def set_suite_selection_details(self, suite_selection_details: Sequence[SuiteSelectionDetails]) -> None:
        """Store the selection details of each suite, keyed by the suite's name.

        The sequence lists the suites of each series in the order of `BUILT_IN_SERIES`, and within each series from the
        largest suite to the smallest. The stage calls this after it records its drops, so that the suites together
        hold the candidates that no stage has dropped.

        Raises:
            ValueError: If the details were stored before, or the suites together do not hold exactly those candidates.
        """
        self._check_not_written(is_written=self._storage.suite_selection_details is not None)
        self._check_covers(
            {problem_id for details in suite_selection_details for problem_id in details.benchmark_suite.problem_ids},
            self.remaining_problem_ids,
        )
        self._storage.suite_selection_details = {
            details.benchmark_suite.name: details for details in suite_selection_details
        }


# ==================================================================================================
#  SuiteDetailedResultsStateAccessor
# ==================================================================================================
class SuiteDetailedResultsStateAccessor(PipelineStateAccessor):
    """`SuiteDetailedResultsStateAccessor` gives each series' largest suite, and takes the solves on those suites.

    It also gives the c-range of each candidate that no stage has dropped.
    """

    stage_id = PipelineStageId.SUITE_DETAILED_RESULTS

    def c_ranges(self) -> dict[ProblemId, CRange]:
        """Return the c-range of each candidate that no stage has dropped."""
        return self._restrict_to_remaining(self._storage.c_ranges or {})

    def largest_suite_per_series(self) -> dict[str, BenchmarkSuite]:
        """Return the largest suite of each series with selected suites, keyed by the series' `series_id`."""
        largest_suite_per_series: dict[str, BenchmarkSuite] = {}
        for details in (self._storage.suite_selection_details or {}).values():
            suite = details.benchmark_suite
            largest_suite = largest_suite_per_series.get(suite.series_id)
            if largest_suite is None or len(suite.problem_ids) > len(largest_suite.problem_ids):
                largest_suite_per_series[suite.series_id] = suite
        return largest_suite_per_series

    def set_suite_detailed_results(
        self, suite_detailed_results_per_series: Mapping[str, BenchmarkSuiteDetailedResults]
    ) -> None:
        """Store the detailed results of the largest suite of each series, keyed by the series' `series_id`.

        Raises:
            ValueError: If the detailed results were stored before, are keyed by other series than those of
                `largest_suite_per_series`, or the results of a series do not cover exactly its largest suite.
        """
        self._check_not_written(is_written=self._storage.suite_detailed_results_per_series is not None)
        largest_suite_per_series = self.largest_suite_per_series()
        if set(suite_detailed_results_per_series) != set(largest_suite_per_series):
            raise ValueError(
                f"{type(self).__name__} takes detailed results of the series {sorted(largest_suite_per_series)}; got "
                f"those of {sorted(suite_detailed_results_per_series)}."
            )
        for series_id, detailed_results in suite_detailed_results_per_series.items():
            self._check_covers(detailed_results.problem_ids, largest_suite_per_series[series_id].problem_ids)
        self._storage.suite_detailed_results_per_series = dict(suite_detailed_results_per_series)
