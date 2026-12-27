"""This module holds the limits of the parameters that several formulas of the category share.

It also holds the text of the condition on the number of roots, for the presentations of these formulas.
"""

import math

# `HIGHEST_N_ROOTS` is the largest number of roots on the waves. With this many roots, the interval's lower bound is at
# about -4.7e6. The functions are NaN only below -1e10, where the floats no longer resolve the waves.
HIGHEST_N_ROOTS = 2.0**31
# This is the presentation's text of the condition that `is_valid_n_roots` checks.
VALID_N_ROOTS_CONDITION = (
    r"$\param{n}$ is an integer from 0 to $2^{31}$, so that the interval lies far right of $-10^{10}$: further left, "
    r"neighboring floats lie too far apart to resolve the waves"
)
# At `HIGHEST_X_WITH_SQUARABLE_VALUES`, Ai' is about -5e-149, and Bi' and Hi are about 3e148 and 3e147. Some solvers
# square the function's values, and further right, the squares would soon underflow or overflow.
HIGHEST_X_WITH_SQUARABLE_VALUES = 64.0
# The parameter conditions of the formulas of Ai and Bi keep the interval above `LOWEST_BOUND_OF_AI_AND_BI_FORMULAS`,
# and the root at or below `HIGHEST_ROOT_OF_AI_AND_BI_FORMULAS`; both limits lie a little beyond the recipes' values.
LOWEST_BOUND_OF_AI_AND_BI_FORMULAS = -11.5
HIGHEST_ROOT_OF_AI_AND_BI_FORMULAS = 8.0


def is_valid_n_roots(n: float) -> bool:
    """Return whether ``n`` is a number of roots on the waves: an integer from 0 to `HIGHEST_N_ROOTS`."""
    return 0.0 <= n <= HIGHEST_N_ROOTS and n == math.floor(n)
