"""`SuiteSelectionStage` selects the built-in series of benchmark suites from the candidates' features:

- the size of the largest suites of disjoint series is the largest size that each series declares and that,
  multiplied by the number of series, is at most the number of candidates, and the stage stops the pipeline when the
  candidates are too few for 2 suites of the smallest size of the a-series and the b-series;
- it stores each candidate's tier and the run's EDI bin mapping, selects 2 disjoint largest suites of the a-series and
  the b-series, and drops the other candidates;
- the pub-series selects its suites from the candidates of category 1 alone, and the stage does not drop the
  candidates of the pub-series' largest suite;
- where a tier has too few candidates for the largest suites of both the a-series and the b-series, the largest suite
  of the b-series gets the candidates of that tier that the a-series leaves, and the bins of that suite count those
  candidates;
- each series' smaller suites lie inside its larger ones, and every suite holds a quarter of its test problems per
  tier when the candidates allow;
- every suite carries the id of its series, and the name and aliases that its series gives it;
- every suite's diversity score is the score of its own test problems, by the objective of its series;
- the stage records each series' hours and max-div's seed in its parameters;
- the stage reports its progress in modeled seconds, whose total is about the sum of the series' hours, and logs the
  start and the timing of each search and the stage's totals in the progress file.
"""

from collections import Counter
from itertools import pairwise

import numpy as np
import polars as pl
import pytest

from sunnbear._core.benchmark.protocol import DEFAULT_N_BISECTION_FEVALS
from sunnbear._core.benchmark.suites.benchmark_suite import BUILT_IN_SERIES, PUB_SERIES, SB_A_SERIES, SB_B_SERIES
from sunnbear._core.benchmark.suites.pipeline.core import PipelineProgressTracker, PipelineStageId, PipelineStopError
from sunnbear._core.benchmark.suites.pipeline.selection import (
    DifficultyTier,
    EdiBinMapping,
    SearchTiming,
)
from sunnbear._core.benchmark.suites.pipeline.stages import SuiteSelectionStage
from sunnbear._core.benchmark.suites.pipeline.stages.s4_suite_selection.stage import MODELED_SECONDS_UNIT
from sunnbear._core.benchmark.suites.pipeline.state import BenchmarkSuitesBuildDetails
from sunnbear._core.problems.catalog.c01_published_test_problems import PublishedTestProblems
from sunnbear._core.utils.worker_pool import WorkerPool
from tests.benchmark.suites.pipeline.example_states import (
    EXAMPLE_SELECTION_HOURS_PER_SERIES_ID,
    build_state_before,
    example_problem_ids,
)

A, B, C, D = DifficultyTier

# The stage runs no tasks in the pool, so the pool's processes never start; max-div starts its own workers.
_TWO_WORKER_POOL = WorkerPool(n_workers=2)
_SELECTION_HOURS_PER_SERIES_ID = EXAMPLE_SELECTION_HOURS_PER_SERIES_ID
# These are the ranges of each tier's EDIs, relative to `DEFAULT_N_BISECTION_FEVALS`; the EDIs differ within a tier,
# so that the distance between 2 EDIs of 1 tier is not 0.
_EDI_RATIO_RANGE_BY_TIER = {A: (0.1, 0.2), B: (0.3, 0.45), C: (0.6, 0.9), D: (1.2, 3.5)}


def _select_suites(
    tier_counts: dict[DifficultyTier, int],
    stage: SuiteSelectionStage,
    *,
    published_tier_counts: dict[DifficultyTier, int] | None = None,
    progress_tracker: PipelineProgressTracker | None = None,
) -> BenchmarkSuitesBuildDetails:
    """Run `stage` on `tier_counts` candidates of each tier, and `published_tier_counts` more of category 1, and return
    the build details of the run.

    The candidates of category 1 are of formula 1.900, which no catalog holds; the others are of formula 99.1.

    The stage reports its progress to `progress_tracker`, or to a new tracker without a workspace if it is ``None``.
    """
    tiers = [tier for tier, count in tier_counts.items() for _ in range(count)]
    published_tiers = [tier for tier, count in (published_tier_counts or {}).items() for _ in range(count)]
    problem_ids = example_problem_ids(len(tiers)) + example_problem_ids(
        len(published_tiers), category_number=1, formula_index=900
    )
    tiers += published_tiers
    rng = np.random.default_rng(seed=4)
    edis = {
        problem_id: rng.uniform(*_EDI_RATIO_RANGE_BY_TIER[tier]) * DEFAULT_N_BISECTION_FEVALS
        for problem_id, tier in zip(problem_ids, tiers, strict=True)
    }
    state = build_state_before(PipelineStageId.SUITE_SELECTION, problem_ids, edis=edis)
    state.run_stage(
        stage,
        worker_pool=_TWO_WORKER_POOL,
        progress_tracker=progress_tracker if progress_tracker is not None else PipelineProgressTracker(),
    )
    return state.create_build_details()


