"""`SuiteSelectionStage` selects the suites of every built-in series of benchmark suites."""

from collections.abc import Sequence
from functools import partial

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
    EdiBinMapping,
    PublicationsSuiteSelector,
    SuiteSelector,
    SunnbearASuiteSelector,
    SunnbearBSuiteSelector,
)
from sunnbear._core.benchmark.suites.pipeline.state import SuiteSelectionStateAccessor
from sunnbear._core.utils.worker_pool import WorkerPool

# `CANDIDATE_ITERATIONS_UNIT` is the unit in which the stage reports its progress: a search's iterations per worker
# times its number of candidates.
#
# The time per iteration grows about linearly with the number of candidates, so a search's candidate iterations are
# about proportional to its duration. A search for a smaller suite runs among the members of the next larger suite, so
# it has fewer candidates and adds little to the stage's total. The unit does not weigh a series' cost per iteration, so
# a search of the b-series, whose iterations cost several times those of the a-series, takes longer than its candidate
# iterations say.
CANDIDATE_ITERATIONS_UNIT = "candidate iterations"


# ==================================================================================================
#  SuiteSelectionStage
# ==================================================================================================
class SuiteSelectionStage(PipelineStage[SuiteSelectionStateAccessor]):
    """`SuiteSelectionStage` selects the suites of every built-in series from the candidates.

    The stage runs the `SuiteSelector` of each series, which selects 1 suite per size that the series declares, up to
    the size of the series' largest suite. Each suite of a series holds every test problem of the series' smaller
    suites.

    The a-series and the b-series share no test problem, and the pub-series may share test problems with both.

    The stage stores each candidate's difficulty tier, which `CandidatePool.difficulty_tiers` derives from the EDI that
    characterization stored. It also stores the run's `EdiBinMapping`, which `EdiBinMapping.from_edis` builds from the
    EDIs of all candidates. It then runs in 3 steps:

    - **the sizes of the largest suites:**

      - the largest suites of the a-series and the b-series have the largest size that both series declare and that is
        at most half the number of candidates;
      - the largest suite of the pub-series has the largest size that the pub-series declares and that is at most the
        number of candidates that `PublicationsSuiteSelector.count_series_candidates` gives; with fewer such
        candidates than the pub-series' smallest size, the pub-series has no suite;

    - **the suites:** the suite selectors run in the order of `BUILT_IN_SERIES`; the suite selectors of the a-series
      and the b-series receive the run's `EdiBinMapping`, so that 2 suites of the same size have the same bins;
      the suite selector of the b-series also receives the test problems of each suite of the a-series;
    - **the drops:** the stage drops each candidate that no suite holds; such a candidate is valid, but not kept.

    The suites of a run ship only when every series' largest suite has the largest size that its series declares, and
    no suite leaves an EDI bin without a test problem; the suites of any other run are interim.

    A suite leaves an EDI bin without a test problem only when its pool holds no candidate there, so for a suite that
    is selected from all candidates, the number of such bins measures how far the catalog is from filling every bin of
    the suite.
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
        """Store the tiers and the EDI bin mapping, select the suites, drop the other candidates, and store the details.

        max-div starts its own worker processes, whose number does not depend on `worker_pool`, so the pool's
        workers stay idle. The stage reports its progress to `progress_tracker` in candidate iterations, after each
        search.

        Raises:
            PipelineStopError: If there are fewer candidates than twice the smallest size that both the a-series and
                the b-series declare, or if a selection does not hold as many candidates as its suite needs, as
                `SuiteSelector.select_diverse_problem_ids` describes.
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
        edi_bin_mapping = EdiBinMapping.from_edis(
            candidate_pool.edis, n_bisection_fevals=candidate_pool.n_bisection_fevals
        )
        state_accessor.set_edi_bin_mapping(edi_bin_mapping)
        n_pub_candidates = PublicationsSuiteSelector.count_series_candidates(candidate_pool)
        largest_pub_suite_size = self._choose_largest_suite_size(n_pub_candidates, disjoint_series=(PUB_SERIES,))
        largest_suite_size_per_selector_cls: dict[type[SuiteSelector], int] = {
            SunnbearASuiteSelector: largest_sb_suite_size,
            SunnbearBSuiteSelector: largest_sb_suite_size,
        }
        if largest_pub_suite_size is not None:
            largest_suite_size_per_selector_cls[PublicationsSuiteSelector] = largest_pub_suite_size
        selection_progress_reporter = _SuiteSelectionProgressReporter(
            progress_tracker=progress_tracker,
            iterations_per_candidate=self.iterations_per_candidate,
            searches=[
                (selector_cls, n_candidates)
                for selector_cls, largest_suite_size in largest_suite_size_per_selector_cls.items()
                for n_candidates in selector_cls.list_search_candidate_counts(
                    candidate_pool, largest_suite_size=largest_suite_size
                )
            ],
        )

        # --- suites -----------------------------
        seed, iterations_per_candidate = self.seed, self.iterations_per_candidate
        record_search_finish = selection_progress_reporter.record_search_finish
        a_series_selector = SunnbearASuiteSelector(
            edi_bin_mapping=edi_bin_mapping,
            seed=seed,
            iterations_per_candidate=iterations_per_candidate,
            on_search_finish=partial(record_search_finish, SunnbearASuiteSelector),
        )
        all_selection_details = a_series_selector.select_suite_details(
            candidate_pool, largest_suite_size=largest_sb_suite_size
        )
        b_series_selector = SunnbearBSuiteSelector(
            a_series_test_problems_per_suite=[
                candidate_pool.subset(details.benchmark_suite.problem_ids) for details in all_selection_details
            ],
            edi_bin_mapping=edi_bin_mapping,
            seed=seed,
            iterations_per_candidate=iterations_per_candidate,
            on_search_finish=partial(record_search_finish, SunnbearBSuiteSelector),
        )
        all_selection_details += b_series_selector.select_suite_details(
            candidate_pool, largest_suite_size=largest_sb_suite_size
        )
        if largest_pub_suite_size is not None:
            pub_series_selector = PublicationsSuiteSelector(
                seed=seed,
                iterations_per_candidate=iterations_per_candidate,
                on_search_finish=partial(record_search_finish, PublicationsSuiteSelector),
            )
            all_selection_details += pub_series_selector.select_suite_details(
                candidate_pool, largest_suite_size=largest_pub_suite_size
            )

        # --- drops ------------------------------
        kept_problem_id_set = {
            problem_id
            for selection_details in all_selection_details
            for problem_id in selection_details.benchmark_suite.problem_ids
        }
        for problem_id in state_accessor.remaining_problem_ids:
            if problem_id not in kept_problem_id_set:
                state_accessor.drop(problem_id, "not_in_any_suite")
        state_accessor.set_suite_selection_details(all_selection_details)

    # --------------------------------------------------------------------------
    #  Helpers
    # --------------------------------------------------------------------------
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
        searches: Sequence[tuple[type[SuiteSelector], int]],
    ) -> None:
        """Start at 0 candidate iterations done, and report the total to `progress_tracker`.

        The total is the sum of the candidate iterations of the searches; `searches` holds each search's selector class,
        which sets the search's budget, and its number of candidates.
        """
        self.progress_tracker = progress_tracker
        self.iterations_per_candidate = iterations_per_candidate
        self.n_done = 0
        self.n_total = sum(
            self._compute_candidate_iterations(selector_cls, n_candidates) for selector_cls, n_candidates in searches
        )
        self.progress_tracker.record_units_done(
            n_done=self.n_done, n_total=self.n_total, unit=CANDIDATE_ITERATIONS_UNIT
        )

    def record_search_finish(self, selector_cls: type[SuiteSelector], n_candidates: int) -> None:
        """Count a finished search of `selector_cls` among `n_candidates` candidates, and report the progress."""
        self.n_done += self._compute_candidate_iterations(selector_cls, n_candidates)
        self.progress_tracker.record_units_done(
            n_done=self.n_done, n_total=self.n_total, unit=CANDIDATE_ITERATIONS_UNIT
        )

    # --------------------------------------------------------------------------
    #  Helpers
    # --------------------------------------------------------------------------
    def _compute_candidate_iterations(self, selector_cls: type[SuiteSelector], n_candidates: int) -> int:
        """Return the candidate iterations of a search of `selector_cls` among `n_candidates` candidates."""
        return (
            selector_cls.compute_search_iterations_per_worker(
                n_candidates, iterations_per_candidate=self.iterations_per_candidate
            )
            * n_candidates
        )
