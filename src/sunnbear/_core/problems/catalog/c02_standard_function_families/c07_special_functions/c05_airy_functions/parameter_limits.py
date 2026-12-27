"""This module holds the limits of the parameters that several formulas of the category share."""

import math

# The largest number of roots on the waves: the lower bound is then at about -4.7e6. That is far right of -1e10, below
# which the functions are NaN, because the floats no longer resolve the waves.
HIGHEST_N_ROOTS = 2.0**31
# At this x, Ai' is about -5e-149, and Bi' and Hi are about 3e148 and 3e147. Some solvers square the function's values,
# and further right, the squares would soon underflow or overflow.
HIGHEST_X = 64.0


def is_valid_n_roots(n: float) -> bool:
    """Return whether ``n`` is a number of roots on the waves: an integer from 0 to `HIGHEST_N_ROOTS`."""
    return 0.0 <= n <= HIGHEST_N_ROOTS and n == math.floor(n)
