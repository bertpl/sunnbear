import functools
import math

import mpmath
import numba
import pytest

from sunnbear._core.utils.math_functions import (
    beta_log_density,
    beta_log_density_derivative,
    beta_log_density_ratio,
    cauchy_cdf_difference,
    exponentially_modified_gaussian_cdf_difference,
    gamma_log_density_derivative,
    gamma_log_density_ratio,
    generalized_normal_cdf_difference,
    gumbel_cdf_difference,
    laplace_cdf_difference,
    logistic_cdf_difference,
    normal_cdf_difference,
    regularized_incomplete_beta,
    regularized_incomplete_beta_complement,
    regularized_incomplete_gamma,
    regularized_incomplete_gamma_complement,
    skew_normal_cdf_difference,
    students_t_cdf_difference,
)
from sunnbear._core.utils.math_functions.distributions.cdf_difference import SupportType, make_cdf_difference
from sunnbear._core.utils.math_functions.special_functions.incomplete_gamma import _power_exp_over_gamma
from tests.utils.math_functions.distributions.mpmath_cdf_differences import MPMATH_CDF_DIFFERENCES


# ==================================================================================================
#  The gamma and beta distributions, built by make_cdf_difference for these tests
# ==================================================================================================
@numba.njit
def _gamma_density(y, k):
    """Return the gamma density ``y^(k - 1)*exp(-y)/Gamma(k)``, with full precision also for a large shape ``k``.

    It divides `_power_exp_over_gamma`, ``y^k*exp(-y)/Gamma(k)``, by ``y``: for a large shape, ``y^k``, ``exp(-y)`` and
    ``Gamma(k)`` have large logarithms, and the plain formula, which adds them, loses about 1e-12 at a shape of 2000.
    """
    return _power_exp_over_gamma(k, y) / y


@numba.njit
def _gamma_cdf(y, k):
    """Return the gamma CDF at ``y``."""
    return regularized_incomplete_gamma(k, y)


@numba.njit
def _gamma_cdf_complement(y, k):
    """Return ``1 - F(y)`` of the gamma distribution."""
    return regularized_incomplete_gamma_complement(k, y)


@numba.njit
def _beta_density(y, distance_to_upper_end, alpha, beta):
    """Return the normalized beta density at ``y``."""
    log_beta_function = math.lgamma(alpha) + math.lgamma(beta) - math.lgamma(alpha + beta)
    return math.exp(beta_log_density(y, distance_to_upper_end, alpha, beta) - log_beta_function)


@numba.njit
def _beta_cdf(y, distance_to_upper_end, alpha, beta):
    """Return the beta CDF at ``y``; `distance_to_upper_end`, which a unit interval passes, is unused."""
    return regularized_incomplete_beta(alpha, beta, y)


@numba.njit
def _beta_cdf_complement(y, distance_to_upper_end, alpha, beta):
    """Return ``1 - F(y)`` of the beta distribution; `distance_to_upper_end` is unused, as in `_beta_cdf`."""
    return regularized_incomplete_beta_complement(alpha, beta, y)


_gamma_cdf_difference = make_cdf_difference(
    support_type=SupportType.POSITIVE_HALF_LINE,
    log_density_ratio=gamma_log_density_ratio,
    log_density_derivative=gamma_log_density_derivative,
    density=_gamma_density,
    cdf=_gamma_cdf,
    cdf_complement=_gamma_cdf_complement,
)
_beta_cdf_difference = make_cdf_difference(
    support_type=SupportType.UNIT_INTERVAL,
    log_density_ratio=beta_log_density_ratio,
    log_density_derivative=beta_log_density_derivative,
    density=_beta_density,
    cdf=_beta_cdf,
    cdf_complement=_beta_cdf_complement,
)


# ==================================================================================================
#  Each case's CDF difference and its value in mpmath
# ==================================================================================================
def _make_whole_line_difference(cdf_difference, *shape):
    """Return a CDF difference ``(u, r, *shape)`` of a distribution on the whole line in the ``(r, u)`` argument order
    of the cases."""
    return lambda r, u: cdf_difference(u, r, *shape)


def _make_mpmath_difference(prefix, *shape):
    """Return the mpmath CDF difference of `prefix` at the shape tuple `shape`, as ``(r, y) -> F(y) - F(r)``."""
    return lambda r, y: MPMATH_CDF_DIFFERENCES[prefix](r, y, *[mpmath.mpf(value) for value in shape])


