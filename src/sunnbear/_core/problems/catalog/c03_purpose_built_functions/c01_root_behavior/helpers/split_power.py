"""The split power raises the 2 sides of a root to different powers."""

import numba

from sunnbear._core.utils.floats import TINY_LINEAR_TERM_SLOPE

# This LaTeX shows `split_power`. A presentation that uses it defines ``\tmp{g}``, the argument `g`, and its formula
# names the 2 departures ``q_pos`` and ``q_neg``.
SPLIT_POWER_LATEX = (
    r"\begin{cases} "
    r"\tmp{g}^{1 + \param{q_pos}} & \text{if } \tmp{g} > 0 \\ "
    r"-|\tmp{g}|^{1 + \param{q_neg}} & \text{otherwise} "
    r"\end{cases} + 2^{-918} \, \tmp{g}"
)


# The formulas' `parametrized_fun` calls this function, so numba compiles it, and it stays a module-level function.
@numba.njit
def split_power(g: float, q_pos: float, q_neg: float) -> float:
    """Return ``g^(1 + q_pos)`` for a positive `g` and ``-abs(g)^(1 + q_neg)`` otherwise, plus a tiny linear term.

    The linear term ``TINY_LINEAR_TERM_SLOPE*g`` keeps the result from being exactly 0 next to the root ``g = 0``,
    where a large power underflows to 0 in float64.

    Bisection stops early where a midpoint lands on an exact 0, so without the term a candidate with a large power
    would fail the benchmark suite inclusion conditions, as `SignedPower1` explains for the same term.
    """
    if g > 0.0:
        return g ** (1.0 + q_pos) + TINY_LINEAR_TERM_SLOPE * g
    else:
        return -((-g) ** (1.0 + q_neg)) + TINY_LINEAR_TERM_SLOPE * g
