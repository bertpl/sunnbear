"""The split power raises the 2 sides of a root to different powers."""

import numba

from sunnbear._core.utils.floats import TINY_LINEAR_TERM_SLOPE


# The formulas' `parametrized_fun` calls this function, so numba compiles it, and it stays a module-level function.
@numba.njit
def split_power(g: float, q_pos: float, q_neg: float) -> float:
    """Return ``g^(1 + q_pos)`` for a positive `g` and ``-abs(g)^(1 + q_neg)`` otherwise, plus a tiny linear term.

    The linear term is ``TINY_LINEAR_TERM_SLOPE*g``.

    The linear term keeps the result from being exactly 0 next to the root ``g = 0``, where a large power underflows to
    0 in float64. Bisection stops early where a midpoint lands on an exact 0, so without the term a candidate with a
    large power would fail the benchmark suite inclusion conditions, as `SignedPower1` explains for the same term.
    """
    if g > 0.0:
        return g ** (1.0 + q_pos) + TINY_LINEAR_TERM_SLOPE * g
    else:
        return -((-g) ** (1.0 + q_neg)) + TINY_LINEAR_TERM_SLOPE * g
