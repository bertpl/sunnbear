"""`compute_edi` computes a candidate's empirical difficulty index (EDI) from its solves.

A candidate's EDI is the geometric pseudo-quantile (`gpq`) at `EDI_GPQ_LEVEL` of the `n_fevals_eff` of all its solves
with the core solver configs, each incorrect solve counting as `max_fevals`, the evaluation budget of a solve. At level
0.5, the gpq is the geometric mean.

`EDI_GPQ_LEVEL` must be 1 of `SOLVERS_GPQ_LEVELS`, because the scaled feature vector takes the EDI from the raw
feature at that level.
"""

import numpy as np

from sunnbear._core.stats import gpq

EDI_GPQ_LEVEL = 0.5


def compute_edi(n_fevals_eff: np.ndarray) -> float:
    """Return the EDI of a candidate whose solves spent `n_fevals_eff`, an array of any shape over all its solves.

    `n_fevals_eff` must count each incorrect solve as `max_fevals`, the evaluation budget of a solve.
    """
    return gpq(n_fevals_eff.ravel(), EDI_GPQ_LEVEL)
