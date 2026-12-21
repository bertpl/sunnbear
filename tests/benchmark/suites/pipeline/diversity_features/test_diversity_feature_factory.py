"""The tests check that `DiversityFeatureFactory`:

- characterizes with the registered configs whose role marks them for characterization;
- names its features;
- computes a candidate's raw features in natural units;
- takes the EDI's sub-block from the gpq at the EDI's level;
- fits 1 scale per feature: its mean pairwise L1 distance for the geomean ratios, and 1.0 for every other feature;
- fits 1 scale per sub-block: on the log of the EDI, on the logs of the geomeans' ratios to the EDI divided by their
  features' scales, on the logs of the gpqs' ratios to the EDI, and on the raw properties;
- builds the matrix with each column divided by its feature's scale, then each sub-block by its scale times the number
  of sub-blocks of its block, and refuses feature scales of other features.
"""

from dataclasses import replace

import numpy as np
import pytest
from snuffled import FunctionProperty, RootProperty

from sunnbear._core.benchmark.protocol import DEFAULT_N_BISECTION_FEVALS, max_fevals_for
from sunnbear._core.benchmark.suites.pipeline.diversity_features import (
    EDI_GPQ_LEVEL,
    SNUFFLED_PROPERTIES,
    SOLVERS_GPQ_LEVELS,
    DiversityFeatureFactory,
    FeatureBlock,
    FeatureMatrix,
    FeatureSubBlock,
    FeatureSubBlockScales,
)
from sunnbear._core.problems.core import ProblemId
from sunnbear._core.solvers.core import SolverConfigRegistry
from sunnbear._core.stats import gini_mean_difference, gpq, mean_pairwise_l1

_SOLVER_IDS = ("regula_falsi", "bisection")
_FACTORY = DiversityFeatureFactory()
_N_SOLVERS_FEATURES = 2 + len(SOLVERS_GPQ_LEVELS)
_MAX_FEVALS = max_fevals_for(n_bisection_fevals=DEFAULT_N_BISECTION_FEVALS)


@pytest.fixture
def patched_solver_ids(monkeypatch: pytest.MonkeyPatch) -> None:
    """Patch `DiversityFeatureFactory.solver_ids` to `_SOLVER_IDS`, so that the expected features stay small."""
    monkeypatch.setattr(DiversityFeatureFactory, "solver_ids", property(lambda self: _SOLVER_IDS))


def _raw_feature_matrix(n_candidates: int) -> FeatureMatrix:
    """Return random raw features of `n_candidates` candidates, with evaluation counts in [2, max_fevals]."""
    rng = np.random.default_rng(seed=1)
    values = np.hstack(
        [
            rng.uniform(2, _MAX_FEVALS, size=(n_candidates, _N_SOLVERS_FEATURES)),
            rng.random((n_candidates, len(SNUFFLED_PROPERTIES))),
        ]
    )
    problem_ids = tuple(ProblemId.from_string(f"f99.{idx + 1}") for idx in range(n_candidates))
    return FeatureMatrix(problem_ids=problem_ids, values=values)


def test_the_solver_configs_are_the_registered_configs_that_characterize():
    """The solver configs are the registered configs whose role marks them for characterization, in the registry's
    order, and the solver ids are their ids."""
    # --- act --------------------------
    solver_configs = _FACTORY.solver_configs

    # --- assert -----------------------
    assert solver_configs == tuple(
        config for config in SolverConfigRegistry.configs() if config.role.is_used_for_problem_characterization
    )
    assert solver_configs
    assert _FACTORY.solver_ids == tuple(config.solver_id for config in solver_configs)


@pytest.mark.usefixtures("patched_solver_ids")
def test_the_names_hold_1_geomean_per_config_9_gpq_levels_and_1_name_per_property():
    """For 2 configs, the names are the 2 geomeans in their order, the gpq levels 10 to 90, then 1 per snuffled
    property; `SNUFFLED_PROPERTIES` holds every root and function property of snuffled."""
    # --- act --------------------------
    feature_names = _FACTORY.feature_names

    # --- assert -----------------------
    assert feature_names == (
        "solvers_geomean_regula_falsi",
        "solvers_geomean_bisection",
        *(f"solvers_gpq_{level}" for level in range(10, 100, 10)),
        *(f"snuffled_{prop.value}" for prop in SNUFFLED_PROPERTIES),
    )
    assert set(SNUFFLED_PROPERTIES) == {*RootProperty, *FunctionProperty}


