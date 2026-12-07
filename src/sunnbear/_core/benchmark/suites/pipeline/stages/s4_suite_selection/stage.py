"""`SuiteSelectionStage` selects the suites of every built-in series of benchmark suites."""

from collections.abc import Collection, Sequence
from fractions import Fraction

from sunnbear._core.benchmark.protocol import SeedPurpose, derive_seed
from sunnbear._core.benchmark.suites.benchmark_suite import PUB_SERIES, SB_A_SERIES, SB_B_SERIES, BenchmarkSuiteSeries
from sunnbear._core.benchmark.suites.pipeline.core import (
    PIPELINE_ROOT_SEED,
    PipelineProgressTracker,
    PipelineStage,
    PipelineStageId,
    PipelineStopError,
)
from sunnbear._core.benchmark.suites.pipeline.selection import (
    CandidatePool,
    DifficultyTier,
    DifficultyTierCandidateGroup,
    FormulaCategoryCandidateGroup,
    ShareQuota,
    compute_diversity_score,
    compute_search_iterations_per_worker,
    select_diverse_problem_ids,
)
from sunnbear._core.benchmark.suites.pipeline.state import SuiteSelectionDetails, SuiteSelectionStateAccessor
from sunnbear._core.problems.catalog.c01_published_test_problems import PublishedTestProblems
from sunnbear._core.problems.core import ProblemId
from sunnbear._core.utils.worker_pool import WorkerPool

from .series_selection_spec import SeriesSelectionSpec

# Each difficulty tier holds exactly a quarter of every suite of the a-series and the b-series, so that each suite
# spreads its test problems evenly over the range of difficulties; a candidate counts toward the quota of its own
# difficulty tier.
_DIFFICULTY_TIER_QUOTAS = tuple(
    ShareQuota.exactly(DifficultyTierCandidateGroup(tiers=(tier,)), Fraction(1, 4)) for tier in DifficultyTier
)
_SB_A_SERIES_SELECTION_SPEC = SeriesSelectionSpec(series=SB_A_SERIES, quotas=_DIFFICULTY_TIER_QUOTAS)
_SB_B_SERIES_SELECTION_SPEC = SeriesSelectionSpec(series=SB_B_SERIES, quotas=_DIFFICULTY_TIER_QUOTAS)
# The pub-series holds only the published test problems, which form category 1. It has no quotas, because category 1
# holds too few candidates of the harder difficulty tiers to spread the series' largest suite evenly over all tiers.
_PUB_CANDIDATE_GROUP = FormulaCategoryCandidateGroup(category=PublishedTestProblems)
_PUB_SERIES_SELECTION_SPEC = SeriesSelectionSpec(series=PUB_SERIES, candidate_group=_PUB_CANDIDATE_GROUP)
# The stage stores the suites of each series in the order of these specs, which is the order of `BUILT_IN_SERIES`.
_SERIES_SELECTION_SPECS = (_SB_A_SERIES_SELECTION_SPEC, _SB_B_SERIES_SELECTION_SPEC, _PUB_SERIES_SELECTION_SPEC)

# `CANDIDATE_ITERATIONS_UNIT` is the unit in which the stage reports its progress: a search's iterations per worker
# times its number of candidates.
#
# The time per iteration grows about linearly with the number of candidates, so a search's candidate iterations are
# about proportional to its duration. A search for a smaller suite runs among the members of the next larger suite, so
# it has fewer candidates and adds little to the stage's total.
CANDIDATE_ITERATIONS_UNIT = "candidate iterations"


