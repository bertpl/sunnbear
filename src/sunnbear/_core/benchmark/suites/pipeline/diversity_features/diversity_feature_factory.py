"""`DiversityFeatureFactory` computes the candidates' diversity features, from 1 candidate's row to a set's matrix.

The class docstring defines the features and their raw form.
"""

from collections import Counter
from collections.abc import Mapping
from dataclasses import dataclass

import numpy as np
from snuffled import FunctionProperty, RootProperty

from sunnbear._core.solvers import bracketing  # noqa: F401 - importing the shipped solvers registers their configs
from sunnbear._core.solvers.core import SolverConfig, SolverConfigRegistry
from sunnbear._core.stats import gpq, mean_pairwise_l1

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
    - `fit_sub_block_scales` computes the scale of each `FeatureSubBlock` over a set of candidates;
    - `build_scaled_matrix` builds the input matrix of max-div.

    The scaled matrix has 1 group of columns per `FeatureSubBlock`, at the positions that `sub_block_slices` gives:

    - the solver features become the log of the EDI and the logs of their ratios to the EDI, so that the EDI, which
      all of a candidate's evaluation counts rise and fall with, does not dominate the differences between the solvers;
    - the snuffled properties stay as they are;
    - each sub-block is then divided by its divisor in `FeatureSubBlockScales.divisor_per_sub_block`. Over the
      candidates that the scales were fitted on, each block then has a mean pairwise L1 distance of 1, and the
      sub-blocks of a block add equal parts to it.

    Within a sub-block, no feature is scaled on its own: the features of a sub-block all have the same unit, either a
    log ratio of evaluation counts or a property score, so a difference of 1 means the same in each of its features.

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
        n_columns_per_sub_block = {
            FeatureSubBlock.EDI: 1,
            FeatureSubBlock.GEOMEAN_RATIOS: len(self.solver_ids),
            FeatureSubBlock.GPQ_RATIOS: len(SOLVERS_GPQ_LEVELS) - 1,
            FeatureSubBlock.ROOT_PROPERTIES: len(RootProperty),
            FeatureSubBlock.FUNCTION_PROPERTIES: len(FunctionProperty),
        }
        slices = {}
        start = 0
        for sub_block in FeatureSubBlock:
            slices[sub_block] = slice(start, start + n_columns_per_sub_block[sub_block])
            start += n_columns_per_sub_block[sub_block]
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
        """Return each sub-block's scale over the candidates of `raw_feature_matrix`; ``None`` if they are fewer than 2.

        A sub-block's scale is its mean pairwise L1 distance, computed on the sub-block's columns of the scaled matrix
        before those columns are divided by the sub-block's divisor. A sub-block whose values are the same for all the
        candidates gets a scale of 0, which `build_scaled_matrix` cannot divide by.
        """
        if len(raw_feature_matrix.problem_ids) < 2:
            return None
        else:
            values = self._compute_sub_block_values_before_division(raw_feature_matrix.values)
            return FeatureSubBlockScales(
                scale_per_sub_block={
                    sub_block: mean_pairwise_l1(values[:, sub_block_slice])
                    for sub_block, sub_block_slice in self.sub_block_slices.items()
                }
            )

    def build_scaled_matrix(
        self, raw_feature_matrix: FeatureMatrix, sub_block_scales: "FeatureSubBlockScales"
    ) -> FeatureMatrix:
        """Return the scaled matrix of the candidates of `raw_feature_matrix`, for max-div.

        Each sub-block's columns hold the values that `FeatureSubBlock` describes, divided by the sub-block's divisor in
        `sub_block_scales.divisor_per_sub_block`. The columns are those of `sub_block_slices`. The method does not check
        `sub_block_scales`: a sub-block with a scale of 0 gives infinite or NaN values.
        """
        values = self._compute_sub_block_values_before_division(raw_feature_matrix.values)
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
    def _compute_sub_block_values_before_division(self, raw_values: np.ndarray) -> np.ndarray:
        """Return the values of the scaled matrix's columns before each sub-block is divided by its divisor.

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
    """A `FeatureSubBlockScales` holds the scale of each `FeatureSubBlock` over a set of candidates.

    Attributes:
        scale_per_sub_block: Each sub-block's mean pairwise L1 distance, as
            `DiversityFeatureFactory.fit_sub_block_scales` computes it.
    """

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
