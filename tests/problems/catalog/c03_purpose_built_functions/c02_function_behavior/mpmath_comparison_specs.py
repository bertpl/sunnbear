"""This module holds the data for comparing the functions with noise and with ripples, the line times exponential, and
the line times stepped exponential with mpmath."""

import functools
import math

import mpmath

from sunnbear._core.utils.math_functions import log_scale_smooth_noise
from tests.problems.helpers.mpmath_comparison import (
    MpmathComparisonSpec,
    x_values_close_to_root_at_fraction_of_width,
    x_values_from_bounds_to_root,
)


def log_scale_smooth_noise_formula_in_mpmath(expression, x, c, w, s):
    """Return the value of `expression` at ``u = x - c``, ``w`` and the noise.

    The noise comes from `log_scale_smooth_noise`, whose own tests compare it with mpmath. Noise computed by mpmath
    would differ from the formula's noise at a large ``s``, because the formula rounds the noise's argument to a
    float64.
    """
    u = x - c
    with mpmath.workdps(50):
        return expression(mpmath.mpf(u), mpmath.mpf(w), mpmath.mpf(log_scale_smooth_noise(u, s)))


def line_with_ripples_in_mpmath(x, c, w, s):
    """Return ``(x - c)*exp(w*sin(s*x))``, with ``s*x`` rounded to a float64, which moves the sine's phase at a large
    ``s``."""
    with mpmath.workdps(50):
        return (mpmath.mpf(x) - mpmath.mpf(c)) * mpmath.exp(mpmath.mpf(w) * mpmath.sin(s * x))


def line_times_exponential_in_mpmath(x, c, s):
    """Return ``(x - c)*exp(s*x)``."""
    with mpmath.workdps(50):
        return (mpmath.mpf(x) - mpmath.mpf(c)) * mpmath.exp(mpmath.mpf(s) * mpmath.mpf(x))


def line_times_stepped_exponential_in_mpmath(x, c, n, s):
    """Return ``(x - c)*exp(s*k/n)``, with the step ``k = floor(n*x + 1/2)`` computed in float64.

    Next to a jump, float64 can round ``n*x + 1/2`` onto the next step. The formula then uses that next step, so this
    function has to use it too.
    """
    k = math.floor(n * x + 0.5)
    with mpmath.workdps(50):
        return (mpmath.mpf(x) - mpmath.mpf(c)) * mpmath.exp(mpmath.mpf(s) * k / mpmath.mpf(n))


_X_VALUES_OF_NOISE_AND_RIPPLES = (-1.0, -0.3, 0.1, 0.7, 1.0)
_x_values_of_line_times_exponential = x_values_from_bounds_to_root(
    lambda _problem, c: c, x_values_close_to_root=x_values_close_to_root_at_fraction_of_width(1e-9)
)

MPMATH_COMPARISON_SPECS = tuple(
    MpmathComparisonSpec(
        formula_number=formula_number,
        mpmath_function=mpmath_function,
        x_values_at_each_c=x_values_at_each_c,
    )
    for formula_number, mpmath_function, x_values_at_each_c in (
        ((3, 2, 1, 4), line_times_exponential_in_mpmath, _x_values_of_line_times_exponential),
        (
            (3, 2, 2, 3),
            functools.partial(log_scale_smooth_noise_formula_in_mpmath, lambda u, w, noise: u + w * noise),
            _X_VALUES_OF_NOISE_AND_RIPPLES,
        ),
        (
            (3, 2, 2, 4),
            functools.partial(log_scale_smooth_noise_formula_in_mpmath, lambda u, w, noise: u * mpmath.exp(w * noise)),
            _X_VALUES_OF_NOISE_AND_RIPPLES,
        ),
        (
            (3, 2, 2, 5),
            functools.partial(
                log_scale_smooth_noise_formula_in_mpmath,
                lambda u, w, noise: mpmath.sign(u) * abs(u) ** mpmath.exp(w * noise),
            ),
            _X_VALUES_OF_NOISE_AND_RIPPLES,
        ),
        ((3, 2, 4, 1), line_with_ripples_in_mpmath, _X_VALUES_OF_NOISE_AND_RIPPLES),
        ((3, 2, 7, 1), line_times_stepped_exponential_in_mpmath, _x_values_of_line_times_exponential),
    )
)
