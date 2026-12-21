"""This package computes the candidates' diversity features and their empirical difficulty index (EDI).

The characterization stage computes these features. Suite selection compares candidates by these features in each
`SuiteSelector`'s objective, and by their EDIs through the EDI bins of the a-series and the b-series and the objective
of the pub-series. The package holds:

- `DiversityFeatureFactory` computes the features: 1 candidate's raw features, and the scaled matrix of a set of
  candidates;
- `FeatureBlock` names a block of a feature vector, and `FeatureSubBlock` a group of features of the scaled feature
  vector that holds an equal share of its block's distance, as each other sub-block of that block does;
- `FeatureSubBlockScales` holds the scale of each feature and of each `FeatureSubBlock` over a set of candidates;
- `FeatureMatrix` holds 1 feature vector per candidate, paired with the candidate's id;
- `compute_edi` computes a candidate's empirical difficulty index (EDI) from its solves;
- `CharacterizationSettings` sets how much work goes into each feature vector.
"""

from .characterization_settings import CharacterizationSettings
from .diversity_feature_factory import DiversityFeatureFactory, FeatureSubBlockScales
from .edi import EDI_GPQ_LEVEL, compute_edi
from .feature_matrix import FeatureMatrix
from .feature_vector import SNUFFLED_PROPERTIES, SOLVERS_GPQ_LEVELS, FeatureBlock, FeatureSubBlock
