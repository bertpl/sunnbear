"""`DiversityFeatureFactory` computes the candidates' diversity features, from 1 candidate's row to a set's matrix.

The class docstring defines the features and their raw form.
"""

from collections import Counter
from collections.abc import Mapping
from dataclasses import dataclass

import numpy as np
from snuffled import RootProperty

from sunnbear._core.solvers import bracketing  # noqa: F401 - importing the shipped solvers registers their configs
from sunnbear._core.solvers.core import SolverConfig, SolverConfigRegistry
from sunnbear._core.stats import gini_mean_difference, gpq, mean_pairwise_l1

from .edi import EDI_GPQ_LEVEL
from .feature_matrix import FeatureMatrix
from .feature_vector import SNUFFLED_PROPERTIES, SOLVERS_GPQ_LEVELS, FeatureBlock, FeatureSubBlock


# ==================================================================================================
#  DiversityFeatureFactory
# ==================================================================================================
class DiversityFeatureFactory:
    """A `DiversityFeatureFactory` computes the candidates' diversity features, and defines what they are.

    A candidate's raw features form 1 block per `FeatureBlock`, in the order of `FeatureBlock`:

    - the solvers block, from the candidate's solves with each config of `solver_ids`:
      - per config, in the order of `solver_ids`: the geometric mean of `n_fevals_eff` over the candidate's solves;
      - per level of `SOLVERS_GPQ_LEVELS`: the geometric pseudo-quantile (`gpq`) of `n_fevals_eff` over the
        candidate's solves of all configs together; the gpq at `EDI_GPQ_LEVEL` is the candidate's EDI;
    - the snuffled block, from snuffled's analyses: the mean of each property of `SNUFFLED_PROPERTIES`.

    A raw feature is a feature in natural units, untransformed: the solvers block holds evaluation counts in
    [2, max_fevals], and the snuffled block holds mean property scores in [0, 1]. The factory computes the features in 3
    steps:

    - `compute_raw_feature_row` computes 1 candidate's raw features, in the worker that solves and analyzes it, so that
      the solves need not be kept;
    - `fit_sub_block_scales` computes the scale of each feature and of each `FeatureSubBlock` over a set of candidates;
    - `build_scaled_matrix` builds the input matrix of max-div.

    The scaled matrix has 1 group of columns per `FeatureSubBlock`, at the positions that `sub_block_slices` gives:

    - the solver features become the log of the EDI and the logs of their ratios to the EDI, so that the EDI, which
      all of a candidate's evaluation counts rise and fall with, does not dominate the differences between the solvers;
    - the snuffled properties stay as they are;
    - each column is divided by its feature's scale in `FeatureSubBlockScales.scale_per_feature`, which is 1.0 except
      in a sub-block with `FeatureSubBlock.has_equal_feature_weights`;
    - each sub-block is then divided by its divisor in `FeatureSubBlockScales.divisor_per_sub_block`. Over the
      candidates that the scales were fitted on, each block then has a mean pairwise L1 distance of 1, and the
      sub-blocks of a block add equal parts to it.

    Within a sub-block, the features keep their natural units: they all have the same unit, either a log ratio of
    evaluation counts or a property score, so a difference of 1 means the same in each of them.

    The exception is a sub-block whose `FeatureSubBlock.has_equal_feature_weights` is true: each of its features is
    scaled on its own, so that each adds an equal part to the sub-block's mean pairwise L1 distance.

    The factory holds no state, so a worker task can carry it.
    """

    @property
    def solver_configs(self) -> tuple[SolverConfig, ...]:
        """Return the solver configs that characterize a candidate, in the order of the solvers block.

        They are the registered configs whose role marks them for characterizing test problems, in the order of
        `SolverConfigRegistry.configs`.
        """
        return tuple(
            config for config in SolverConfigRegistry.configs() if config.role.is_used_for_problem_characterization
        )

    @property
    def solver_ids(self) -> tuple[str, ...]:
        """Return the ids of `solver_configs`, in their order.

        A test that needs fewer or other configs patches this property.
        """
        return tuple(config.solver_id for config in self.solver_configs)

    @property
    def geomean_feature_names(self) -> tuple[str, ...]:
        """Return the names of the features that hold the configs' geometric means of ``n_fevals_eff``, in order."""
        return tuple(f"{FeatureBlock.SOLVERS}_geomean_{solver_id}" for solver_id in self.solver_ids)

    @property
    def gpq_feature_names(self) -> tuple[str, ...]:
        """Return the names of the gpq features, in the order of `SOLVERS_GPQ_LEVELS`."""
        return tuple(f"{FeatureBlock.SOLVERS}_gpq_{round(100 * level):02d}" for level in SOLVERS_GPQ_LEVELS)

    @property
    def snuffled_feature_names(self) -> tuple[str, ...]:
        """Return the feature name of each property of `SNUFFLED_PROPERTIES`, in that order."""
        return tuple(f"{FeatureBlock.SNUFFLED}_{prop.value}" for prop in SNUFFLED_PROPERTIES)

    @property
    def feature_names(self) -> tuple[str, ...]:
        """Return the names of the raw features, in their order, each starting with its `FeatureBlock` value."""
        return (*self.geomean_feature_names, *self.gpq_feature_names, *self.snuffled_feature_names)

    @property
    def sub_block_slices(self) -> Mapping[FeatureSubBlock, slice]:
        """Return the columns of each `FeatureSubBlock` in the scaled matrix, in the order of the enum's members."""
        slices = {}
        start = 0
        for sub_block, feature_names in self._feature_names_per_sub_block.items():
            slices[sub_block] = slice(start, start + len(feature_names))
            start += len(feature_names)
        return slices

    # --------------------------------------------------------------------------
    #  Per candidate
    # --------------------------------------------------------------------------
    def compute_raw_feature_row(self, *, n_fevals_eff: np.ndarray, snuffled_property_values: np.ndarray) -> np.ndarray:
        """Return 1 candidate's raw features, in the order of `feature_names`.

        Args:
            n_fevals_eff: The `n_fevals_eff` of the candidate's solves, 1 row per Monte Carlo sample and 1 column per
                config, in the order of `solver_ids`; the solves use `DEFAULT_N_BISECTION_FEVALS`, and an incorrect
                solve counts as its budget.
            snuffled_property_values: The properties of the candidate's snuffled analyses, 1 row per analysis and 1
                column per property, in the order of `SNUFFLED_PROPERTIES`.

        Raises:
            ValueError: If either array is not 2-dimensional, or its number of columns differs from the number of
                configs or properties.
        """
        if n_fevals_eff.ndim != 2 or n_fevals_eff.shape[1] != len(self.solver_ids):
            raise ValueError(f"Expected 1 column of n_fevals_eff per config, got shape {n_fevals_eff.shape}.")
        elif snuffled_property_values.ndim != 2 or snuffled_property_values.shape[1] != len(SNUFFLED_PROPERTIES):
            raise ValueError(
                f"Expected 1 column of snuffled values per property, got shape {snuffled_property_values.shape}."
            )
        else:
            return np.array(
                [
                    *np.exp(np.log(n_fevals_eff).mean(axis=0)),
                    *(gpq(n_fevals_eff.ravel(), level) for level in SOLVERS_GPQ_LEVELS),
                    *snuffled_property_values.mean(axis=0),
                ]
            )

    # --------------------------------------------------------------------------
    #  Over a set of candidates
    # --------------------------------------------------------------------------
    def fit_sub_block_scales(self, raw_feature_matrix: FeatureMatrix) -> "FeatureSubBlockScales | None":
        """Return the feature and sub-block scales over `raw_feature_matrix`; ``None`` if it has under 2 candidates.

        The scales are fitted in 2 steps, in the order in which `build_scaled_matrix` divides by them:

        - a feature's scale is its mean pairwise L1 distance if its sub-block has `has_equal_feature_weights`, and 1.0
          otherwise;
        - a sub-block's scale is its mean pairwise L1 distance, computed on the sub-block's columns of the scaled matrix
          after they are divided by their features' scales, and before they are divided by the sub-block's divisor.

        A sub-block whose values are the same for all the candidates gets a scale of 0, and so does a feature of a
        sub-block with `has_equal_feature_weights` whose values are the same for all the candidates;
        `build_scaled_matrix` cannot divide by a scale of 0.
        """
        if len(raw_feature_matrix.problem_ids) < 2:
            return None
        else:
            values = self._compute_sub_block_values_before_division(raw_feature_matrix.values)
            scale_per_feature = {}
            for sub_block, sub_block_slice in self.sub_block_slices.items():
                feature_names = self._feature_names_per_sub_block[sub_block]
                for feature_name, column in zip(feature_names, values[:, sub_block_slice].T, strict=True):
                    if sub_block.has_equal_feature_weights:
                        scale_per_feature[feature_name] = gini_mean_difference(column)
                    else:
                        scale_per_feature[feature_name] = 1.0
            values = self._divide_by_feature_scales(values, scale_per_feature)
            return FeatureSubBlockScales(
                scale_per_feature=scale_per_feature,
                scale_per_sub_block={
                    sub_block: mean_pairwise_l1(values[:, sub_block_slice])
                    for sub_block, sub_block_slice in self.sub_block_slices.items()
                },
            )

    def build_scaled_matrix(
        self, raw_feature_matrix: FeatureMatrix, sub_block_scales: "FeatureSubBlockScales"
    ) -> FeatureMatrix:
        """Return the scaled matrix of the candidates of `raw_feature_matrix`, for max-div.

        Each sub-block's columns hold the values that `FeatureSubBlock` describes, each divided by its feature's scale
        in `sub_block_scales.scale_per_feature`, then by the sub-block's divisor in
        `sub_block_scales.divisor_per_sub_block`. The columns are those of `sub_block_slices`. A feature or sub-block
        with a scale of 0 gives infinite or NaN values.

        Raises:
            ValueError: If the features of `sub_block_scales.scale_per_feature` differ from the scaled matrix's, as when
                the scales were fitted with other core solver configs.
        """
        values = self._compute_sub_block_values_before_division(raw_feature_matrix.values)
        values = self._divide_by_feature_scales(values, sub_block_scales.scale_per_feature)
        divisor_per_sub_block = sub_block_scales.divisor_per_sub_block
        for sub_block, sub_block_slice in self.sub_block_slices.items():
            values[:, sub_block_slice] /= divisor_per_sub_block[sub_block]
        return FeatureMatrix(problem_ids=raw_feature_matrix.problem_ids, values=values)

    def geomean_columns(self, raw_feature_matrix: FeatureMatrix) -> np.ndarray:
        """Return the geomean features of `raw_feature_matrix`, 1 column per config in the order of `solver_ids`."""
        column_idxs = [self.feature_names.index(name) for name in self.geomean_feature_names]
        return raw_feature_matrix.values[:, column_idxs]

    # --------------------------------------------------------------------------
    #  Helpers
    # --------------------------------------------------------------------------
    @property
    def _feature_names_per_sub_block(self) -> Mapping[FeatureSubBlock, tuple[str, ...]]:
        """Return, per sub-block, the raw feature name of each of its columns in the scaled matrix, in column order.

        The sub-blocks are in the order of the enum's members. The EDI's column comes from the gpq at `EDI_GPQ_LEVEL`,
        which equals the EDI.
        """
        gpq_feature_name_per_level = dict(zip(SOLVERS_GPQ_LEVELS, self.gpq_feature_names, strict=True))
        feature_names_per_sub_block = {
            FeatureSubBlock.EDI: (gpq_feature_name_per_level[EDI_GPQ_LEVEL],),
            FeatureSubBlock.GEOMEAN_RATIOS: self.geomean_feature_names,
            FeatureSubBlock.GPQ_RATIOS: tuple(
                name for level, name in gpq_feature_name_per_level.items() if level != EDI_GPQ_LEVEL
            ),
            FeatureSubBlock.ROOT_PROPERTIES: self.snuffled_feature_names[: len(RootProperty)],
            FeatureSubBlock.FUNCTION_PROPERTIES: self.snuffled_feature_names[len(RootProperty) :],
        }
        return {sub_block: feature_names_per_sub_block[sub_block] for sub_block in FeatureSubBlock}

    def _divide_by_feature_scales(self, values: np.ndarray, scale_per_feature: Mapping[str, float]) -> np.ndarray:
        """Return the scaled matrix's `values` with each column divided by its feature's scale in `scale_per_feature`.

        Raises:
            ValueError: If the features of `scale_per_feature` differ from the scaled matrix's.
        """
        column_feature_names = [name for names in self._feature_names_per_sub_block.values() for name in names]
        if set(scale_per_feature) != set(column_feature_names):
            raise ValueError(
                f"The feature scales hold the features {sorted(scale_per_feature)}, but the scaled matrix has the "
                f"features {sorted(column_feature_names)}."
            )
        else:
            return values / np.array([scale_per_feature[name] for name in column_feature_names])

    def _compute_sub_block_values_before_division(self, raw_values: np.ndarray) -> np.ndarray:
        """Return the values of the scaled matrix's columns before they are divided by any scale.

        The EDI's column is the log of the raw gpq at `EDI_GPQ_LEVEL`; that gpq equals the EDI. The solver sub-blocks
        use the natural log: another base would only multiply a sub-block's values by a constant, which dividing by the
        sub-block's scale cancels.
        """
        n_configs = len(self.solver_ids)
        gpq_values = raw_values[:, n_configs : n_configs + len(SOLVERS_GPQ_LEVELS)]
        log_edis = np.log(gpq_values[:, [SOLVERS_GPQ_LEVELS.index(EDI_GPQ_LEVEL)]])
        other_gpq_columns = [idx for idx, level in enumerate(SOLVERS_GPQ_LEVELS) if level != EDI_GPQ_LEVEL]
        snuffled_values = raw_values[:, n_configs + len(SOLVERS_GPQ_LEVELS) :]
        values_per_sub_block = {
            FeatureSubBlock.EDI: log_edis,
            FeatureSubBlock.GEOMEAN_RATIOS: np.log(raw_values[:, :n_configs]) - log_edis,
            FeatureSubBlock.GPQ_RATIOS: np.log(gpq_values[:, other_gpq_columns]) - log_edis,
            FeatureSubBlock.ROOT_PROPERTIES: snuffled_values[:, : len(RootProperty)],
            FeatureSubBlock.FUNCTION_PROPERTIES: snuffled_values[:, len(RootProperty) :],
        }
        return np.hstack([values_per_sub_block[sub_block] for sub_block in FeatureSubBlock])