# ==================================================================================================
#  SuiteSelectionStage
# ==================================================================================================
class SuiteSelectionStage(PipelineStage[SuiteSelectionStateAccessor]):
    """`SuiteSelectionStage` selects the suites of every built-in series from the candidates.

    The stage selects 1 suite per size that a series declares, up to the size of the series' largest suite, and
    creates each suite through its series. Each suite of a series holds every test problem of the series' smaller
    suites.

    The a-series and the b-series share no test problem, and the pub-series may share test problems with both.

    The stage stores each candidate's difficulty tier, which `CandidatePool.difficulty_tiers` derives from the EDI that
    characterization stored, then selects the suites in 3 steps:

    - **the largest suites:**

      - the largest suites of the a-series and the b-series have the largest size that both series declare and that is
        at most half the number of candidates;
      - the largest suite of the a-series is selected from all candidates;
      - the largest suite of the b-series comes from a selection, from the same candidates, of twice its size that
        must hold the largest suite of the a-series; the b-series' suite is the half of that selection outside the
        a-series' suite, so it lies far from the a-series' suite and is diverse in itself;
      - the largest suite of the pub-series is selected only from the candidates of category 1, the published test
        problems, independently of the a-series and the b-series;
      - the largest suite of the pub-series has the largest size that the pub-series declares and that is at most the
        number of candidates of category 1; with fewer such candidates than the pub-series' smallest size, the
        pub-series has no suite;

    - **the drops:** the stage drops each candidate that no largest suite holds; such a candidate is valid, but not
      kept;
    - **the smaller suites:** per series, the suite of each smaller size that the series declares, from the largest to
      the smallest, is selected from the series' next larger suite.

    Every suite is selected by `select_diverse_problem_ids` under the quotas of its series' `SeriesSelectionSpec`, and
    only from the members of that spec's candidate group, if it has one.

    The largest suite of the a-series is selected first, so where a tier has too few candidates for the largest suites
    of both the a-series and the b-series, the a-series' suite meets that tier's quota, and the b-series' suite misses
    it.

    max-div then fills the b-series' suite with candidates of other tiers, and the suite's selection details record
    that it misses the quota.

    Each suite's diversity score is the score of its own test problems, by `compute_diversity_score`.

    The suites of a run ship only when every series' largest suite has the largest size that its series declares, and
    every suite meets every quota; the suites of any other run are interim.
    """

    stage_id = PipelineStageId.SUITE_SELECTION

    def __init__(self, *, iterations_per_candidate: int) -> None:
        """Create the stage, whose max-div workers each run `iterations_per_candidate` iterations per candidate.

        The candidates of each max-div search are those of its `CandidatePool`.
        """
        self.iterations_per_candidate = iterations_per_candidate
        self.seed = derive_seed(root_seed=PIPELINE_ROOT_SEED, purpose=SeedPurpose.SUITE_SELECTION)

    @property
    def parameters(self) -> dict[str, float | int]:
        """Return the iterations per candidate and the seed of max-div's searches."""
        return {"iterations_per_candidate": self.iterations_per_candidate, "seed": self.seed}

    def run(
        self,
        state_accessor: SuiteSelectionStateAccessor,
        *,
        worker_pool: WorkerPool,
        progress_tracker: PipelineProgressTracker,
    ) -> None:
        """Store each candidate's tier, select the suites, drop the other candidates, and store each suite's details.

        max-div starts its own worker processes, whose number does not depend on `worker_pool`, so the pool's
        workers stay idle. The stage reports its progress to `progress_tracker` in candidate iterations, after each
        search.

        Raises:
            PipelineStopError: If there are fewer candidates than twice the smallest size that both the a-series and
                the b-series declare, or if a selection misses a required candidate, as `select_diverse_problem_ids`
                describes.
        """
        # --- sizes and tiers --------------------
        n_candidates = len(state_accessor.remaining_problem_ids)
        largest_sb_suite_size = self._choose_largest_suite_size(
            n_candidates, disjoint_series=(SB_A_SERIES, SB_B_SERIES)
        )
        if largest_sb_suite_size is None:
            smallest_sb_suite_size = min(set(SB_A_SERIES.sizes) & set(SB_B_SERIES.sizes))
            raise PipelineStopError(
                f"There are {n_candidates} candidates, fewer than the {2 * smallest_sb_suite_size} that 2 benchmark "
                f"suites of {smallest_sb_suite_size} test problems need."
            )
        candidate_pool = state_accessor.candidate_pool()
        state_accessor.set_difficulty_tiers(candidate_pool.difficulty_tiers)
        n_pub_candidates = len(_PUB_CANDIDATE_GROUP.member_ids(candidate_pool))
        largest_pub_suite_size = self._choose_largest_suite_size(n_pub_candidates, disjoint_series=(PUB_SERIES,))
        selection_progress_reporter = _SuiteSelectionProgressReporter(
            progress_tracker=progress_tracker,
            iterations_per_candidate=self.iterations_per_candidate,
            search_candidate_counts=self._list_search_candidate_counts(
                n_candidates=n_candidates,
                n_pub_candidates=n_pub_candidates,
                largest_sb_suite_size=largest_sb_suite_size,
                largest_pub_suite_size=largest_pub_suite_size,
            ),
        )

        # --- largest suites ---------------------
        largest_a_series_details = self._select_suite_details(
            candidate_pool,
            series_selection_spec=_SB_A_SERIES_SELECTION_SPEC,
            size=largest_sb_suite_size,
            selection_progress_reporter=selection_progress_reporter,
        )
        largest_details_by_series_id = {
            SB_A_SERIES.series_id: largest_a_series_details,
            SB_B_SERIES.series_id: self._select_suite_details(
                candidate_pool,
                series_selection_spec=_SB_B_SERIES_SELECTION_SPEC,
                size=largest_sb_suite_size,
                required_problem_ids=largest_a_series_details.benchmark_suite.problem_ids,
                selection_progress_reporter=selection_progress_reporter,
            ),
        }
        if largest_pub_suite_size is not None:
            largest_details_by_series_id[PUB_SERIES.series_id] = self._select_suite_details(
                candidate_pool,
                series_selection_spec=_PUB_SERIES_SELECTION_SPEC,
                size=largest_pub_suite_size,
                selection_progress_reporter=selection_progress_reporter,
            )

        # --- drops ------------------------------
        kept_problem_id_set = {
            problem_id
            for selection_details in largest_details_by_series_id.values()
            for problem_id in selection_details.benchmark_suite.problem_ids
        }
        for problem_id in state_accessor.remaining_problem_ids:
            if problem_id not in kept_problem_id_set:
                state_accessor.drop(problem_id, "not_in_any_suite")

        # --- smaller suites ---------------------
        all_selection_details: list[SuiteSelectionDetails] = []
        for series_selection_spec in _SERIES_SELECTION_SPECS:
            series = series_selection_spec.series
            if series.series_id in largest_details_by_series_id:
                selection_details = largest_details_by_series_id[series.series_id]
                largest_suite_size = len(selection_details.benchmark_suite.problem_ids)
                all_selection_details.append(selection_details)
                for size in self._list_smaller_suite_sizes(series, largest_suite_size=largest_suite_size):
                    selection_details = self._select_suite_details(
                        candidate_pool.subset(selection_details.benchmark_suite.problem_ids),
                        series_selection_spec=series_selection_spec,
                        size=size,
                        selection_progress_reporter=selection_progress_reporter,
                    )
                    all_selection_details.append(selection_details)
        state_accessor.set_suite_selection_details(all_selection_details)

    # --------------------------------------------------------------------------
    #  Helpers
    # --------------------------------------------------------------------------
    def _select_suite_details(
        self,
        candidate_pool: CandidatePool,
        *,
        series_selection_spec: SeriesSelectionSpec,
        size: int,
        required_problem_ids: Collection[ProblemId] = (),
        selection_progress_reporter: "_SuiteSelectionProgressReporter",
    ) -> SuiteSelectionDetails:
        """Return the details of the suite of `size` in the series of `series_selection_spec`, from `candidate_pool`.

        The suite is selected under the spec's quotas, only from the members of the spec's candidate group. The
        selection also holds every candidate of `required_problem_ids`, each of which must be a member of the spec's
        candidate group; the suite holds only the selected candidates that are not required.

        The search is reported to `selection_progress_reporter` once it ends.
        """
        required_problem_id_set = set(required_problem_ids)
        candidate_group = series_selection_spec.candidate_group
        if candidate_group is None:
            group_candidate_pool = candidate_pool
        else:
            group_candidate_pool = candidate_pool.subset(candidate_group.member_ids(candidate_pool))
        selected_problem_ids, quota_fulfillments = select_diverse_problem_ids(
            group_candidate_pool,
            selection_size=size,
            quotas=series_selection_spec.quotas,
            required_problem_ids=required_problem_id_set,
            seed=self.seed,
            iterations_per_candidate=self.iterations_per_candidate,
        )
        selection_progress_reporter.record_search_finish(
            n_candidates=len(group_candidate_pool.feature_matrix.problem_ids)
        )
        suite_problem_ids = [
            problem_id for problem_id in selected_problem_ids if problem_id not in required_problem_id_set
        ]
        return SuiteSelectionDetails(
            benchmark_suite=series_selection_spec.series.create_suite(suite_problem_ids),
            quota_fulfillments=quota_fulfillments,
            diversity=compute_diversity_score(candidate_pool.subset(suite_problem_ids)),
        )

    @classmethod
    def _list_search_candidate_counts(
        cls,
        *,
        n_candidates: int,
        n_pub_candidates: int,
        largest_sb_suite_size: int,
        largest_pub_suite_size: int | None,
    ) -> list[int]:
        """Return the number of candidates of each search that `run` makes, in the order of `run`'s searches.

        Each suite is searched among these candidates:

        - the largest suites of the a-series and the b-series, among all `n_candidates` candidates;
        - the largest suite of the pub-series, among the `n_pub_candidates` candidates of category 1;
        - each smaller suite of a series, among the members of the series' next larger suite.

        The list must match the searches of `run`: `_SuiteSelectionProgressReporter` takes the stage's total of
        candidate iterations from it.
        """
        candidate_counts = [n_candidates, n_candidates]
        largest_suite_sizes = {
            SB_A_SERIES.series_id: largest_sb_suite_size,
            SB_B_SERIES.series_id: largest_sb_suite_size,
        }
        if largest_pub_suite_size is not None:
            candidate_counts.append(n_pub_candidates)
            largest_suite_sizes[PUB_SERIES.series_id] = largest_pub_suite_size
        for series_selection_spec in _SERIES_SELECTION_SPECS:
            series = series_selection_spec.series
            if series.series_id in largest_suite_sizes:
                next_larger_suite_size = largest_suite_sizes[series.series_id]
                for size in cls._list_smaller_suite_sizes(series, largest_suite_size=next_larger_suite_size):
                    candidate_counts.append(next_larger_suite_size)
                    next_larger_suite_size = size
        return candidate_counts

    @staticmethod
    def _list_smaller_suite_sizes(series: BenchmarkSuiteSeries, *, largest_suite_size: int) -> list[int]:
        """Return the sizes of `series` below `largest_suite_size`, largest first, as `run` selects them."""
        return sorted((size for size in series.sizes if size < largest_suite_size), reverse=True)

    @staticmethod
    def _choose_largest_suite_size(n_candidates: int, *, disjoint_series: Sequence[BenchmarkSuiteSeries]) -> int | None:
        """Return the size of the largest suite of each series of `disjoint_series` for `n_candidates` candidates.

        The largest suites of `disjoint_series` share no candidate, so their size is the largest size that each of
        these series declares and that, multiplied by the number of series, is at most `n_candidates`: for 2 series, at
        most half of `n_candidates`. Return None when even the smallest size that each of these series declares is too
        large.
        """
        common_sizes = set.intersection(*(set(series.sizes) for series in disjoint_series))
        fitting_sizes = [size for size in common_sizes if len(disjoint_series) * size <= n_candidates]
        if fitting_sizes:
            return max(fitting_sizes)
        else:
            return None


