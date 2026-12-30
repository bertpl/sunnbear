"""The tests cover the build details of a pipeline run:

- `PipelineState.create_build_details` refuses a finished stage that did not write its information;
- the build details give only the information of the finished stages;
- they count the drops and the incorrect solves, and give each config's geometric mean and largest number of function
  evaluations per candidate;
- they list the rejections per formula, and give, per difficulty tier, each suite's number of test problems and of EDI
  bins without a candidate or without a test problem, and each suite's diversities and formula counts;
- the build details that are read back from their own files equal the ones that wrote them;
- they report the candidates that differ from those of the registered formulas.
"""

import dataclasses
import io

import numpy as np
import polars as pl
import pytest

from sunnbear._core.benchmark.suites.benchmark_suite import BenchmarkSuite
from sunnbear._core.benchmark.suites.pipeline.core import PipelineStageId, PipelineStop
from sunnbear._core.benchmark.suites.pipeline.diversity_features import DiversityFeatureFactory
from sunnbear._core.benchmark.suites.pipeline.fidelity import PipelineFidelity
from sunnbear._core.benchmark.suites.pipeline.selection import (
    DifficultyTier,
    EdiBinMapping,
    SuiteEdiBinInfo,
    SuiteSelectionDetails,
    SuiteSeparationInfo,
    SunnbearSuiteSelector,
)
from sunnbear._core.benchmark.suites.pipeline.state import (
    BenchmarkSuitesBuildDetails,
    CharacterizationResults,
    IntervalBounds,
    PipelineState,
    PipelineStateStorage,
)
from sunnbear._core.benchmark.suites.pipeline.state import build_details as build_details_module
from sunnbear._core.problems.core import CRange, FormulaRegistry
from sunnbear._core.utils.worker_pool import WorkerPool
from tests.benchmark.suites.pipeline.example_formulas import define_formula_cls
from tests.benchmark.suites.pipeline.example_states import (
    build_finished_state,
    build_state_before,
    example_problem_ids,
    example_raw_feature_matrix,
)

_PROBLEM_IDS = [*example_problem_ids(3, formula_index=1), *example_problem_ids(2, formula_index=2)]


@pytest.fixture(autouse=True)
def _characterize_with_bisection_only(monkeypatch: pytest.MonkeyPatch) -> None:
    """Patch `DiversityFeatureFactory.solver_ids` to bisection alone, so that each candidate has 1 count of incorrect
    solves and 1 largest ``n_fevals_eff``."""
    monkeypatch.setattr(DiversityFeatureFactory, "solver_ids", property(lambda self: ("bisection",)))