def _whole_line_case(prefix, cdf_difference, shape, roots, tolerance):
    """Return a case of a distribution on the whole line, in the form of `_CASES`."""
    return (
        _make_whole_line_difference(cdf_difference, *shape),
        _make_mpmath_difference(prefix, *shape),
        roots,
        (-math.inf, math.inf),
        tolerance,
    )


def _normal_difference(r, u):
    """Return `normal_cdf_difference` in the ``(r, u)`` argument order of the cases."""
    return normal_cdf_difference(u, r)


def _make_gamma_difference(k):
    """Return the gamma CDF difference of shape `k` as ``(r, u) -> F(r + u) - F(r)``."""
    return lambda r, u: _gamma_cdf_difference(r + u, u, r, k)


def _make_beta_difference(alpha, beta):
    """Return the beta CDF difference as ``(r, u) -> F(r + u) - F(r)``."""
    return lambda r, u: _beta_cdf_difference(r + u, 1.0 - (r + u), u, r, alpha, beta)


# ==================================================================================================
#  Tests
# ==================================================================================================
# Each case is a tuple of:
# - a CDF difference ``(r, u) -> F(r + u) - F(r)``;
# - its value in mpmath ``(r, y) -> F(y) - F(r)``;
# - the values of ``r``;
# - the support's ends;
# - the relative tolerance.
# The cases reach the body of a peaked density, a far tail, and next to a pole at either end of a support. The
# distributions of category 2.11.1 other than the normal one each reach both sides of 0 and a far tail.
_CASES = {
    "normal": (
        _normal_difference,
        MPMATH_CDF_DIFFERENCES["normal"],
        [-8.0, -2.0, 0.0, 0.3, 4.0],
        (-math.inf, math.inf),
        1e-13,
    ),
    # in the normal's far tail, rounding the argument of erfc costs about r^2 eps in the tail difference
    "normal, far tail": (_normal_difference, MPMATH_CDF_DIFFERENCES["normal"], [-30.0], (-math.inf, math.inf), 1e-12),
    "Student's t, nu = 0.5": _whole_line_case(
        "students_t", students_t_cdf_difference, (0.5,), [-20.0, -1.0, 0.3, 5.0], 1e-12
    ),
    "Student's t, nu = 300": _whole_line_case("students_t", students_t_cdf_difference, (300.0,), [-8.0, 0.5], 1e-12),
    "Cauchy": _whole_line_case("cauchy", cauchy_cdf_difference, (), [-1000.0, -1.0, 0.2, 3.0], 1e-14),
    "logistic": _whole_line_case("logistic", logistic_cdf_difference, (), [-30.0, -1.0, 0.0, 2.0, 30.0], 1e-14),
    "Laplace": _whole_line_case("laplace", laplace_cdf_difference, (), [-20.0, -0.5, 0.0, 0.7], 1e-14),
    "Gumbel": _whole_line_case("gumbel", gumbel_cdf_difference, (), [-6.0, -1.0, 0.5, 30.0], 1e-12),
    "generalized normal, beta = 0.3, cusp at 0": _whole_line_case(
        "generalized_normal", generalized_normal_cdf_difference, (0.3,), [-5.0, -1e-3, 0.2], 1e-12
    ),
    "generalized normal, beta = 4": _whole_line_case(
        "generalized_normal", generalized_normal_cdf_difference, (4.0,), [-1.2, 0.5], 1e-12
    ),
    # next to the mode, |y|^beta underflows to 0 long before |y| does
    "generalized normal, beta = 256, flat top": _whole_line_case(
        "generalized_normal", generalized_normal_cdf_difference, (256.0,), [-1e-6, -0.5], 1e-12
    ),
    "skew normal, alpha = 5": _whole_line_case(
        "skew_normal", skew_normal_cdf_difference, (5.0,), [-0.8, -0.05, 1.0, 4.0], 1e-12
    ),
    "skew normal, alpha = 0.3": _whole_line_case("skew_normal", skew_normal_cdf_difference, (0.3,), [-6.0, 2.0], 1e-12),
    # a negative alpha mirrors the distribution: F(y, alpha) - F(r, alpha) = F(-r, -alpha) - F(-y, -alpha)
    "skew normal, alpha = -2": (
        _make_whole_line_difference(skew_normal_cdf_difference, -2.0),
        lambda r, y: MPMATH_CDF_DIFFERENCES["skew_normal"](-y, -r, 2),
        [-1.0, 1.5],
        (-math.inf, math.inf),
        1e-12,
    ),
    "EMG, lambda = 0.05": _whole_line_case(
        "exponentially_modified_gaussian",
        exponentially_modified_gaussian_cdf_difference,
        (0.05,),
        [-20.0, -2.0, 0.5, 30.0],
        1e-12,
    ),
    "EMG, lambda = 3": _whole_line_case(
        "exponentially_modified_gaussian",
        exponentially_modified_gaussian_cdf_difference,
        (3.0,),
        [-5.0, 1.0, 10.0],
        1e-12,
    ),
    "gamma, k = 2000": (
        _make_gamma_difference(2000.0),
        functools.partial(MPMATH_CDF_DIFFERENCES["gamma"], k=2000),
        [1950.0, 2000.5, 2080.0],
        (0.0, math.inf),
        1e-13,
    ),
    "gamma, k = 2, far tail": (
        _make_gamma_difference(2.0),
        functools.partial(MPMATH_CDF_DIFFERENCES["gamma"], k=2),
        [0.002, 40.0, 200.0],
        (0.0, math.inf),
        1e-13,
    ),
    "gamma, k = 0.01, pole at 0": (
        _make_gamma_difference(0.01),
        functools.partial(MPMATH_CDF_DIFFERENCES["gamma"], k=mpmath.mpf(0.01)),
        [1e-6, 1e-3, 0.1],
        (0.0, math.inf),
        1e-13,
    ),
    "beta, alpha = 0.05, pole at 0": (
        _make_beta_difference(0.05, 3.0),
        lambda r, y: mpmath.betainc(mpmath.mpf(0.05), 3, r, y, regularized=True),
        [1e-5, 1e-2, 0.2],
        (0.0, 1.0),
        1e-13,
    ),
    "beta, beta = 0.05, pole at 1": (
        _make_beta_difference(3.0, 0.05),
        lambda r, y: mpmath.betainc(3, mpmath.mpf(0.05), r, y, regularized=True),
        [0.8, 1.0 - 1e-2, 1.0 - 1e-5],
        (0.0, 1.0),
        1e-13,
    ),
}