def _check_series_and_bins(build_details: BenchmarkSuitesBuildDetails, *, has_a_quarter_per_tier: bool = True) -> None:
    """Check the suites of every series, and that each suite holds the next smaller one of its series:

    - the a-series and the b-series share no test problem, and the bins of each of their suites count the suite's
      test problems;
    - each suite of the pub-series holds only candidates of category 1, and has no bins.

    With `has_a_quarter_per_tier`, also check that every suite of the a-series and the b-series holds a quarter of its
    test problems in each difficulty tier.
    """
    difficulty_tiers = build_details.difficulty_tiers()
    all_selection_details = list(build_details.suite_selection_details().values())
    problem_ids_by_series_id = {series.series_id: set() for series in BUILT_IN_SERIES}
    for selection_details in all_selection_details:
        suite = selection_details.benchmark_suite
        problem_ids_by_series_id[suite.series_id] |= set(suite.problem_ids)
        if suite.series_id == PUB_SERIES.series_id:
            assert selection_details.edi_bin_info is None
            assert all(
                PublishedTestProblems.is_ancestor_of(problem_id.formula_number) for problem_id in suite.problem_ids
            )
        else:
            edi_bin_info = selection_details.edi_bin_info
            assert edi_bin_info.suite_size == len(suite.problem_ids) == sum(edi_bin_info.n_test_problems_per_bin)
            if has_a_quarter_per_tier:
                tier_counts = Counter(difficulty_tiers[problem_id] for problem_id in suite.problem_ids)
                assert all(tier_counts[tier] == len(suite.problem_ids) // 4 for tier in DifficultyTier)
    assert not problem_ids_by_series_id[SB_A_SERIES.series_id] & problem_ids_by_series_id[SB_B_SERIES.series_id]
    for selection_details, next_selection_details in pairwise(all_selection_details):
        suite, next_suite = selection_details.benchmark_suite, next_selection_details.benchmark_suite
        if suite.series_id == next_suite.series_id:
            assert set(next_suite.problem_ids) < set(suite.problem_ids)


@pytest.mark.parametrize(
    "disjoint_series, n_candidates, largest_suite_size_expected",
    [
        pytest.param((SB_A_SERIES, SB_B_SERIES), 127, None, id="sb_too_few"),
        pytest.param((SB_A_SERIES, SB_B_SERIES), 128, 64, id="sb_smallest"),
        pytest.param((SB_A_SERIES, SB_B_SERIES), 300, 128, id="sb_between_sizes"),
        pytest.param((SB_A_SERIES, SB_B_SERIES), 2047, 512, id="sb_just_below_2_suites_of_1024"),
        pytest.param((SB_A_SERIES, SB_B_SERIES), 9999, 1024, id="sb_capped_at_1024"),
        pytest.param((PUB_SERIES,), 63, None, id="pub_too_few"),
        pytest.param((PUB_SERIES,), 64, 64, id="pub_smallest"),
        pytest.param((PUB_SERIES,), 1007, 512, id="pub_capped_at_512"),
    ],
)
def test_the_largest_suite_size_is_the_largest_at_which_the_disjoint_suites_fit(
    disjoint_series, n_candidates, largest_suite_size_expected
):
    """The size of the largest suites of disjoint series is the largest size that each of them declares and that,
    multiplied by the number of series, is at most the number of candidates, or None when even the smallest such size
    is too large."""
    # --- act / assert -----------------
    assert (
        SuiteSelectionStage._choose_largest_suite_size(n_candidates, disjoint_series=disjoint_series)
        == largest_suite_size_expected
    )


def test_the_stage_stops_the_pipeline_below_2_suites_of_the_smallest_size():
    """The stage stops the pipeline for 127 candidates, fewer than 2 suites of 64 need, and the message gives the
    127."""
    # --- arrange ----------------------
    problem_ids = example_problem_ids(127)
    state = build_state_before(PipelineStageId.SUITE_SELECTION, problem_ids, edis=dict.fromkeys(problem_ids, 5.0))

    # --- act / assert -----------------
    with pytest.raises(
        PipelineStopError,
        match=r"^There are 127 candidates, fewer than the 128 that 2 benchmark suites of 64 test problems need\.$",
    ):
        state.run_stage(
            SuiteSelectionStage(selection_hours_per_series_id=_SELECTION_HOURS_PER_SERIES_ID),
            worker_pool=_TWO_WORKER_POOL,
            progress_tracker=PipelineProgressTracker(),
        )


@pytest.mark.only_with_numba_jit
def test_the_stage_selects_2_disjoint_largest_suites_and_drops_the_other_candidates():
    """Of 160 candidates, 40 of each tier, the stage selects `sb-64a` of the a-series, alias `sb-xsmall`, and `sb-64b`
    of the b-series, and drops the other 32 with the reason `not_in_any_suite`.

    Each suite holds 16 test problems of each tier. The score of `sb-64a` is its formula-scaled L1 diversity, and the
    score of `sb-64b` is the geometric mean of its formula-scaled L1 diversity and its distance to `sb-64a`. The
    build details hold the run's EDI bin mapping, whose ends are the smallest and the largest EDI of the 160
    candidates."""
    # --- act --------------------------
    build_details = _select_suites(
        {A: 40, B: 40, C: 40, D: 40}, SuiteSelectionStage(selection_hours_per_series_id=_SELECTION_HOURS_PER_SERIES_ID)
    )

    # --- assert -----------------------
    all_selection_details = build_details.suite_selection_details()
    assert [
        (name, details.benchmark_suite.series_id, details.benchmark_suite.aliases)
        for name, details in all_selection_details.items()
    ] == [("sb-64a", "sb-a", ("sb-xsmall",)), ("sb-64b", "sb-b", ())]
    assert len(build_details.difficulty_tiers()) == 160
    edis = np.array(list(build_details.edis().values()))
    assert build_details.edi_bin_mapping() == EdiBinMapping(
        edi_lower_end=edis.min(), edi_upper_end=edis.max(), n_bisection_fevals=DEFAULT_N_BISECTION_FEVALS
    )
    drops = [build_details.drop_of(problem_id) for problem_id in build_details.problem_ids]
    assert Counter(drop.reason for drop in drops if drop is not None) == {"not_in_any_suite": 32}
    assert build_details.suite_tier_counts().select("n_candidates_a", "n_candidates_d").rows() == [(16, 16), (16, 16)]
    a_details, b_details = all_selection_details.values()
    a_separation_info, b_separation_info = a_details.separation_info, b_details.separation_info
    assert a_details.distance_to_a_series_suite is None
    assert a_details.diversity > 0.0
    assert a_details.diversity == pytest.approx(a_separation_info.formula_scaled_l1_diversity, rel=1e-5)
    assert b_details.diversity == pytest.approx(
        np.sqrt(b_separation_info.formula_scaled_l1_diversity * b_details.distance_to_a_series_suite), rel=1e-12
    )
    assert b_details.distance_to_a_series_suite > 0.0
    _check_series_and_bins(build_details)


@pytest.mark.only_with_numba_jit
def test_the_b_series_carries_a_shortage_and_the_stage_records_its_parameters():
    """Only 24 candidates are of tier D: `sb-64a` takes 16 of them, so `sb-64b` holds the other 8, and its 16 bins of D
    form 1 merged bin that counts those 8 candidates; the stage's parameters record each series' hours and max-div's
    seed."""
    # --- arrange ----------------------
    stage = SuiteSelectionStage(selection_hours_per_series_id=_SELECTION_HOURS_PER_SERIES_ID)

    # --- act --------------------------
    build_details = _select_suites({A: 40, B: 40, C: 56, D: 24}, stage)

    # --- assert -----------------------
    suite_tier_counts = build_details.suite_tier_counts()
    a_suite_tier_counts = suite_tier_counts.filter(pl.col("suite_name") == "sb-64a")
    b_suite_tier_counts = suite_tier_counts.filter(pl.col("suite_name") == "sb-64b")
    assert all(a_suite_tier_counts.select(f"n_candidates_{tier.lower()}").item() == 16 for tier in "ABCD")
    assert b_suite_tier_counts.select("n_candidates_d").item() == 8
    assert all(b_suite_tier_counts.select(f"n_candidates_{tier.lower()}").item() >= 16 for tier in "ABC")
    b_suite_edi_bin_info = build_details.suite_selection_details()["sb-64b"].edi_bin_info
    assert (48, 64) in b_suite_edi_bin_info.merged_bin_ranges
    assert sum(b_suite_edi_bin_info.n_candidates_per_bin[48:]) == 8
    _check_series_and_bins(build_details, has_a_quarter_per_tier=False)
    assert stage.parameters == {
        **{f"selection_hours_{series_id}": hours for series_id, hours in _SELECTION_HOURS_PER_SERIES_ID.items()},
        "seed": stage.seed,
    }


@pytest.mark.only_with_numba_jit
def test_each_series_nests_its_suites():
    """256 candidates fill 2 series of a suite of 128 and a suite of 64, each smaller suite inside the larger one of
    its series, and each suite holds a quarter of its test problems per tier."""
    # --- act --------------------------
    build_details = _select_suites(
        {A: 64, B: 64, C: 64, D: 64}, SuiteSelectionStage(selection_hours_per_series_id=_SELECTION_HOURS_PER_SERIES_ID)
    )

    # --- assert -----------------------
    all_selection_details = build_details.suite_selection_details()
    assert [(name, details.benchmark_suite.aliases) for name, details in all_selection_details.items()] == [
        ("sb-128a", ("sb-small",)),
        ("sb-64a", ("sb-xsmall",)),
        ("sb-128b", ()),
        ("sb-64b", ()),
    ]
    _check_series_and_bins(build_details)


@pytest.mark.only_with_numba_jit
def test_the_pub_series_nests_suites_of_category_1_and_the_drops_keep_its_candidates():
    """Of 160 candidates, 140 of category 1, the stage selects `sb-64a` and `sb-64b`, and `pub-128` and `pub-64` from
    the 140 alone; it drops only the candidates that none of `sb-64a`, `sb-64b` and `pub-128` holds."""
    # --- act --------------------------
    build_details = _select_suites(
        {A: 5, B: 5, C: 5, D: 5},
        SuiteSelectionStage(selection_hours_per_series_id=_SELECTION_HOURS_PER_SERIES_ID),
        published_tier_counts={A: 35, B: 35, C: 35, D: 35},
    )

    # --- assert -----------------------
    all_selection_details = build_details.suite_selection_details()
    assert list(all_selection_details) == ["sb-64a", "sb-64b", "pub-128", "pub-64"]
    kept_problem_id_set = {
        problem_id
        for name in ("sb-64a", "sb-64b", "pub-128")
        for problem_id in all_selection_details[name].benchmark_suite.problem_ids
    }
    drops = [build_details.drop_of(problem_id) for problem_id in build_details.problem_ids]
    assert Counter(drop.reason for drop in drops if drop is not None) == {
        "not_in_any_suite": 160 - len(kept_problem_id_set)
    }
    _check_series_and_bins(build_details)


@pytest.mark.only_with_numba_jit
def test_the_stage_reports_modeled_seconds_and_logs_the_start_and_the_timing_of_each_search():
    """The stage's progress counts modeled seconds up to its total, which is about the sum of the series' hours; the
    stage logs the start and then the `SearchTiming` of each search, in the order of the searches, and then its totals
    with their ratio.

    Of 160 candidates, 140 of category 1, the stage runs 4 searches:

    - `sb-64a` among all 160 candidates, and `sb-64b` among the 96 outside `sb-64a`;
    - `pub-128` among the 140 of category 1;
    - `pub-64` among the 128 of `pub-128`.
    """
    # --- arrange ----------------------
    progress_tracker = PipelineProgressTracker(stage_ids=[PipelineStageId.SUITE_SELECTION])

    # --- act --------------------------
    _select_suites(
        {A: 5, B: 5, C: 5, D: 5},
        SuiteSelectionStage(selection_hours_per_series_id=_SELECTION_HOURS_PER_SERIES_ID),
        published_tier_counts={A: 35, B: 35, C: 35, D: 35},
        progress_tracker=progress_tracker,
    )

    # --- assert -----------------------
    [stage_progress] = progress_tracker.progress().stages
    *search_entries, totals_entry = stage_progress.log_entries
    start_entries = search_entries[0::2]
    search_timings = [SearchTiming(**entry) for entry in search_entries[1::2]]
    assert [timing.suite_name for timing in search_timings] == ["sb-64a", "sb-64b", "pub-128", "pub-64"]
    assert [
        (entry["started_suite_name"], entry["search_number"], entry["n_searches_total"], entry["modeled_sec"])
        for entry in start_entries
    ] == [(timing.suite_name, i, 4, timing.modeled_sec) for i, timing in enumerate(search_timings, start=1)]
    assert [timing.n_candidates for timing in search_timings] == [160, 96, 140, 128]
    modeled_sec = sum(timing.modeled_sec for timing in search_timings)
    assert modeled_sec == pytest.approx(3600 * sum(_SELECTION_HOURS_PER_SERIES_ID.values()), rel=0.01)
    assert totals_entry["modeled_sec_total"] == pytest.approx(modeled_sec)
    assert totals_entry["measured_to_modeled_time_ratio"] == pytest.approx(
        totals_entry["measured_sec_total"] / modeled_sec
    )
    assert stage_progress.unit == MODELED_SECONDS_UNIT
    assert stage_progress.n_units_done == stage_progress.n_units_total == round(modeled_sec)