def _finished_state() -> PipelineState:
    """Return a state in which every stage finished: validation rejected 2 candidates, and suite selection dropped 1 of
    the 3 others and kept the 2 remaining ones in the suites `sb-1a` and `sb-1b`."""
    state = PipelineState()
    accessor = state.create_state_accessor(PipelineStageId.CANDIDATE_GENERATION)
    accessor.add_candidates(dict.fromkeys(_PROBLEM_IDS, IntervalBounds(a=-1.0, b=1.0)))
    state.finish_stage(PipelineStageId.CANDIDATE_GENERATION)
    accessor = state.create_state_accessor(PipelineStageId.CANDIDATE_VALIDATION)
    accessor.reject(_PROBLEM_IDS[0], "bound_to_width_ratio")
    accessor.reject(_PROBLEM_IDS[3], "bisection_count_not_exact")
    accessor.set_c_ranges(dict.fromkeys(accessor.remaining_problem_ids, CRange(c_min=-0.5, c_max=0.5)))
    state.finish_stage(PipelineStageId.CANDIDATE_VALIDATION)
    accessor = state.create_state_accessor(PipelineStageId.CHARACTERIZATION)
    problem_ids = accessor.remaining_problem_ids
    accessor.set_characterization_results(
        CharacterizationResults(
            settings=PipelineFidelity.LOW.characterization_settings,
            raw_feature_matrix=example_raw_feature_matrix(problem_ids),
            edis=dict.fromkeys(problem_ids, 10.0),
            n_incorrect_solves_per_config={problem_id: (idx,) for idx, problem_id in enumerate(problem_ids)},
            max_resulting_n_fevals_eff_per_config={
                problem_id: (40 + idx,) for idx, problem_id in enumerate(problem_ids)
            },
        )
    )
    state.finish_stage(PipelineStageId.CHARACTERIZATION)
    accessor = state.create_state_accessor(PipelineStageId.SUITE_SELECTION)
    accessor.set_difficulty_tiers(
        {_PROBLEM_IDS[1]: DifficultyTier.A, _PROBLEM_IDS[2]: DifficultyTier.A, _PROBLEM_IDS[4]: DifficultyTier.B}
    )
    accessor.set_edi_bin_mapping(EdiBinMapping(edi_lower_end=4.0, edi_upper_end=90.0, n_bisection_fevals=40))
    accessor.drop(_PROBLEM_IDS[2], "not_in_any_suite")
    accessor.set_suite_selection_details(
        [
            SuiteSelectionDetails(
                benchmark_suite=BenchmarkSuite(
                    series_id="sb-a", name="sb-1a", aliases=("sb-single",), problem_ids=(_PROBLEM_IDS[1],)
                ),
                diversity=0.5,
                edi_bin_info=SuiteEdiBinInfo(
                    suite_size=8,
                    merged_bin_ranges=((2, 4),),
                    n_candidates_per_bin=(2, 1, 0, 3, 1, 1, 0, 0),
                    n_test_problems_per_bin=(1, 0, 0, 2, 1, 1, 0, 0),
                ),
                separation_info=SuiteSeparationInfo(
                    l1_separations=(1.0, 4.0), formula_scaled_l1_separations=(0.5, 2.0)
                ),
            ),
            SuiteSelectionDetails(
                benchmark_suite=BenchmarkSuite(
                    series_id="sb-b", name="sb-1b", aliases=(), problem_ids=(_PROBLEM_IDS[4],)
                ),
                diversity=0.75,
            ),
        ]
    )
    state.finish_stage(PipelineStageId.SUITE_SELECTION)
    return state


@pytest.mark.parametrize("stage_id", list(PipelineStageId))
def test_the_build_details_refuse_a_finished_stage_without_its_information(stage_id: PipelineStageId):
    """A stage that finishes without writing its information makes `create_build_details` raise, naming the stage."""
    # --- arrange ----------------------
    state = build_state_before(stage_id, example_problem_ids(3))
    state.create_state_accessor(stage_id)
    state.finish_stage(stage_id)

    # --- act / assert -----------------
    with pytest.raises(ValueError, match=f"did not write their information: .*{stage_id}"):
        state.create_build_details()


def test_the_build_details_hold_only_the_information_of_finished_stages():
    """Suite selection stored the difficulty tiers, then stopped the run, so the build details hold the stop, the
    information of the stages before suite selection, and none of suite selection's."""
    # --- arrange ----------------------
    problem_ids = example_problem_ids(3)
    state = build_state_before(PipelineStageId.SUITE_SELECTION, problem_ids)
    state.create_state_accessor(PipelineStageId.SUITE_SELECTION).set_difficulty_tiers(
        dict.fromkeys(problem_ids, DifficultyTier.A)
    )
    stop = PipelineStop(stage_id=PipelineStageId.SUITE_SELECTION, reason="too few candidates")

    # --- act --------------------------
    build_details = state.create_build_details(stop=stop)

    # --- assert -----------------------
    assert build_details.stop == stop
    assert build_details.finished_stage_ids == tuple(PipelineStageId)[:3]
    assert build_details.edis() == dict.fromkeys(problem_ids, 10.0)
    assert build_details.difficulty_tiers() is None
    assert build_details.suite_tier_counts() is None
    assert build_details.incorrect_solves_table() is not None


