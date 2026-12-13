"""The linearity check rejects a candidate whose function is a straight line in float64.

On a straight line, a solver's first interpolation step lands within ``xtol`` of the root at every ``xtol`` of the
benchmark, so no solver can tell f from a line.

The empirical difficulty index (EDI) of a test problem whose f is a straight line then depends on float64 details, such
as whether f is exactly 0 where the first interpolation step lands, not on the function's shape.

The check compares f with the line through ``(a, f(a, c))`` and ``(b, f(b, c))`` at 1 x-value and 1 value of ``c`` per
tuple of the largest Monte Carlo tuple set that sunnbear ships. Each tuple is a pair ``(u, v)``:

- ``v`` maps onto ``c`` as in a benchmark run, so the check sees the values of ``c`` that the bisection count check
  sees;
- ``u`` maps onto ``x = a + u*(b - a)``. The tuple set avoids multiples of 1/1024, so no x-value lies on a dyadic
  fraction of the interval, where float64 computes many functions without rounding.

A candidate is a straight line when, at every tuple, f deviates from the line through its values at ``a`` and ``b`` by
less than `MAX_RELATIVE_DEVIATION_COUNTED_AS_LINEAR` times ``abs(f(b, c) - f(a, c))``. The check rejects such a candidate
with the reason ``function_linear``.
"""

from sunnbear._core.benchmark.mc_tuples import MCTuplesSize, load_mc_tuples
from sunnbear._core.benchmark.protocol import DEFAULT_N_BISECTION_FEVALS, MCSolveSettings
from sunnbear._core.problems.core import TestProblem

# A deviation of f from the line, divided by ``abs(f(b, c) - f(a, c))`` and multiplied by ``b - a``, is about the
# distance from a solver's first interpolation step to the root.
#
# The smallest ``xtol`` of a solve is about ``(b - a) * 2^(1 - DEFAULT_N_BISECTION_FEVALS)``, so when that distance lies
# below half of the smallest ``xtol``, the step lands within ``xtol`` of the root at every ``xtol``, with a factor 2 to
# spare.
MAX_RELATIVE_DEVIATION_COUNTED_AS_LINEAR = 2.0**-DEFAULT_N_BISECTION_FEVALS


def is_straight_line(problem: TestProblem) -> bool:
    """Return whether f of the calibrated test problem is a straight line at every tuple of the largest tuple set.

    The check evaluates f 3 times per tuple, at ``a``, at ``b`` and at the tuple's x-value, and stops at the first tuple
    at which f deviates from the line. A NaN value of f counts as a deviation.

    The candidate must have passed the bound-to-width ratio check: that check keeps the rounding of each x-value to a
    float far below `MAX_RELATIVE_DEVIATION_COUNTED_AS_LINEAR` times the interval's width.
    """
    mc_tuples = load_mc_tuples(max(MCTuplesSize))
    cs = MCSolveSettings.map_v_onto_c_range(mc_tuples.v, problem.c_range)
    a, b = problem.a, problem.b
    for u, c in zip(mc_tuples.u, cs, strict=True):
        f = problem.build_x_fun(float(c))
        f_a, f_b = f(a), f(b)
        # the line's value is taken at ``u`` itself, while f is evaluated at ``a + u*(b - a)`` rounded to a float, which
        # lies at most a few ulps of the larger bound from the exact x-value
        line_value = f_a + float(u) * (f_b - f_a)
        deviation = abs(f(a + float(u) * (b - a)) - line_value)
        if not deviation < MAX_RELATIVE_DEVIATION_COUNTED_AS_LINEAR * abs(f_b - f_a):
            return False
    return True
