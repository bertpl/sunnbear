"""`SuiteSelectionStage` selects the suites of every built-in series of benchmark suites."""

from collections.abc import Mapping, Sequence
from dataclasses import asdict
from datetime import datetime, timedelta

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
    SearchTiming,
    SuiteSelector,
    SunnbearASuiteSelector,
    SunnbearBSuiteSelector,
)
from sunnbear._core.benchmark.suites.pipeline.state import SuiteSelectionStateAccessor
from sunnbear._core.utils.worker_pool import WorkerPool

# `MODELED_SECONDS_UNIT` is the unit in which the stage reports its progress: each search's seconds as estimated by its
# `SearchTimeEstimator`, rounded to whole seconds.
#
# A search's share of the reported progress is its share of the modeled time, so the estimate of the stage's end is
# off only as much as the estimators are.
MODELED_SECONDS_UNIT = "modeled seconds"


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

    def __init__(self, *, selection_hours_per_series_id: Mapping[str, float]) -> None:
        """Create the stage, which gives each series the hours of `selection_hours_per_series_id`, keyed by `series_id`.

        Each series' `SuiteSelector` turns its hours into the iterations per worker of its searches, with
        `SuiteSelector.compute_iterations_per_worker_by_suite_size`.
        """
        self.selection_hours_per_series_id = selection_hours_per_series_id
        self.seed = derive_seed(root_seed=PIPELINE_ROOT_SEED, purpose=SeedPurpose.SUITE_SELECTION)

    @property
    def parameters(self) -> dict[str, float | int]:
        """Return the hours of each series, as ``selection_hours_<series_id>``, and the seed of max-div's searches."""
        return {
            **{
                f"selection_hours_{series_id}": hours for series_id, hours in self.selection_hours_per_series_id.items()
            },
            "seed": self.seed,
        }

    def run(
        self,
        state_accessor: SuiteSelectionStateAccessor,
        *,
        worker_pool: WorkerPool,
        progress_tracker: PipelineProgressTracker,
    ) -> None:
        """Store the tiers and the EDI bin mapping, select the suites, drop the other candidates, and store the details.

        max-div starts its own worker processes, whose number does not depend on `worker_pool`, so the pool's
        workers stay idle. The stage reports on its searches:

        - before each search, it logs the search's start, with its expected end, in the progress file and to stdout;
        - after each search, it reports its progress to `progress_tracker` in modeled seconds, and logs the search's
          `SearchTiming` in the progress file and to stdout;
        - after the last search, it logs the totals of measured and modeled seconds and their ratio.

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
        iterations_per_worker_by_suite_size_per_selector_cls = {
            selector_cls: selector_cls.compute_iterations_per_worker_by_suite_size(
                candidate_pool,
                largest_suite_size=largest_suite_size,
                selection_hours=self.selection_hours_per_series_id[selector_cls.series.series_id],
            )
            for selector_cls, largest_suite_size in largest_suite_size_per_selector_cls.items()
        }
        selection_progress_reporter = _SuiteSelectionProgressReporter(
            progress_tracker=progress_tracker,
            iterations_per_worker_by_suite_size_per_selector_cls=iterations_per_worker_by_suite_size_per_selector_cls,
        )

        # --- suites -----------------------------
        on_search_start = selection_progress_reporter.record_search_start
        on_search_finish = selection_progress_reporter.record_search_finish
        a_series_selector = SunnbearASuiteSelector(
            edi_bin_mapping=edi_bin_mapping,
            seed=self.seed,
            iterations_per_worker_by_suite_size=iterations_per_worker_by_suite_size_per_selector_cls[
                SunnbearASuiteSelector
            ],
            on_search_start=on_search_start,
            on_search_finish=on_search_finish,
        )
        all_selection_details = a_series_selector.select_suite_details(
            candidate_pool, largest_suite_size=largest_sb_suite_size
        )
        b_series_selector = SunnbearBSuiteSelector(
            a_series_test_problems_per_suite=[
                candidate_pool.subset(details.benchmark_suite.problem_ids) for details in all_selection_details
            ],
            edi_bin_mapping=edi_bin_mapping,
            seed=self.seed,
            iterations_per_worker_by_suite_size=iterations_per_worker_by_suite_size_per_selector_cls[
                SunnbearBSuiteSelector
            ],
            on_search_start=on_search_start,
            on_search_finish=on_search_finish,
        )
        all_selection_details += b_series_selector.select_suite_details(
            candidate_pool, largest_suite_size=largest_sb_suite_size
        )
        if largest_pub_suite_size is not None:
            pub_series_selector = PublicationsSuiteSelector(
                seed=self.seed,
                iterations_per_worker_by_suite_size=iterations_per_worker_by_suite_size_per_selector_cls[
                    PublicationsSuiteSelector
                ],
                on_search_start=on_search_start,
                on_search_finish=on_search_finish,
            )
            all_selection_details += pub_series_selector.select_suite_details(
                candidate_pool, largest_suite_size=largest_pub_suite_size
            )
        selection_progress_reporter.record_stage_time_totals()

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
    """`_SuiteSelectionProgressReporter` reports the progress of `SuiteSelectionStage` and logs its searches' timing.

    The reporter:

    - reports the modeled seconds done to the run's `PipelineProgressTracker`, out of a total that is known before
      the first search;
    - at the start of each search, logs in the progress file and prints to stdout the search's suite, its number out of
      the stage's searches, its modeled seconds and its expected end, so that both outputs show which search is running;
    - logs each search's `SearchTiming` in the progress file and prints it to stdout;
    - at the end, logs and prints the stage's totals of measured and modeled seconds, with their
      `measured_to_modeled_time_ratio`: a ratio far from 1 shows that the constants of the `SearchTimeEstimator`s no
      longer fit.
    """

    def __init__(
        self,
        *,
        progress_tracker: PipelineProgressTracker,
        iterations_per_worker_by_suite_size_per_selector_cls: Mapping[type[SuiteSelector], Mapping[int, int]],
    ) -> None:
        """Start at 0 modeled seconds done, and report the total to `progress_tracker`.

        The total of modeled seconds is the sum, over the selector classes, of what each class's `SearchTimeEstimator`
        gives for that class's iteration counts. Each selector class runs 1 search per suite size in its mapping, so the
        mappings also give the stage's number of searches.
        """
        self.progress_tracker = progress_tracker
        self.modeled_sec_total = sum(
            selector_cls.search_time_estimator.estimate_total_search_sec(iterations_per_worker_by_suite_size)
            for selector_cls, iterations_per_worker_by_suite_size in (
                iterations_per_worker_by_suite_size_per_selector_cls.items()
            )
        )
        self.n_searches_total = sum(
            len(iterations_per_worker_by_suite_size)
            for iterations_per_worker_by_suite_size in iterations_per_worker_by_suite_size_per_selector_cls.values()
        )
        self.n_searches_started = 0
        self.modeled_sec_done = 0.0
        self.measured_sec_done = 0.0
        self._report_progress()

    def record_search_start(self, suite_name: str, modeled_sec: float) -> None:
        """Log the start of the search of `suite_name` in the progress file and print it to stdout.

        The line holds the search's number out of all the stage's searches, its modeled seconds and its expected end in
        local time.
        """
        self.n_searches_started += 1
        expected_end = (datetime.now() + timedelta(seconds=modeled_sec)).strftime("%Y-%m-%d %H:%M")
        self.progress_tracker.record_log_entry(
            {
                "started_suite_name": suite_name,
                "search_number": self.n_searches_started,
                "n_searches_total": self.n_searches_total,
                "modeled_sec": modeled_sec,
                "expected_end": expected_end,
            }
        )
        print(
            f"search {self.n_searches_started} of {self.n_searches_total} started: {suite_name}, "
            f"{modeled_sec:.0f} s modeled, expected end {expected_end}"
        )

    def record_search_finish(self, search_timing: SearchTiming) -> None:
        """Log `search_timing`, count its modeled seconds as done, and report the stage's progress."""
        self.modeled_sec_done += search_timing.modeled_sec
        self.measured_sec_done += search_timing.measured_sec
        self.progress_tracker.record_log_entry(asdict(search_timing))
        print(search_timing.format_summary())
        self._report_progress()

    def record_stage_time_totals(self) -> None:
        """Log the stage's totals of measured and modeled seconds, and their ratio."""
        measured_to_modeled_time_ratio = self.measured_sec_done / self.modeled_sec_done
        self.progress_tracker.record_log_entry(
            {
                "measured_sec_total": self.measured_sec_done,
                "modeled_sec_total": self.modeled_sec_done,
                "measured_to_modeled_time_ratio": measured_to_modeled_time_ratio,
            }
        )
        print(
            f"suite selection: {self.measured_sec_done:.0f} s measured, {self.modeled_sec_done:.0f} s modeled, "
            f"measured_to_modeled_time_ratio {measured_to_modeled_time_ratio:.2f}"
        )

    # --------------------------------------------------------------------------
    #  Helpers
    # --------------------------------------------------------------------------
    def _report_progress(self) -> None:
        """Report the modeled seconds done and in total, rounded to whole seconds, to `progress_tracker`."""
        self.progress_tracker.record_units_done(
            n_done=round(self.modeled_sec_done), n_total=round(self.modeled_sec_total), unit=MODELED_SECONDS_UNIT
        )
