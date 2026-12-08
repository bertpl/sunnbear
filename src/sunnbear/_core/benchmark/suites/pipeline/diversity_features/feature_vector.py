"""`FeatureBlock` names the blocks of a candidate's feature vector, and the constants here set their contents.

A candidate's feature vector has 1 block per `FeatureBlock`:

- the solvers block, from the solves of the core solver configs: 1 geometric mean of `n_fevals_eff` per config,
  and the geometric pseudo-quantile (`gpq`) of all the candidate's solves together at each of `SOLVERS_GPQ_LEVELS`;
- the snuffled block, from snuffled's analyses: the mean of each of `SNUFFLED_PROPERTIES` over the analyses.
"""

from enum import StrEnum

from snuffled import FunctionProperty, RootProperty

# A level of `SOLVERS_GPQ_LEVELS` is the quantile level `q` that `gpq` receives, between 0 and 1;
# `DiversityFeatureFactory.gpq_feature_names` names each level's feature by `round(100 * level)`, so the levels must
# differ in their first 2 decimals.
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
