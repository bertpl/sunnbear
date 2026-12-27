"""This module holds the test for a parameter at which a confluent hypergeometric function takes a special form."""

import math

import numba

from sunnbear._core.utils.double_double import DoubleDouble


@numba.njit
def is_nonpositive_integer(value: DoubleDouble) -> bool:
    """Return whether `value` is exactly 0, -1, -2, ...: there, ``1/Gamma`` is 0, and a series in `value` ends."""
    return value.lo == 0.0 and value.hi <= 0.0 and value.hi == math.floor(value.hi)
