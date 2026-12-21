"""`FeatureBlock` and `FeatureSubBlock` name the parts of a feature vector; this module's constants set their contents.

A candidate's raw feature vector has 1 block per `FeatureBlock`:

- the solvers block, from the solves of the core solver configs: 1 geometric mean of `n_fevals_eff` per config,
  and the geometric pseudo-quantile (`gpq`) of all the candidate's solves together at each of `SOLVERS_GPQ_LEVELS`;
- the snuffled block, from snuffled's analyses: the mean of each of `SNUFFLED_PROPERTIES` over the analyses.

The scaled feature vector, which suite selection compares, splits each block into the sub-blocks of `FeatureSubBlock`,
each scaled so that the sub-blocks of a block add equal parts to the block's mean pairwise L1 distance;
`DiversityFeatureFactory` computes the sub-blocks' values.
"""

from enum import StrEnum

from snuffled import FunctionProperty, RootProperty

# A level of `SOLVERS_GPQ_LEVELS` is the quantile level `q` that `gpq` receives, between 0 and 1;
# `DiversityFeatureFactory.gpq_feature_names` names each level's feature by `round(100 * level)`, so the levels must
# differ in their first 2 decimals. The levels must hold `EDI_GPQ_LEVEL`, because the scaled feature vector takes the
# EDI from the raw feature at that level.
SOLVERS_GPQ_LEVELS = (0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9)
# `SNUFFLED_PROPERTIES` lists snuffled's root and function properties in the order in which an analysis extracts
# them: the root properties first, because the function properties reuse the samples of f that the root properties
# take.
SNUFFLED_PROPERTIES = (*RootProperty, *FunctionProperty)


# ==================================================================================================
#  FeatureBlock
# ==================================================================================================
class FeatureBlock(StrEnum):
    """A `FeatureBlock` names a block of a feature vector after its source."""

    SOLVERS = "solvers"
    SNUFFLED = "snuffled"


# ==================================================================================================
#  FeatureSubBlock
# ==================================================================================================
class FeatureSubBlock(StrEnum):
    """A `FeatureSubBlock` names a group of features of the scaled feature vector.

    In the scaled feature vector, the sub-blocks of a block add equal parts to the block's mean pairwise L1 distance.

    The members are in the order of their columns in the scaled feature vector:

    - `EDI`: the log of the candidate's empirical difficulty index (EDI), the gpq at `EDI_GPQ_LEVEL`;
    - `GEOMEAN_RATIOS`: per core solver config, the log of the ratio of its geometric mean of `n_fevals_eff` to the
      EDI;
    - `GPQ_RATIOS`: per level of `SOLVERS_GPQ_LEVELS` other than `EDI_GPQ_LEVEL`, the log of the ratio of the gpq to the
      EDI;
    - `ROOT_PROPERTIES` and `FUNCTION_PROPERTIES`: snuffled's root and function properties, as they are.
    """

    EDI = "edi"
    GEOMEAN_RATIOS = "geomean_ratios"
    GPQ_RATIOS = "gpq_ratios"
    ROOT_PROPERTIES = "root_properties"
    FUNCTION_PROPERTIES = "function_properties"

    @property
    def block(self) -> FeatureBlock:
        """Return the `FeatureBlock` of the sub-block."""
        if self in (FeatureSubBlock.EDI, FeatureSubBlock.GEOMEAN_RATIOS, FeatureSubBlock.GPQ_RATIOS):
            return FeatureBlock.SOLVERS
        else:
            return FeatureBlock.SNUFFLED

    @property
    def has_equal_feature_weights(self) -> bool:
        """Return whether each feature of the sub-block is scaled on its own, so that its features weigh the same.

        Only the geomean ratios' features are scaled on their own, so that each core solver config weighs the same in
        suite selection's distances, whatever the spread of its evaluation counts.
        """
        return self == FeatureSubBlock.GEOMEAN_RATIOS
