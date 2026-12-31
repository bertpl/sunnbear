"""This module holds the data for comparing the functions with noise and with ripples with mpmath."""

import functools

import mpmath

from sunnbear._core.utils.math_functions import log_scale_smooth_noise
from tests.problems.helpers.mpmath_comparison import MpmathComparisonSpec


def log_scale_smooth_noise_formula_in_mpmath(expression, x, c, w, s):
    """Return the value of `expression` at ``u = x - c``, ``w`` and the noise.

    The noise comes from `log_scale_smooth_noise`, whose own tests compare it with mpmath: noise computed by mpmath
    would differ by the rounding of the noise's argument at a large ``s``.
    """
    u = x - c
    with mpmath.workdps(50):
        return expression(mpmath.mpf(u), mpmath.mpf(w), mpmath.mpf(log_scale_smooth_noise(u, s)))


def line_with_ripples_in_mpmath(x, c, w, s):
    """Return ``(x - c)*exp(w*sin(s*x))``, with ``s*x`` rounded to a float64, which moves the sine's phase at a large
    ``s``."""
    with mpmath.workdps(50):
        return (mpmath.mpf(x) - mpmath.mpf(c)) * mpmath.exp(mpmath.mpf(w) * mpmath.sin(s * x))


MPMATH_COMPARISON_SPECS = tuple(
    MpmathComparisonSpec(
        formula_number=formula_number,
        mpmath_function=mpmath_function,
        c_values=(0.0, 0.25, -0.25),
        x_values_at_each_c=(-1.0, -0.3, 0.1, 0.7, 1.0),
        rel_tolerance=1e-12,
        takes_every_test_problem=True,
    )
    for formula_number, mpmath_function in (
        # This formula adds the noise.
        ((3, 2, 2, 3), functools.partial(log_scale_smooth_noise_formula_in_mpmath, lambda u, w, noise: u + w * noise)),
        # This formula multiplies by the exponential of the noise.
        (
            (3, 2, 2, 4),
            functools.partial(log_scale_smooth_noise_formula_in_mpmath, lambda u, w, noise: u * mpmath.exp(w * noise)),
        ),
        # This formula has the noise in the power.
        (
            (3, 2, 2, 5),
            functools.partial(
                log_scale_smooth_noise_formula_in_mpmath,
                lambda u, w, noise: mpmath.sign(u) * abs(u) ** mpmath.exp(w * noise),
            ),
        ),
        ((3, 2, 4, 1), line_with_ripples_in_mpmath),
    )
)