def test_the_build_details_count_the_drops_per_formula_stage_and_reason():
    """The drop counts hold validation's 2 rejections and suite selection's drop, in run order, and the candidate counts
    give per formula what each stage received and kept."""
    # --- act --------------------------
    build_details = _finished_state().create_build_details()

    # --- assert -----------------------
    assert build_details.drop_counts().rows() == [
        ("f99.1", PipelineStageId.CANDIDATE_VALIDATION.value, "bound_to_width_ratio", True, 1),
        ("f99.2", PipelineStageId.CANDIDATE_VALIDATION.value, "bisection_count_not_exact", True, 1),
        ("f99.1", PipelineStageId.SUITE_SELECTION.value, "not_in_any_suite", False, 1),
    ]
    assert build_details.candidate_counts(PipelineStageId.CANDIDATE_VALIDATION).rows() == [
        ("f99.1", 3, 2),
        ("f99.2", 2, 1),
    ]
    assert build_details.candidate_counts(PipelineStageId.SUITE_SELECTION).rows() == [("f99.1", 2, 1), ("f99.2", 1, 1)]
    assert build_details.remaining_problem_ids == (_PROBLEM_IDS[1], _PROBLEM_IDS[4])


def test_the_build_details_give_each_stages_rejections_per_formula():
    """Validation's rejections are listed per formula, with its counts and its rejections per reason; suite selection
    drops a valid candidate only, so it has no rejections."""
    # --- arrange ----------------------
    build_details = _finished_state().create_build_details()

    # --- act --------------------------
    validation_rejections = build_details.rejections_per_formula(PipelineStageId.CANDIDATE_VALIDATION)
    suite_selection_rejections = build_details.rejections_per_formula(PipelineStageId.SUITE_SELECTION)

    # --- assert -----------------------
    assert validation_rejections == [
        ("f99.1", 3, 2, {"bound_to_width_ratio": 1}),
        ("f99.2", 2, 1, {"bisection_count_not_exact": 1}),
    ]
    assert suite_selection_rejections == []


def test_the_build_details_count_each_configs_incorrect_solves():
    """Over the 3 candidates that characterization kept, with 0, 1 and 2 incorrect solves of 64 each, the config has 3
    incorrect solves of 192."""
    # --- act --------------------------
    table = _finished_state().create_build_details().incorrect_solves_table()

    # --- assert -----------------------
    assert table.rows() == [("bisection", 192, 3, 3 / 192)]


def test_the_build_details_give_each_configs_geomean_and_largest_n_fevals_eff_per_candidate():
    """Over the candidates that characterization kept, the table gives 1 row per candidate and config, with the value
    of that config's geomean feature and its largest ``n_fevals_eff``."""
    # --- arrange ----------------------
    build_details = _finished_state().create_build_details()
    results = build_details.characterization_results()

    # --- act --------------------------
    table = build_details.n_fevals_table()

    # --- assert -----------------------
    assert table.rows() == [
        (str(problem_id), "bisection", results.raw_feature_matrix.values[idx, 0], 40 + idx)
        for idx, problem_id in enumerate(results.raw_feature_matrix.problem_ids)
    ]


def test_the_build_details_give_no_n_fevals_table_before_characterization_finished():
    """Characterization that did not finish gives no table."""
    # --- arrange ----------------------
    build_details = build_state_before(PipelineStageId.CHARACTERIZATION, example_problem_ids(3)).create_build_details()

    # --- act / assert -----------------
    assert build_details.n_fevals_table() is None