# ==================================================================================================
#  FeatureSubBlockScales
# ==================================================================================================
@dataclass(frozen=True)
class FeatureSubBlockScales:
    """A `FeatureSubBlockScales` holds the scale of each feature and of each `FeatureSubBlock` over a set of candidates.

    `DiversityFeatureFactory.fit_sub_block_scales` computes both.

    Attributes:
        scale_per_feature: Each feature's scale, keyed by the name of the raw feature of its column in the scaled
            matrix. A scale of 1.0 means that the feature is not scaled on its own, not that its spread is 1.
        scale_per_sub_block: Each sub-block's mean pairwise L1 distance, computed after its columns are divided by
            `scale_per_feature`. For a sub-block whose features are scaled on their own, this scale therefore equals
            the number of its features, up to rounding, and is not the spread of its values.
    """

    scale_per_feature: Mapping[str, float]
    scale_per_sub_block: Mapping[FeatureSubBlock, float]

    @property
    def divisor_per_sub_block(self) -> Mapping[FeatureSubBlock, float]:
        """Return each sub-block's divisor in `DiversityFeatureFactory.build_scaled_matrix`.

        Each scale is multiplied by the number of sub-blocks of its block, so that over the candidates that the scales
        were fitted on, each block has a mean pairwise L1 distance of 1, shared equally by its sub-blocks.
        """
        n_sub_blocks_per_block = Counter(sub_block.block for sub_block in FeatureSubBlock)
        return {
            sub_block: scale * n_sub_blocks_per_block[sub_block.block]
            for sub_block, scale in self.scale_per_sub_block.items()
        }
