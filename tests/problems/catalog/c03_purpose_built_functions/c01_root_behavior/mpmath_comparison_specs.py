"""This module holds the data for comparing functions that have an irregular root with mpmath."""

import math

import mpmath

from sunnbear._core.utils.math_functions import TINY_LINEAR_TERM_SLOPE
from tests.problems.helpers.mpmath_comparison import (
    MpmathComparisonSpec,
    x_values_close_to_root_at_fraction_of_width,
    x_values_from_bounds_to_root,
)


def fading_log_periodic_swings_in_mpmath(x, c, log_amplitude, beta, d):
    """Return ``u*exp(log_amplitude*cos(beta*ln(abs(u)))/(1 + (u/d)^2))`` with ``u = x - c``, and 0 at ``u = 0``."""
    with mpmath.workdps(50):
        u = mpmath.mpf(x) - mpmath.mpf(c)
        if u == 0:
            return mpmath.mpf(0)
        else:
            log_amplitude_at_u = mpmath.mpf(log_amplitude) / (1 + (u / mpmath.mpf(d)) ** 2)
            return u * mpmath.exp(log_amplitude_at_u * mpmath.cos(mpmath.mpf(beta) * mpmath.log(abs(u))))


def accelerating_swings_in_mpmath(x, c, w, d):
    """Return ``u*exp(w*cos(d/u))`` with ``u = x - c``, and 0 at ``u = 0``.

    ``u`` and ``d/u`` are computed in float64, as in the formula. Close to the root, ``d/u`` is so large that its
    rounding error shifts the phase of the cosine, so an exact quotient would give another value than the formula.
    """
    u = x - c
    if u == 0.0:
        return mpmath.mpf(0)
    else:
        with mpmath.workdps(50):
            return mpmath.mpf(u) * mpmath.exp(mpmath.mpf(w) * mpmath.cos(mpmath.mpf(d / u)))


def alternating_power_in_mpmath(x, c, p, q):
    """Return the signed power of ``u = x - c`` plus the linear term, and 0 at ``u = 0``.

    The power depends on the layer of distances to the root that holds ``u``, as `AlternatingPower` explains. The number
    of that layer is computed in float64. Next to a border between 2 layers, float64 can put ``u`` in the other layer.
    The formula then uses that layer's power, so this function has to use it too.
    """
    u = x - c
    if u == 0.0:
        return mpmath.mpf(0)
    is_layer_even = math.floor(math.log2(abs(u)) / math.log2(q)) % 2 == 0
    with mpmath.workdps(50):
        if is_layer_even:
            power = 1 / mpmath.mpf(p)
        else:
            power = mpmath.mpf(p)
        exact_u = mpmath.mpf(x) - mpmath.mpf(c)
        return mpmath.sign(exact_u) * abs(exact_u) ** power + mpmath.mpf(TINY_LINEAR_TERM_SLOPE) * exact_u


def line_with_notches_in_mpmath(x, c, n, eps, d):
    """Return ``u`` times the factors ``1 - (1 - eps)*(2*t_i/(1 + t_i^2))^2`` with ``t_i = 4^i*u/d`` and ``u = x - c``.

    The number of digits has to cover the cancellation in the middle of a notch, where ``eps`` can be 2^-200.
    """
    with mpmath.workdps(150):
        u = mpmath.mpf(x) - mpmath.mpf(c)
        value = u
        for i in range(int(n)):
            t = 4**i * u / mpmath.mpf(d)
            value *= 1 - (1 - mpmath.mpf(eps)) * (2 * t / (1 + t * t)) ** 2
        return value


_x_values_of_irregular_root = x_values_from_bounds_to_root(
    lambda _problem, c: c, x_values_close_to_root=x_values_close_to_root_at_fraction_of_width(1e-9)
)


def x_values_of_swings_and_notches(problem, c):
    """Return the x-values from the bounds to the root ``x = c``, and those at the distances ``d`` and ``d/4`` from it.

    ``d`` is the last parameter of the formulas with swings or notches. The swings or notches lie at about the distance
    ``d`` from the root, or closer to it.
    """
    d = problem.id.param_values[-1]
    return *_x_values_of_irregular_root(problem, c), c - d, c - 0.25 * d, c + 0.25 * d, c + d


MPMATH_COMPARISON_SPECS = tuple(
    MpmathComparisonSpec(
        formula_number=formula_number, mpmath_function=mpmath_function, x_values_at_each_c=x_values_at_each_c
    )
    for formula_number, mpmath_function, x_values_at_each_c in (
        ((3, 1, 6, 2), fading_log_periodic_swings_in_mpmath, x_values_of_swings_and_notches),
        ((3, 1, 6, 3), accelerating_swings_in_mpmath, x_values_of_swings_and_notches),
        ((3, 1, 6, 4), alternating_power_in_mpmath, _x_values_of_irregular_root),
        ((3, 1, 6, 5), line_with_notches_in_mpmath, x_values_of_swings_and_notches),
    )
)