@pytest.mark.usefixtures("patched_solver_ids")
@pytest.mark.parametrize(
    "names_property, start, stop, source",
    [
        ("geomean_feature_names", 0, 2, _SOLVER_IDS),
        ("gpq_feature_names", 2, _N_SOLVERS_FEATURES, SOLVERS_GPQ_LEVELS),
        ("snuffled_feature_names", _N_SOLVERS_FEATURES, None, SNUFFLED_PROPERTIES),
    ],
)
def test_each_names_property_returns_its_slice_of_the_feature_names(names_property, start, stop, source):
    """The geomean, gpq and snuffled feature names are each a slice of the feature names, with 1 name per config, gpq
    level or snuffled property."""
    # --- act --------------------------
    names = getattr(_FACTORY, names_property)

    # --- assert -----------------------
    assert names == _FACTORY.feature_names[start:stop]
    assert len(names) == len(source)


@pytest.mark.usefixtures("patched_solver_ids")
def test_the_raw_features_are_geomeans_gpqs_over_all_solves_and_property_means():
    """The raw features are the geometric mean of each config's column, the gpq at each level over all solves
    together, and the mean of each property, all in natural units."""
    # --- arrange ----------------------
    n_fevals_eff = np.array([[2.0, 8.0], [8.0, 32.0]])
    snuffled_property_values = np.vstack([np.zeros(len(SNUFFLED_PROPERTIES)), np.ones(len(SNUFFLED_PROPERTIES))])

    # --- act --------------------------
    raw_features = _FACTORY.compute_raw_feature_row(
        n_fevals_eff=n_fevals_eff, snuffled_property_values=snuffled_property_values
    )

    # --- assert -----------------------
    expected_gpqs = [gpq([2.0, 8.0, 8.0, 32.0], level) for level in SOLVERS_GPQ_LEVELS]
    np.testing.assert_allclose(raw_features, [4.0, 16.0, *expected_gpqs, *[0.5] * len(SNUFFLED_PROPERTIES)])
    assert raw_features[2 + SOLVERS_GPQ_LEVELS.index(0.5)] == pytest.approx(8.0)


@pytest.mark.usefixtures("patched_solver_ids")
@pytest.mark.parametrize(
    "n_configs, n_properties, message",
    [(3, len(SNUFFLED_PROPERTIES), "per config"), (2, len(SNUFFLED_PROPERTIES) - 1, "per property")],
)
def test_the_raw_features_refuse_arrays_with_the_wrong_columns(n_configs: int, n_properties: int, message: str):
    """An array with a column too many or too few is refused."""
    # --- act / assert -----------------
    with pytest.raises(ValueError, match=message):
        _FACTORY.compute_raw_feature_row(
            n_fevals_eff=np.full((4, n_configs), 2.0), snuffled_property_values=np.zeros((2, n_properties))
        )


def test_the_gpq_levels_hold_the_edis_level():
    """The scaled features take the EDI from the raw gpq at `EDI_GPQ_LEVEL`, so the gpq levels hold that level."""
    # --- act / assert -----------------
    assert EDI_GPQ_LEVEL in SOLVERS_GPQ_LEVELS


def test_each_sub_block_belongs_to_its_block():
    """The 3 solver sub-blocks belong to the solvers block, and the 2 sub-blocks of properties to the snuffled block."""
    # --- act / assert -----------------
    assert {sub_block: sub_block.block for sub_block in FeatureSubBlock} == {
        FeatureSubBlock.EDI: FeatureBlock.SOLVERS,
        FeatureSubBlock.GEOMEAN_RATIOS: FeatureBlock.SOLVERS,
        FeatureSubBlock.GPQ_RATIOS: FeatureBlock.SOLVERS,
        FeatureSubBlock.ROOT_PROPERTIES: FeatureBlock.SNUFFLED,
        FeatureSubBlock.FUNCTION_PROPERTIES: FeatureBlock.SNUFFLED,
    }


def test_only_the_geomean_ratios_have_equal_feature_weights():
    """Only the geomean ratios scale each feature on its own, so that each core solver config weighs the same."""
    # --- act / assert -----------------
    assert {sub_block: sub_block.has_equal_feature_weights for sub_block in FeatureSubBlock} == {
        FeatureSubBlock.EDI: False,
        FeatureSubBlock.GEOMEAN_RATIOS: True,
        FeatureSubBlock.GPQ_RATIOS: False,
        FeatureSubBlock.ROOT_PROPERTIES: False,
        FeatureSubBlock.FUNCTION_PROPERTIES: False,
    }


