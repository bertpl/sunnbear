"""This module holds the data for comparing the gamma function and its related functions with mpmath."""

import math

import mpmath

from sunnbear._core.problems.catalog.c02_standard_function_families.c07_special_functions import (
    c02_gamma_function_and_related_functions as gamma_category,
)
from tests.problems.helpers.mpmath_comparison import (
    MpmathComparisonSpec,
    x_values_at_fractions_from_a_to_b,
    x_values_close_to_root_at_fraction_of_width,
    x_values_from_bounds_to_root,
)
from tests.problems.helpers.shifted_or_stretched_position import (
    mpmath_position_shifted_or_stretched_about_upper_bound,
    mpmath_shifted_or_stretched_position,
)
from tests.utils.double_double.helpers import to_mpmath
from tests.utils.math_functions.special_functions.gamma.mpmath_hadamards_gamma_function import (
    mpmath_hadamards_gamma_function,
)

EXTREMUM_LOCATIONS = gamma_category.extremum_locations_and_pole_offset.EXTREMUM_LOCATIONS
POLE_OFFSET = to_mpmath(gamma_category.extremum_locations_and_pole_offset.POLE_OFFSET)


# ==================================================================================================
#  Gamma function
# ==================================================================================================
def root_of_gamma_function_at_c_0(n, d):
    """Return the root at ``c = 0``, at a distance ``d`` from the extremum with index ``n``."""
    return EXTREMUM_LOCATIONS[int(n)] + d


def gamma_function_in_mpmath(x, c, n, d, _width):
    """Return ``Gamma(x - c) - Gamma(r)``, with ``r`` the root at ``c = 0``."""
    with mpmath.workdps(60):
        return mpmath.gamma(mpmath.mpf(x) - c) - mpmath.gamma(mpmath.mpf(root_of_gamma_function_at_c_0(n, d)))


def abs_tolerance_of_gamma_function(problem, _x, _c, _expected):
    """Return 1e-22 times ``|Gamma(r)|``, with ``r`` the root at ``c = 0``: the error bound of
    `gamma_function_difference`.

    One bound of the interval is an extremum of ``Gamma``. This tolerance matters only at that bound, and only where the
    root lies close to it.
    """
    n, d, _ = problem.id.param_values
    with mpmath.workdps(60):
        return 1e-22 * abs(float(mpmath.gamma(mpmath.mpf(root_of_gamma_function_at_c_0(n, d)))))


# ==================================================================================================
#  Stirling's approximation
# ==================================================================================================
def mpmath_stirlings_approximation(y):
    """Return ``sqrt(2*pi*y)*(y/e)^y``."""
    return mpmath.sqrt(2 * mpmath.pi * y) * (y / mpmath.e) ** y


def stirlings_approximation_in_mpmath(x, c, r, _b):
    """Return ``S(y) - S(r)``, with ``y`` the shifted or stretched ``x``."""
    with mpmath.workdps(60):
        y = mpmath_shifted_or_stretched_position(x, c, r, math.inf)
        return mpmath_stirlings_approximation(y) - mpmath_stirlings_approximation(mpmath.mpf(r))


# ==================================================================================================
#  Functions related to the gamma function
# ==================================================================================================
def digamma_function_in_mpmath(x, c, *_):
    """Return ``psi(x - c)``, with ``x - c`` rounded to a float64 and the poles moved right, as in the formula."""
    with mpmath.workdps(80):
        return mpmath.digamma(mpmath.mpf(x - c) - POLE_OFFSET)


def log_gamma_function_in_mpmath(x, c, n, _m, d, _width):
    """Return ``ln|Gamma(y)| - ln|Gamma(r)|``, with ``r`` the root at ``c = 0``.

    ``y`` is ``x``, stretched about the pole at ``-n`` for ``c > 0``, and about the pole at ``1 - n`` for ``c < 0``. For
    ``n = 0``, there is no pole at ``1 - n``, so a negative ``c`` shifts ``x``.
    """
    r = EXTREMUM_LOCATIONS[int(n)] + d
    if n == 0.0:
        upper_end = math.inf
    else:
        upper_end = 1.0
    with mpmath.workdps(80):
        y = mpmath_shifted_or_stretched_position(x + n, c, r + n, upper_end) - n
        return mpmath.re(mpmath.loggamma(y - POLE_OFFSET)) - mpmath.re(mpmath.loggamma(r - POLE_OFFSET))