def _offsets(r, lower_end, upper_end):
    """Return offsets ``u`` from `r`, from 1e-12 to about 3 times its scale on both sides, that stay inside the support.

    The scale is the distance from `r` to the nearer end of the support, or ``max(|r|, 1)`` on the whole line.
    """
    scale = min(r - lower_end, upper_end - r)
    if math.isinf(scale):
        scale = max(abs(r), 1.0)
    offsets = []
    for exponent in (-12, -6, -3, -1.5, -1, -0.5, 0, 0.5):
        for sign in (1.0, -1.0):
            y = r + sign * scale * 10.0**exponent
            if lower_end < y < upper_end:
                offsets.append(y - r)
    return offsets


@pytest.mark.parametrize(
    "case, r, u",
    [
        (case, r, u)
        for case, (_, _, roots, (lower_end, upper_end), _) in _CASES.items()
        for r in roots
        for u in _offsets(r, lower_end, upper_end)
    ],
)
def test_cdf_difference_agrees_with_mpmath(case, r, u):
    """Each CDF difference is within its tolerance of mpmath's value, relatively, from next to ``u = 0``, where
    subtracting the 2 values of the CDF in float64 would cancel every digit, to past the scale of the density."""
    # --- arrange ----------------------
    cdf_difference, mpmath_difference, _, _, tolerance = _CASES[case]
    with mpmath.workdps(60):
        expected = float(mpmath_difference(mpmath.mpf(r), mpmath.mpf(r) + mpmath.mpf(u)))

    # --- act --------------------------
    value = cdf_difference(r, u)

    # --- assert -----------------------
    assert value == pytest.approx(expected, rel=tolerance, abs=1e-300)


@pytest.mark.parametrize("case, r", [(case, roots[0]) for case, (_, _, roots, _, _) in _CASES.items()])
def test_cdf_difference_is_0_at_an_offset_of_0_and_has_the_sign_of_the_offset(case, r):
    """Each CDF difference is exactly 0 at ``u = 0``, and has the sign of ``u`` next to it."""
    # --- arrange ----------------------
    cdf_difference = _CASES[case][0]

    # --- act / assert -----------------
    assert cdf_difference(r, 0.0) == 0.0
    assert cdf_difference(r, 1e-100) > 0.0
    assert cdf_difference(r, -1e-100) < 0.0
