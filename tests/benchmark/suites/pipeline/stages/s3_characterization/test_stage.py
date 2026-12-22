"""`CharacterizationStage` stores, for the kept candidates:

- their raw features;
- the scale of each feature sub-block;
- their EDIs;
- their incorrect solves.

The stage rejects the other candidates, and gives the same results with 1 or 2 workers.
"""

import math

import numpy as np
import pytest

from sunnbear._core.benchmark.protocol import DEFAULT_N_BISECTION_FEVALS, max_fevals_for
from sunnbear._core.benchmark.suites.pipeline.core import PipelineProgressTracker, PipelineStageId
from sunnbear._core.benchmark.suites.pipeline.diversity_features import (
    EDI_GPQ_LEVEL,
    SOLVERS_GPQ_LEVELS,
    DiversityFeatureFactory,
)
from sunnbear._core.benchmark.suites.pipeline.fidelity import PipelineFidelity
from sunnbear._core.benchmark.suites.pipeline.stages import (
    CandidateGenerationStage,
    CandidateValidationStage,
    CharacterizationStage,
)
from sunnbear._core.benchmark.suites.pipeline.state import (
    CharacterizationResults,
    CharacterizationStateAccessor,
    PipelineState,
)
from sunnbear._core.problems.core import CRange, FormulaRegistry, ProblemId
from sunnbear._core.utils.module_imports import worker_pool_for_modules
from sunnbear._core.utils.worker_pool import WorkerPool
from tests.benchmark.suites.pipeline.example_formulas import define_formula_cls
from tests.benchmark.suites.pipeline.example_states import build_state_before, record_calls


def _characterize(
    stage: CharacterizationStage, problem_ids: list[str], monkeypatch: pytest.MonkeyPatch
) -> tuple[PipelineState, CharacterizationResults]:
    """Run `stage` on the candidates `problem_ids`, each with the c-range ``[-0.5, 0.5]``, and return its results."""
    state = build_state_before(
        PipelineStageId.CHARACTERIZATION,
        [ProblemId.from_string(problem_id) for problem_id in problem_ids],
        c_range=CRange(c_min=-0.5, c_max=0.5),
    )
    calls = record_calls(monkeypatch, CharacterizationStateAccessor, "set_characterization_results")
    state.run_stage(stage, worker_pool=WorkerPool(n_workers=1), progress_tracker=PipelineProgressTracker())
    [(results,)] = calls
    return state, results


@pytest.mark.only_with_numba_jit
def test_the_stage_stores_the_features_their_scales_and_the_edis(isolated_formula_registry, monkeypatch):
    """On 2 candidates with a simple root and at the settings of `PipelineFidelity.HIGH`, the stage stores their raw
    features, a positive scale per feature sub-block, and each candidate's EDI, which equals its feature of the solvers
    block at the geometric pseudo-quantile (gpq) level `EDI_GPQ_LEVEL`."""
    # --- arrange ----------------------
    define_formula_cls((99, 981), lambda x, c: x - c - 1 / 3, -1.0, 1.0)
    define_formula_cls((99, 982), lambda x, c: (x - c - 1 / 3) ** 3 + 0.1 * (x - c - 1 / 3), -1.0, 1.0)
    problem_ids = [ProblemId.from_string(problem_id) for problem_id in ["f99.981", "f99.982"]]

    # --- act --------------------------
    _, results = _characterize(
        CharacterizationStage(PipelineFidelity.HIGH.characterization_settings), list(map(str, problem_ids)), monkeypatch
    )

    # --- assert -----------------------
    assert results.settings == PipelineFidelity.HIGH.characterization_settings
    assert results.raw_feature_matrix.problem_ids == tuple(problem_ids)
    assert all(scale > 0.0 for scale in results.sub_block_scales.scale_per_sub_block.values())
    edi_column = len(DiversityFeatureFactory().solver_ids) + SOLVERS_GPQ_LEVELS.index(EDI_GPQ_LEVEL)
    np.testing.assert_allclose(
        [results.edis[problem_id] for problem_id in problem_ids], results.raw_feature_matrix.values[:, edi_column]
    )