def barnes_g_function_in_mpmath(x, c, *_):
    """Return ``G(x - c)``."""
    with mpmath.workdps(80):
        return mpmath.barnesg(mpmath.mpf(x) - c)


def reciprocal_gamma_function_in_mpmath(x, c, d, *_):
    """Return ``1/Gamma(x - c) - d``."""
    with mpmath.workdps(80):
        return mpmath.rgamma(mpmath.mpf(x) - c) - d


def hadamards_gamma_function_in_mpmath(x, c, r, _a, b):
    """Return ``H(y) - H(r)``, with ``y`` the value ``x - c`` for ``c >= 0``, and ``x`` stretched about ``b`` for
    ``c < 0``."""
    with mpmath.workdps(80):
        y = mpmath_position_shifted_or_stretched_about_upper_bound(x, c, r, b)
        return mpmath_hadamards_gamma_function(y) - mpmath_hadamards_gamma_function(mpmath.mpf(r))


def polygamma_function_in_mpmath(x, c, n, m, r, _d, _b):
    """Return ``psi^(n)(y) - psi^(n)(r)``, with ``y`` the value ``x`` stretched about 0 if both ``c`` and ``r``
    are negative, and about the pole at ``-m`` otherwise."""
    with mpmath.workdps(80):
        x, c, r = mpmath.mpf(x), mpmath.mpf(c), mpmath.mpf(r)
        if c < 0 and r < 0:
            pole = 0
        else:
            pole = -int(m)
        y = pole + (x - pole) * (r - pole) / (r + c - pole)
        order = int(n)
        return mpmath.psi(order, y - POLE_OFFSET) - mpmath.psi(order, r - POLE_OFFSET)


# ==================================================================================================
#  Specs
# ==================================================================================================
MPMATH_COMPARISON_SPECS = (
    MpmathComparisonSpec(
        formula_number=(2, 7, 2, 1),
        mpmath_function=gamma_function_in_mpmath,
        c_values=(0.0,),
        x_values_at_each_c=x_values_from_bounds_to_root(
            lambda problem, _c: root_of_gamma_function_at_c_0(*problem.id.param_values[:2]),
            x_values_close_to_root=x_values_close_to_root_at_fraction_of_width(1e-6),
        ),
        rel_tolerance=1e-12,
        abs_tolerance=abs_tolerance_of_gamma_function,
    ),
    MpmathComparisonSpec(
        formula_number=(2, 7, 2, 2),
        mpmath_function=stirlings_approximation_in_mpmath,
        c_values=(0.0, 2.0**-22, -(2.0**-22)),
        x_values_at_each_c=x_values_from_bounds_to_root(
            lambda problem, c: problem.id.param_values[0] + c,
            x_values_close_to_root=lambda _problem, root: (root * (1.0 - 1e-9), root * (1.0 + 1e-9)),
        ),
        rel_tolerance=1e-12,
        abs_tolerance=1e-12,
    ),
    *(
        MpmathComparisonSpec(
            formula_number=formula_number,
            mpmath_function=mpmath_function,
            c_values=(0.0, 2.0**-22, -(2.0**-22)),
            x_values_at_each_c=x_values_at_fractions_from_a_to_b(0.0, 1e-9, 0.003, 0.21, 0.5, 0.77, 0.999, 1.0),
            rel_tolerance=1e-11,
        )
        for formula_number, mpmath_function in (
            ((2, 7, 2, 3), digamma_function_in_mpmath),
            ((2, 7, 2, 4), log_gamma_function_in_mpmath),
            ((2, 7, 2, 5), barnes_g_function_in_mpmath),
            ((2, 7, 2, 6), reciprocal_gamma_function_in_mpmath),
            ((2, 7, 2, 7), hadamards_gamma_function_in_mpmath),
            ((2, 7, 2, 8), polygamma_function_in_mpmath),
        )
    ),
)