@pytest.mark.usefixtures("patched_solver_ids")
def test_the_sub_block_slices_cover_the_scaled_columns_in_the_order_of_the_sub_blocks():
    """For 2 configs, the scaled matrix holds 1 EDI column, 2 geomean ratios, 8 gpq ratios, and 1 column per root and
    function property, in the order of `FeatureSubBlock`."""
    # --- act --------------------------
    sub_block_slices = _FACTORY.sub_block_slices

    # --- assert -----------------------
    n_root_properties = len(RootProperty)
    assert sub_block_slices == {
        FeatureSubBlock.EDI: slice(0, 1),
        FeatureSubBlock.GEOMEAN_RATIOS: slice(1, 3),
        FeatureSubBlock.GPQ_RATIOS: slice(3, 11),
        FeatureSubBlock.ROOT_PROPERTIES: slice(11, 11 + n_root_properties),
        FeatureSubBlock.FUNCTION_PROPERTIES: slice(11 + n_root_properties, 11 + len(SNUFFLED_PROPERTIES)),
    }


@pytest.mark.usefixtures("patched_solver_ids")
def test_each_geomean_ratio_is_scaled_by_its_spread_and_every_other_feature_by_1():
    """Each geomean ratio's scale is the mean pairwise L1 distance of the log of its ratio to the EDI; every other
    feature, the EDI's column from the gpq at the EDI's level included, has a scale of 1.0."""
    # --- arrange ----------------------
    raw_feature_matrix = _raw_feature_matrix(5)
    raw_values = raw_feature_matrix.values
    log_edis = np.log(raw_values[:, 2 + SOLVERS_GPQ_LEVELS.index(EDI_GPQ_LEVEL)])

    # --- act --------------------------
    scale_per_feature = _FACTORY.fit_sub_block_scales(raw_feature_matrix).scale_per_feature

    # --- assert -----------------------
    assert scale_per_feature.keys() == set(_FACTORY.feature_names)
    for idx, feature_name in enumerate(_FACTORY.geomean_feature_names):
        assert scale_per_feature[feature_name] == pytest.approx(
            gini_mean_difference(np.log(raw_values[:, idx]) - log_edis)
        )
    other_feature_names = set(_FACTORY.feature_names) - set(_FACTORY.geomean_feature_names)
    assert {scale_per_feature[name] for name in other_feature_names} == {1.0}


@pytest.mark.usefixtures("patched_solver_ids")
def test_each_sub_blocks_scale_is_its_mean_pairwise_l1_distance_after_its_feature_scales():
    """The solver sub-blocks' scales are computed on the log of the EDI, the logs of the geomeans' ratios to the EDI
    divided by their features' scales, and the logs of the gpqs' ratios to the EDI; the snuffled sub-blocks' on the raw
    properties. The geomean ratios' scale therefore equals their number of features."""
    # --- arrange ----------------------
    raw_feature_matrix = _raw_feature_matrix(5)
    raw_values = raw_feature_matrix.values
    log_edis = np.log(raw_values[:, [2 + SOLVERS_GPQ_LEVELS.index(EDI_GPQ_LEVEL)]])
    other_gpq_columns = [2 + idx for idx, level in enumerate(SOLVERS_GPQ_LEVELS) if level != EDI_GPQ_LEVEL]
    n_root_properties = len(RootProperty)

    # --- act --------------------------
    sub_block_scales = _FACTORY.fit_sub_block_scales(raw_feature_matrix)

    # --- assert -----------------------
    geomean_ratios = np.log(raw_values[:, :2]) - log_edis
    expected_values = {
        FeatureSubBlock.EDI: log_edis,
        FeatureSubBlock.GEOMEAN_RATIOS: geomean_ratios / [gini_mean_difference(column) for column in geomean_ratios.T],
        FeatureSubBlock.GPQ_RATIOS: np.log(raw_values[:, other_gpq_columns]) - log_edis,
        FeatureSubBlock.ROOT_PROPERTIES: raw_values[:, _N_SOLVERS_FEATURES : _N_SOLVERS_FEATURES + n_root_properties],
        FeatureSubBlock.FUNCTION_PROPERTIES: raw_values[:, _N_SOLVERS_FEATURES + n_root_properties :],
    }
    assert sub_block_scales.scale_per_sub_block.keys() == expected_values.keys()
    for sub_block, values in expected_values.items():
        assert sub_block_scales.scale_per_sub_block[sub_block] == pytest.approx(mean_pairwise_l1(values))
    assert sub_block_scales.scale_per_sub_block[FeatureSubBlock.GEOMEAN_RATIOS] == pytest.approx(2.0)