# ==================================================================================================
#  _SuiteSelectionProgressReporter
# ==================================================================================================
class _SuiteSelectionProgressReporter:
    """`_SuiteSelectionProgressReporter` counts the candidate iterations of `SuiteSelectionStage`'s searches.

    The reporter reports the candidate iterations to the run's `PipelineProgressTracker`. The total is known before the
    first search, from the number of candidates of each search that the stage plans.
    """

    def __init__(
        self,
        *,
        progress_tracker: PipelineProgressTracker,
        iterations_per_candidate: int,
        search_candidate_counts: Sequence[int],
    ) -> None:
        """Start at 0 candidate iterations done, and report the total to `progress_tracker`.

        The total is the sum of the candidate iterations of the searches; `search_candidate_counts` holds each search's
        number of candidates.
        """
        self.progress_tracker = progress_tracker
        self.iterations_per_candidate = iterations_per_candidate
        self.n_done = 0
        self.n_total = sum(self._compute_candidate_iterations(n_candidates) for n_candidates in search_candidate_counts)
        self.progress_tracker.record_units_done(
            n_done=self.n_done, n_total=self.n_total, unit=CANDIDATE_ITERATIONS_UNIT
        )

    def record_search_finish(self, *, n_candidates: int) -> None:
        """Count a finished search among `n_candidates` candidates, and report the stage's progress."""
        self.n_done += self._compute_candidate_iterations(n_candidates)
        self.progress_tracker.record_units_done(
            n_done=self.n_done, n_total=self.n_total, unit=CANDIDATE_ITERATIONS_UNIT
        )

    # --------------------------------------------------------------------------
    #  Helpers
    # --------------------------------------------------------------------------
    def _compute_candidate_iterations(self, n_candidates: int) -> int:
        """Return the candidate iterations of a search among `n_candidates` candidates."""
        return (
            compute_search_iterations_per_worker(n_candidates, iterations_per_candidate=self.iterations_per_candidate)
            * n_candidates
        )
