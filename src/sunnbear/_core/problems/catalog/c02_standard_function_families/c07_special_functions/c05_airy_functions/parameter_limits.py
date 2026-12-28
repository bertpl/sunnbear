"""This module holds the limits of the parameters that several formulas of the category share.

It also holds the parameter condition on the number of roots, which these formulas share.
"""

import math

from sunnbear._core.problems.core import ParamConditionsEnum

# `HIGHEST_N_ROOTS` is the largest number of roots on the waves. With this many roots, the interval's lower bound is at
# about -4.7e6. The functions are NaN only below -1e10, where the floats no longer resolve the waves.
HIGHEST_N_ROOTS = 2.0**31
# At `HIGHEST_X_WITH_SQUARABLE_VALUES`, Ai is about 6e-150, Ai' about -5e-149, Bi and Hi about 3e147, and Bi' about
# 3e148. Some solvers square the function's values, and further right, the squares would soon underflow or overflow.
HIGHEST_X_WITH_SQUARABLE_VALUES = 64.0
# `LOWEST_DISTANCE_FROM_EXTREMUM` is the smallest distance from the interval's lower bound to the root, if the function
# has an extremum at that bound. Closer to it, candidate validation finds no range of ``c`` that is wide enough.
LOWEST_DISTANCE_FROM_EXTREMUM = 2.0**-20


class AiryRootCountParamConditions(ParamConditionsEnum):
    """`AiryRootCountParamConditions` holds the condition on the number of roots, which `is_valid_n_roots` checks."""

    N_IS_INTEGER_IN_RANGE = (
        r"$\param{n}$ is an integer from 0 to $2^{31}$, so that the interval lies far right of $-10^{10}$: further "
        r"left, neighboring floats lie too far apart to resolve the waves"
    )


def is_valid_n_roots(n: float) -> bool:
    """Return whether ``n`` is a number of roots on the waves: an integer from 0 to `HIGHEST_N_ROOTS`."""
    return 0.0 <= n <= HIGHEST_N_ROOTS and n == math.floor(n)