@pytest.mark.parametrize(
    "build_state, rows_expected",
    [
        pytest.param(
            _finished_state,
            [
                ("sb-1a", "sb-a", "A", 2, 0, 1),
                ("sb-1a", "sb-a", "B", 2, 1, 1),
                ("sb-1a", "sb-a", "C", 2, 0, 0),
                ("sb-1a", "sb-a", "D", 2, 2, 2),
            ],
            id="1_suite_with_bins",
        ),
        pytest.param(lambda: build_finished_state(example_problem_ids(8)), [], id="suites_without_bins"),
        pytest.param(
            lambda: build_state_before(PipelineStageId.SUITE_SELECTION, example_problem_ids(8)),
            None,
            id="suite_selection_not_finished",
        ),
    ],
)
def test_the_build_details_count_each_suites_edi_bins_per_tier(build_state, rows_expected):
    """Each difficulty tier of a suite with bins gives 1 row, with the tier's number of bins, how many of them hold no
    candidate, and how many hold no test problem; a suite without bins gives no row, and without a finished suite
    selection there is no table."""
    # --- act --------------------------
    table = build_state().create_build_details().suite_edi_bin_counts_per_tier()

    # --- assert -----------------------
    if rows_expected is None:
        assert table is None
    else:
        assert table.rows() == rows_expected


@pytest.mark.parametrize(
    "build_state, rows_expected",
    [
        pytest.param(_finished_state, [("sb-1a", "sb-a", 2.0, 1.0, None, 1, 1)], id="1_suite_with_separations"),
        pytest.param(lambda: build_finished_state(example_problem_ids(8)), [], id="suites_without_separations"),
        pytest.param(
            lambda: build_state_before(PipelineStageId.SUITE_SELECTION, example_problem_ids(8)),
            None,
            id="suite_selection_not_finished",
        ),
    ],
)
def test_the_build_details_give_each_suites_diversities_and_formula_counts(build_state, rows_expected):
    """A suite with separations gives 1 row, with its diversity under the L1 distance and the formula-scaled L1
    distance, its distance to the a-series suite if it has one, its number of formulas, and the largest number of its
    test problems per formula; a suite without separations gives no row, and without a finished suite selection there
    is no table."""
    # --- act --------------------------
    table = build_state().create_build_details().suite_diversities_and_formula_counts()

    # --- assert -----------------------
    if rows_expected is None:
        assert table is None
    else:
        assert table.rows() == rows_expected


def test_the_build_details_count_each_suites_tiers():
    """Each suite's row gives its name, series id, size, count per tier and diversity score, in the order of the
    suites."""
    # --- act --------------------------
    table = _finished_state().create_build_details().suite_tier_counts()

    # --- assert -----------------------
    assert table.select("suite_name", "series_id", "size", "n_candidates_a", "n_candidates_b", "diversity").rows() == [
        ("sb-1a", "sb-a", 1, 1, 0, 0.5),
        ("sb-1b", "sb-b", 1, 0, 1, 0.75),
    ]


def test_the_suite_selection_distance_is_the_one_that_the_selectors_compute_on_the_candidate_pool():
    """The distance of 2 test problems equals the selectors' distance on suite selection's candidate pool, in both
    orders, and a test problem lies at distance 0 from itself."""
    # --- arrange ----------------------
    problem_ids = example_problem_ids(4)
    state = build_state_before(PipelineStageId.SUITE_SELECTION, problem_ids)
    candidate_pool = state.create_state_accessor(PipelineStageId.SUITE_SELECTION).candidate_pool()
    distances_expected = SunnbearSuiteSelector.compute_distances(candidate_pool, candidate_pool)

    # --- act --------------------------
    build_details = state.create_build_details()
    distances = [
        [
            build_details.compute_suite_selection_distance(problem_id, other_problem_id)
            for other_problem_id in problem_ids
        ]
        for problem_id in problem_ids
    ]

    # --- assert -----------------------
    np.testing.assert_allclose(distances, distances_expected, rtol=1e-12)
    assert distances[0][1] > 0.0
    assert distances[0][0] == 0.0


