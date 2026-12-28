"""This module holds the limit on how far the interval of a test problem may lie from 0, relative to its width.

The limit is on the bound-to-width ratio ``max(abs(a), abs(b)) / (b - a)``. Candidate validation rejects a candidate
whose ratio exceeds `MAX_VALID_INTERVAL_BOUND_TO_WIDTH_RATIO`.

Rounding a bound to float64, as bisection does when a midpoint becomes a new bound, changes the interval's width by up
to about ``eps * max(abs(a), abs(b))``, with ``eps`` the float64 machine epsilon; relative to the width, that change is
about ``eps`` times the bound-to-width ratio.

Bisection's evaluation count changes by 1 wherever ``(b - a) / (2*xtol)`` crosses a power of 2, so for an ``xtol`` at
which that quotient is close to a power of 2, the change in width can shift the count by 1.

`compute_xtol_range` keeps ``xtol`` away from those values by a margin that grows with the bound-to-width ratio, so a
larger ratio narrows the benchmark's sampled range of ``xtol`` values; the limit keeps that margin small.

`MAX_VALID_INTERVAL_BOUND_TO_WIDTH_RATIO` is stricter than the largest bound-to-width ratio that `compute_xtol_range`
accepts for users' own functions at the default `n_bisection_fevals`; `max_benchmarkable_bound_to_width_ratio_for`
returns that ratio.
"""

# In a test problem of the benchmark suites, the larger ``|bound|`` of the interval is at most this many times the
# interval's width.
#
# A formula applies the limit itself where a range of its parameters would exceed it.
MAX_VALID_INTERVAL_BOUND_TO_WIDTH_RATIO = 100.0


def exceeds_max_valid_interval_bound_to_width_ratio(a: float, b: float) -> bool:
    """Return whether the bound-to-width ratio of ``[a, b]`` exceeds `MAX_VALID_INTERVAL_BOUND_TO_WIDTH_RATIO`.

    The result is also True where ``b <= a``, unless both are 0.
    """
    # multiplying by the width, not dividing by it, also handles a width of 0
    return max(abs(a), abs(b)) > MAX_VALID_INTERVAL_BOUND_TO_WIDTH_RATIO * (b - a)
