"""`CandidateCharacterizationTask` returns, for each of its candidates in their order, a characterization result or the
reason to reject the candidate, and runs snuffled's analyses at the tuple set size and budget of the task's settings."""

import math

import numpy as np
import pytest

from sunnbear._core.benchmark.mc_tuples import load_mc_tuples
from sunnbear._core.benchmark.protocol import DEFAULT_N_BISECTION_FEVALS, MCSolveSettings, max_fevals_for
from sunnbear._core.benchmark.suites.pipeline.diversity_features import (
    SNUFFLED_PROPERTIES,
    DiversityFeatureFactory,
)
from sunnbear._core.benchmark.suites.pipeline.fidelity import PipelineFidelity
from sunnbear._core.benchmark.suites.pipeline.snuffled_analysis import SnuffledAnalysisBudget
from sunnbear._core.benchmark.suites.pipeline.stages.s3_characterization import (
    CandidateCharacterizationResult,
    CandidateCharacterizationTask,
)
from sunnbear._core.problems.core import CRange, ProblemId
from tests.benchmark.suites.pipeline.example_formulas import define_formula_cls


def test_the_task_returns_a_characterization_or_a_reason_per_candidate(isolated_formula_registry, monkeypatch):
    """The task characterizes, fails or rejects each candidate by its f, with the 2 configs of the patched
    `DiversityFeatureFactory.solver_ids`:

    - a simple root gets its raw features and EDI, with the evaluation counts in [2, `max_fevals`], no incorrect solve,
      and for each config a largest ``n_fevals_eff`` between the config's geometric mean of ``n_fevals_eff`` and the
      budget `max_fevals`;
    - f that is NaN around its root fails the solves;
    - f that is exactly 0 around its root passes the solves and is rejected for its zero width.
    """
    # --- arrange ----------------------
    root_offset = 1 / 3
    define_formula_cls((99, 961), lambda x, c: x - c - root_offset, -1.0, 1.0)
    define_formula_cls(
        (99, 962), lambda x, c: math.nan if abs(x - c - root_offset) < 0.1 else x - c - root_offset, -1.0, 1.0
    )
    define_formula_cls(
        (99, 963), lambda x, c: 0.0 if abs(x - c - root_offset) < 1e-6 else x - c - root_offset, -1.0, 1.0
    )
    solver_ids = ("brent[variant='inverse_quadratic']", "illinois")
    monkeypatch.setattr(DiversityFeatureFactory, "solver_ids", property(lambda self: solver_ids))
    task = CandidateCharacterizationTask(
        candidates=tuple(
            (ProblemId.from_string(problem_id), CRange(c_min=-0.5, c_max=0.5))
            for problem_id in ["f99.961", "f99.962", "f99.963"]
        ),
        characterization_settings=PipelineFidelity.LOW.characterization_settings,
    )

    # --- act --------------------------
    [characterization, reason_of_nan, reason_of_zeros] = task.run()

    # --- assert -----------------------
    assert isinstance(characterization, CandidateCharacterizationResult)
    assert characterization.raw_features.shape == (len(DiversityFeatureFactory().feature_names),)
    n_solvers_features = 2 + 9
    max_fevals = max_fevals_for(n_bisection_fevals=DEFAULT_N_BISECTION_FEVALS)
    assert np.all(
        (characterization.raw_features[:n_solvers_features] >= 2.0)
        & (characterization.raw_features[:n_solvers_features] <= max_fevals)
    )
    assert characterization.edi == characterization.raw_features[2 + 4]
    assert characterization.n_incorrect_solves_per_config == (0, 0)
    for geomean, max_resulting_n_fevals_eff in zip(
        characterization.raw_features[:2], characterization.max_resulting_n_fevals_eff_per_config, strict=True
    ):
        assert geomean <= max_resulting_n_fevals_eff < max_fevals
    assert reason_of_nan == "function_error"
    assert reason_of_zeros == "snuffled_max_zero_width_too_large"


@pytest.mark.parametrize(
    "settings",
    [fidelity.characterization_settings for fidelity in PipelineFidelity],
    ids=[fidelity.name for fidelity in PipelineFidelity],
)
def test_the_task_runs_the_snuffled_analyses_of_its_settings(isolated_formula_registry, monkeypatch, settings):
    """The task runs 1 analysis at each tuple of the shipped Monte Carlo tuple set of size `snuffled_mc_size`, in the
    order of the tuples, each at the settings' budget, and puts the analyses' properties in the snuffled features."""
    # --- arrange ----------------------
    define_formula_cls((99, 964), lambda x, c: x - c - 1 / 3, -1.0, 1.0)
    analyses = []

    def record_analysis(budget, problem, properties, *, mc_solve_settings, mc_sample_idx):
        analyses.append((budget, mc_sample_idx, float(mc_solve_settings.cs[mc_sample_idx])))
        return dict.fromkeys(properties, 0.0)

    monkeypatch.setattr(SnuffledAnalysisBudget, "extract_properties_or_rejection_reason", record_analysis)
    c_range = CRange(c_min=-0.5, c_max=0.5)
    task = CandidateCharacterizationTask(
        candidates=((ProblemId.from_string("f99.964"), c_range),), characterization_settings=settings
    )

    # --- act --------------------------
    [characterization] = task.run()

    # --- assert -----------------------
    snuffled_v_values = load_mc_tuples(settings.snuffled_mc_size).v
    assert [(budget, mc_sample_idx) for budget, mc_sample_idx, _ in analyses] == [
        (settings.snuffled_budget, mc_sample_idx) for mc_sample_idx in range(settings.snuffled_mc_size)
    ]
    assert [c for _, _, c in analyses] == list(MCSolveSettings.map_v_onto_c_range(snuffled_v_values, c_range))
    assert isinstance(characterization, CandidateCharacterizationResult)
    np.testing.assert_array_equal(characterization.raw_features[-len(SNUFFLED_PROPERTIES) :], 0.0)