def test_each_sub_blocks_divisor_is_its_scale_times_the_number_of_sub_blocks_of_its_block():
    """The solvers block has 3 sub-blocks and the snuffled block 2, so the divisors are the scales times 3 and 2."""
    # --- arrange ----------------------
    sub_block_scales = FeatureSubBlockScales(
        scale_per_feature={},
        scale_per_sub_block={sub_block: float(idx + 1) for idx, sub_block in enumerate(FeatureSubBlock)},
    )

    # --- act --------------------------
    divisor_per_sub_block = sub_block_scales.divisor_per_sub_block

    # --- assert -----------------------
    assert divisor_per_sub_block == {
        FeatureSubBlock.EDI: 3.0,
        FeatureSubBlock.GEOMEAN_RATIOS: 6.0,
        FeatureSubBlock.GPQ_RATIOS: 9.0,
        FeatureSubBlock.ROOT_PROPERTIES: 8.0,
        FeatureSubBlock.FUNCTION_PROPERTIES: 10.0,
    }


def test_fewer_than_2_candidates_have_no_scales():
    """One candidate has no pair, so `fit_sub_block_scales` returns `None`."""
    # --- act / assert -----------------
    assert _FACTORY.fit_sub_block_scales(_raw_feature_matrix(1)) is None


@pytest.mark.usefixtures("patched_solver_ids")
def test_the_scaled_matrix_gives_each_sub_block_an_equal_share_of_its_block():
    """The scaled matrix keeps the ids and leaves the raw features unmodified. Over the candidates that the scales were
    fitted on, each solver sub-block has a mean pairwise L1 distance of 1/3 and each snuffled sub-block 1/2, so each
    block has 1, and each of the 2 geomean ratios has 1/6; the EDI's column is the log of the EDI, divided by its
    divisor."""
    # --- arrange ----------------------
    raw_feature_matrix = _raw_feature_matrix(5)
    raw_values = raw_feature_matrix.values.copy()
    sub_block_scales = _FACTORY.fit_sub_block_scales(raw_feature_matrix)
    sub_block_slices = _FACTORY.sub_block_slices

    # --- act --------------------------
    scaled_feature_matrix = _FACTORY.build_scaled_matrix(raw_feature_matrix, sub_block_scales)

    # --- assert -----------------------
    assert scaled_feature_matrix.problem_ids == raw_feature_matrix.problem_ids
    np.testing.assert_array_equal(raw_feature_matrix.values, raw_values)
    scaled_values = scaled_feature_matrix.values
    assert scaled_values.shape == raw_values.shape
    for sub_block, sub_block_slice in sub_block_slices.items():
        expected = 1 / 3 if sub_block.block == FeatureBlock.SOLVERS else 1 / 2
        assert mean_pairwise_l1(scaled_values[:, sub_block_slice]) == pytest.approx(expected)
    for column in scaled_values[:, sub_block_slices[FeatureSubBlock.GEOMEAN_RATIOS]].T:
        assert gini_mean_difference(column) == pytest.approx(1 / 6)
    np.testing.assert_allclose(
        scaled_values[:, sub_block_slices[FeatureSubBlock.EDI]][:, 0]
        * sub_block_scales.divisor_per_sub_block[FeatureSubBlock.EDI],
        np.log(raw_values[:, 2 + SOLVERS_GPQ_LEVELS.index(EDI_GPQ_LEVEL)]),
    )


@pytest.mark.usefixtures("patched_solver_ids")
def test_the_scaled_matrix_refuses_feature_scales_of_other_features():
    """Feature scales whose features differ from the matrix's, as when they were fitted with another core solver
    config, raise a `ValueError`."""
    # --- arrange ----------------------
    raw_feature_matrix = _raw_feature_matrix(5)
    sub_block_scales = _FACTORY.fit_sub_block_scales(raw_feature_matrix)
    scale_per_feature = dict(sub_block_scales.scale_per_feature)
    scale_per_feature["solvers_geomean_illinois"] = scale_per_feature.pop("solvers_geomean_bisection")
    other_sub_block_scales = replace(sub_block_scales, scale_per_feature=scale_per_feature)

    # --- act / assert -----------------
    with pytest.raises(ValueError, match="solvers_geomean_illinois"):
        _FACTORY.build_scaled_matrix(raw_feature_matrix, other_sub_block_scales)