def test_the_stage_stores_the_kept_candidates_features_and_rejects_the_others(isolated_formula_registry, monkeypatch):
    """The candidate with a simple root gets every raw feature and no scales, because as the only kept candidate
    it leaves no pair to measure; the candidate whose f is NaN around its root is rejected."""
    # --- arrange ----------------------
    define_formula_cls((99, 971), lambda x, c: x - c - 1 / 3, -1.0, 1.0)
    define_formula_cls((99, 972), lambda x, c: math.nan if abs(x - c - 1 / 3) < 0.1 else x - c - 1 / 3, -1.0, 1.0)
    stage = CharacterizationStage(PipelineFidelity.LOW.characterization_settings)

    # --- act --------------------------
    state, results = _characterize(stage, ["f99.971", "f99.972"], monkeypatch)

    # --- assert -----------------------
    assert results.settings == PipelineFidelity.LOW.characterization_settings
    assert results.raw_feature_matrix.problem_ids == (ProblemId.from_string("f99.971"),)
    assert results.raw_feature_matrix.values.shape == (1, len(DiversityFeatureFactory().feature_names))
    assert results.sub_block_scales is None
    drop = state.drop_of(ProblemId.from_string("f99.972"))
    assert (drop.stage_id, drop.reason, drop.is_rejection) == (stage.stage_id, "function_error", True)


def test_the_stage_stores_each_configs_incorrect_solves_and_largest_n_fevals_eff_per_candidate(
    isolated_formula_registry, monkeypatch
):
    """The test runs 2 candidates: one with a simple root, and (x - c - 1/3)^21, whose flat root makes every solve of
    the `Illinois` and `AndersonBjorck` configs incorrect. Every solve of the other core configs is correct.

    On each of these 2 candidates, a config's largest ``n_fevals_eff`` is the full budget exactly when the config has an
    incorrect solve on that candidate. The stage keeps both candidates, so it also stores scales."""
    # --- arrange ----------------------
    define_formula_cls((99, 973), lambda x, c: x - c - 1 / 3, -1.0, 1.0)
    define_formula_cls((99, 974), lambda x, c: (x - c - 1 / 3) ** 21, -1.0, 1.0)
    stage = CharacterizationStage(PipelineFidelity.LOW.characterization_settings)

    # --- act --------------------------
    _, results = _characterize(stage, ["f99.973", "f99.974"], monkeypatch)

    # --- assert -----------------------
    n_solves = PipelineFidelity.LOW.characterization_settings.solver_mc_size
    assert results.n_incorrect_solves_per_config == {
        ProblemId.from_string("f99.973"): (0,) * len(DiversityFeatureFactory().solver_ids),
        ProblemId.from_string("f99.974"): tuple(
            n_solves if solver_id in {"anderson_bjorck", "illinois"} else 0
            for solver_id in DiversityFeatureFactory().solver_ids
        ),
    }
    assert all(scale > 0.0 for scale in results.sub_block_scales.scale_per_sub_block.values())
    assert results.solver_ids == DiversityFeatureFactory().solver_ids
    max_fevals = max_fevals_for(n_bisection_fevals=DEFAULT_N_BISECTION_FEVALS)
    for problem_id, n_incorrect_solves_per_config in results.n_incorrect_solves_per_config.items():
        for n_incorrect_solves, max_resulting_n_fevals_eff in zip(
            n_incorrect_solves_per_config, results.max_resulting_n_fevals_eff_per_config[problem_id], strict=True
        ):
            assert (max_resulting_n_fevals_eff == max_fevals) == (n_incorrect_solves > 0)
            assert 2 <= max_resulting_n_fevals_eff <= max_fevals


@pytest.mark.only_with_numba_jit
def test_the_stage_gives_the_same_results_with_1_or_2_workers():
    """With 2 worker processes, the scaled features of suite selection's candidate pool equal those of a run in this
    process, on 3 valid shipped candidates of 2 formulas."""
    # --- arrange ----------------------
    formulas = [formula for formula in FormulaRegistry.formulas() if formula.number in {(1, 4, 3, 2), (1, 4, 3, 4)}]
    module_names = {type(formula).__module__ for formula in formulas} | {
        config.declaring_module_name for config in DiversityFeatureFactory().solver_configs
    }

    # --- act --------------------------
    feature_matrices = []
    for n_workers in (1, 2):
        with worker_pool_for_modules(n_workers=n_workers, module_names=module_names) as worker_pool:
            state = PipelineState()
            for stage in [
                CandidateGenerationStage(formulas),
                CandidateValidationStage(),
                CharacterizationStage(PipelineFidelity.LOW.characterization_settings),
            ]:
                state.run_stage(stage, worker_pool=worker_pool, progress_tracker=PipelineProgressTracker())
        accessor = state.create_state_accessor(PipelineStageId.SUITE_SELECTION)
        feature_matrices.append(accessor.candidate_pool().feature_matrix)

    # --- assert -----------------------
    in_process_matrix, worker_processes_matrix = feature_matrices
    assert len(in_process_matrix.problem_ids) == 3
    assert worker_processes_matrix.problem_ids == in_process_matrix.problem_ids
    np.testing.assert_array_equal(worker_processes_matrix.values, in_process_matrix.values)