@pytest.mark.parametrize(
    "stage_id, n_candidates, message",
    [
        pytest.param(PipelineStageId.CHARACTERIZATION, 3, "did not finish", id="before_characterization"),
        pytest.param(PipelineStageId.SUITE_SELECTION, 1, "fewer than 2 candidates", id="no_scales"),
    ],
)
def test_the_suite_selection_distance_needs_the_scales_of_characterization(stage_id, n_candidates, message):
    """`compute_suite_selection_distance` raises if characterization did not finish, or kept too few candidates to
    compute the scales of the features."""
    # --- arrange ----------------------
    problem_ids = example_problem_ids(n_candidates)
    build_details = build_state_before(stage_id, problem_ids).create_build_details()

    # --- act / assert -----------------
    with pytest.raises(ValueError, match=message):
        build_details.compute_suite_selection_distance(problem_ids[0], problem_ids[-1])


def test_the_suite_selection_distance_refuses_a_problem_id_without_features():
    """`compute_suite_selection_distance` raises a `KeyError` for a test problem that characterization did not keep."""
    # --- arrange ----------------------
    *problem_ids, unknown_problem_id = example_problem_ids(4)
    build_details = build_state_before(PipelineStageId.SUITE_SELECTION, problem_ids).create_build_details()

    # --- act / assert -----------------
    with pytest.raises(KeyError):
        build_details.compute_suite_selection_distance(problem_ids[0], unknown_problem_id)


def test_the_build_details_rebuilt_from_their_files_equal_the_original():
    """Every read method returns the same value on the build details read back from their files as on the original
    ones."""
    # --- arrange ----------------------
    build_details = _finished_state().create_build_details(
        stop=PipelineStop(stage_id=PipelineStageId.SUITE_SELECTION, reason="example")
    )

    # --- act --------------------------
    read_back = BenchmarkSuitesBuildDetails.from_files(build_details.to_files())

    # --- assert -----------------------
    assert (read_back.finished_stage_ids, read_back.stop) == (build_details.finished_stage_ids, build_details.stop)
    assert read_back.problem_ids == build_details.problem_ids
    assert [read_back.drop_of(p) for p in _PROBLEM_IDS] == [build_details.drop_of(p) for p in _PROBLEM_IDS]
    # The suite detailed results are not part of the build details, so they have no read method.
    for read_method in [
        field.name
        for field in dataclasses.fields(PipelineStateStorage)
        if field.name not in ("candidate_registry", "characterization_results", "suite_detailed_results_per_series")
    ]:
        assert getattr(read_back, read_method)() == getattr(build_details, read_method)()
    results, read_back_results = (details.characterization_results() for details in (build_details, read_back))
    assert read_back_results.settings == results.settings
    assert read_back_results.raw_feature_matrix.problem_ids == results.raw_feature_matrix.problem_ids
    np.testing.assert_array_equal(read_back_results.raw_feature_matrix.values, results.raw_feature_matrix.values)
    assert read_back_results.edis == results.edis
    assert read_back.edis() == build_details.edis() == dict(results.edis)
    assert read_back_results.n_incorrect_solves_per_config == results.n_incorrect_solves_per_config
    assert read_back_results.max_resulting_n_fevals_eff_per_config == results.max_resulting_n_fevals_eff_per_config
    assert read_back_results.solver_ids == results.solver_ids == ("bisection",)


@pytest.mark.parametrize("n_finished_stages", [0, 2])
def test_the_build_details_of_a_run_that_stopped_early_read_back_their_files(n_finished_stages: int):
    """When no stage, or only the first 2 stages, finished, the build details write no files for the later stages, and
    the build details read back from the files hold none of those stages' information."""
    # --- arrange ----------------------
    stage_id = list(PipelineStageId)[n_finished_stages]
    build_details = build_state_before(stage_id, example_problem_ids(3)).create_build_details()

    # --- act --------------------------
    read_back = BenchmarkSuitesBuildDetails.from_files(build_details.to_files())

    # --- assert -----------------------
    assert read_back.finished_stage_ids == tuple(PipelineStageId)[:n_finished_stages]
    assert read_back.c_ranges() == build_details.c_ranges()
    assert read_back.edis() is None
    assert read_back.suite_selection_details() is None
    assert read_back.incorrect_solves_table() is None


