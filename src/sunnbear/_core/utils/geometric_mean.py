"""This module computes the geometric mean of a sequence of values."""

from collections.abc import Sequence

import numpy as np


def compute_geometric_mean(values: Sequence[float]) -> float:
    """Return the geometric mean of the non-empty `values`, which is 0 when any of them is 0 or negative."""
    if min(values) <= 0.0:
        return 0.0
    else:
        return float(np.exp(np.mean(np.log(values))))
