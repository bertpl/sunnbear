"""The linearity check rejects a candidate whose function is a straight line in float64 for too many values of ``c``.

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

f counts as linear at a value of ``c`` when it deviates from the line through its values at ``a`` and ``b`` by less than
`MAX_RELATIVE_DEVIATION_COUNTED_AS_LINEAR` times ``abs(f(b, c) - f(a, c))``.

The check rejects a candidate whose f counts as linear for more than `MAX_SHARE_OF_C_VALUES_WITH_LINEAR_F` of the
values of ``c``, with the reason ``function_linear``.

A benchmark solve maps a tuple's ``v`` onto ``c`` in the same way, so the share of the values of ``c`` at which f counts
as linear is also the share of the candidate's solves at a value of ``c`` where f counts as linear. Those solves are its
cheapest.

`MAX_SHARE_OF_C_VALUES_WITH_LINEAR_F` equals the lowest level in `SOLVERS_GPQ_LEVELS`, the quantile levels at which the
diversity features take the geometric pseudo-quantile of the solves' evaluation counts:

- below that share, the solves where f counts as linear all lie below the lowest quantile, so no feature takes its value
  from them;
- above it, the lowest quantile falls among those solves, so float64 details decide at least 1 feature.
"""

from collections.abc import Callable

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

# A candidate whose f counts as linear for a larger share of the values of ``c`` is rejected. The value equals the
# lowest quantile level of the diversity features, as the module docstring explains.
#
# The value is a literal, not imported from the features' module, so that a change to the quantile levels cannot
# silently change which candidates are valid; a test asserts that the literal equals that level.
MAX_SHARE_OF_C_VALUES_WITH_LINEAR_F = 0.1


def exceeds_max_share_of_c_values_with_linear_f(problem: TestProblem) -> bool:
    """Return whether f of the calibrated test problem counts as linear for too many values of ``c``.

    The values of ``c`` are those of the largest tuple set, and the largest share allowed is
    `MAX_SHARE_OF_C_VALUES_WITH_LINEAR_F`.

    The check evaluates f 3 times per value of ``c``, at ``a``, at ``b`` and at the tuple's x-value. A NaN value of f
    counts as a deviation.

    The check stops once f deviates from the line at so many values of ``c`` that the share of values of ``c`` at which
    f counts as linear can no longer exceed `MAX_SHARE_OF_C_VALUES_WITH_LINEAR_F`.

    The candidate must have passed the bound-to-width ratio check: that check keeps the rounding of each x-value to a
    float far below `MAX_RELATIVE_DEVIATION_COUNTED_AS_LINEAR` times the interval's width.
    """
    mc_tuples = load_mc_tuples(max(MCTuplesSize))
    cs = MCSolveSettings.map_v_onto_c_range(mc_tuples.v, problem.c_range)
    n_c_values = len(cs)
    n_c_values_with_nonlinear_f = 0
    for u, c in zip(mc_tuples.u, cs, strict=True):
        if not _is_linear_at(problem.build_x_fun(float(c)), problem.a, problem.b, u=float(u)):
            n_c_values_with_nonlinear_f += 1
            if n_c_values - n_c_values_with_nonlinear_f <= MAX_SHARE_OF_C_VALUES_WITH_LINEAR_F * n_c_values:
                return False
    # the loop runs to its end only when f counts as linear for more than `MAX_SHARE_OF_C_VALUES_WITH_LINEAR_F` of the
    # values of ``c``
    return True


# ==================================================================================================
#  Helpers
# ==================================================================================================
def _is_linear_at(f: Callable[[float], float], a: float, b: float, *, u: float) -> bool:
    """Return whether f counts as linear at the x-value ``a + u*(b - a)``.

    f counts as linear there when it deviates from the line through ``(a, f(a))`` and ``(b, f(b))`` by less than
    `MAX_RELATIVE_DEVIATION_COUNTED_AS_LINEAR` times ``abs(f(b) - f(a))``.
    """
    f_a, f_b = f(a), f(b)
    # the line's value is taken at ``u`` itself, while f is evaluated at ``a + u*(b - a)`` rounded to a float, which
    # lies at most a few ulps of the larger bound from the exact x-value
    line_value = f_a + u * (f_b - f_a)
    deviation = abs(f(a + u * (b - a)) - line_value)
    return deviation < MAX_RELATIVE_DEVIATION_COUNTED_AS_LINEAR * abs(f_b - f_a)