def test_the_build_details_refuse_files_written_with_other_solver_configs(monkeypatch):
    """Build details written while bisection alone characterized the candidates are refused once the factory names
    other solver configs."""
    # --- arrange ----------------------
    files = (
        build_state_before(PipelineStageId.SUITE_SELECTION, example_problem_ids(3)).create_build_details().to_files()
    )
    monkeypatch.setattr(DiversityFeatureFactory, "solver_ids", property(lambda self: ("illinois",)))

    # --- act / assert -----------------
    with pytest.raises(ValueError, match=r"computed with the solver configs \['bisection'\], not with \['illinois'\]"):
        BenchmarkSuitesBuildDetails.from_files(files)


def test_the_build_details_refuse_characterization_results_that_lack_a_column():
    """Build details whose characterization results lack the column of a config's largest ``n_fevals_eff``, as an
    older sunnbear wrote them, are refused with an error that names the missing column."""
    # --- arrange ----------------------
    files = (
        build_state_before(PipelineStageId.SUITE_SELECTION, example_problem_ids(3)).create_build_details().to_files()
    )
    table = pl.read_parquet(files["characterization_results.parquet"]).drop("max_resulting_n_fevals_eff_bisection")
    buffer = io.BytesIO()
    table.write_parquet(buffer)
    files["characterization_results.parquet"] = buffer.getvalue()

    # --- act / assert -----------------
    with pytest.raises(ValueError, match=r"lack the columns \['max_resulting_n_fevals_eff_bisection'\]"):
        BenchmarkSuitesBuildDetails.from_files(files)


def test_the_build_details_report_the_candidates_that_differ_from_the_registered_ones(
    isolated_formula_registry, monkeypatch
):
    """Build details of exactly the candidates of the registered formulas fit; once a formula is added, its candidates
    are reported missing, and a candidate of no registered formula is reported as not registered."""
    # --- arrange ----------------------
    formula = define_formula_cls((99, 991), lambda x, c: x - c, -1.0, 1.0)()
    other_formula = define_formula_cls((99, 992), lambda x, c: x - c - 0.25, -1.0, 1.0)()
    problem_ids = [candidate.id for candidate in formula.build_all_candidates()]
    fitting_build_details = build_state_before(PipelineStageId.SUITE_SELECTION, problem_ids).create_build_details()
    build_details_with_unregistered_candidate = build_state_before(
        PipelineStageId.SUITE_SELECTION, [*problem_ids, *example_problem_ids(1)]
    ).create_build_details()

    # --- act --------------------------
    # a worker process cannot import the classes that this test defines, so the pool runs the tasks in this process
    monkeypatch.setattr(build_details_module, "worker_pool_for_modules", lambda **kwargs: WorkerPool(n_workers=1))
    monkeypatch.setattr(FormulaRegistry, "formulas", classmethod(lambda cls: (formula,)))
    fitting_reasons = fitting_build_details.staleness_reasons()
    unregistered_candidate_reasons = build_details_with_unregistered_candidate.staleness_reasons()
    monkeypatch.setattr(FormulaRegistry, "formulas", classmethod(lambda cls: (formula, other_formula)))
    missing_candidate_reasons = fitting_build_details.staleness_reasons()

    # --- assert -----------------------
    assert fitting_reasons == []
    assert unregistered_candidate_reasons == [f"1 candidates are not registered, e.g. {example_problem_ids(1)[0]}"]
    assert missing_candidate_reasons == [
        f"1 registered candidates are missing, e.g. {other_formula.build_all_candidates()[0].id}"
    ]
