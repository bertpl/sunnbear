import functools
import math

import mpmath
import numba
import pytest

from sunnbear._core.utils.math_functions import (
    beta_cdf_difference,
    cauchy_cdf_difference,
    exponentially_modified_gaussian_cdf_difference,
    f_distribution_cdf_difference,
    gamma_log_density_derivative,
    gamma_log_density_ratio,
    generalized_normal_cdf_difference,
    gumbel_cdf_difference,
    irwin_hall_cdf_difference,
    laplace_cdf_difference,
    logistic_cdf_difference,
    logit_normal_cdf_difference,
    normal_cdf_difference,
    regularized_incomplete_gamma,
    regularized_incomplete_gamma_complement,
    skew_normal_cdf_difference,
    students_t_cdf_difference,
    von_mises_cdf_difference,
    wrapped_cauchy_cdf_difference,
)
from sunnbear._core.utils.math_functions.distributions.cdf_difference import SupportType, make_cdf_difference
from sunnbear._core.utils.math_functions.special_functions.incomplete_gamma import _power_exp_over_gamma
from tests.utils.math_functions.distributions.mpmath_cdf_differences import MPMATH_CDF_DIFFERENCES


# ==================================================================================================
#  The gamma distribution, built by make_cdf_difference for these tests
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


_gamma_cdf_difference = make_cdf_difference(
    support_type=SupportType.POSITIVE_HALF_LINE,
    log_density_ratio=gamma_log_density_ratio,
    log_density_derivative=gamma_log_density_derivative,
    density=_gamma_density,
    cdf=_gamma_cdf,
    cdf_complement=_gamma_cdf_complement,
)


# ==================================================================================================
#  Each case's CDF difference and its value in mpmath
# ==================================================================================================
def _whole_line_case(prefix, cdf_difference, shape, roots, tolerance):
    """Return a case of a distribution on the whole line, in the form of `_CASES`."""
    return (
        lambda r, offset: cdf_difference(offset, r, *shape),
        lambda r, y: MPMATH_CDF_DIFFERENCES[prefix](r, y, *[mpmath.mpf(value) for value in shape]),
        roots,
        (-math.inf, math.inf),
        tolerance,
    )


def _normal_difference(r, offset):
    """Return `normal_cdf_difference` in the ``(r, offset)`` argument order of the cases."""
    return normal_cdf_difference(offset, r)


def _make_gamma_difference(k):
    """Return the gamma CDF difference of shape `k` as ``(r, offset) -> F(r + offset) - F(r)``."""
    return lambda r, offset: _gamma_cdf_difference(r + offset, offset, r, k)


def _make_beta_difference(alpha, beta):
    """Return `beta_cdf_difference` as ``(r, offset) -> F(r + offset) - F(r)``."""
    return lambda r, offset: beta_cdf_difference(r + offset, 1.0 - (r + offset), offset, r, alpha, beta)


def _make_logit_normal_difference(mu, sigma):
    """Return `logit_normal_cdf_difference` as ``(r, offset) -> F(r + offset) - F(r)``."""
    return lambda r, offset: logit_normal_cdf_difference(r + offset, 1.0 - (r + offset), offset, r, mu, sigma)


def _make_irwin_hall_difference(n):
    """Return `irwin_hall_cdf_difference` as ``(r, offset) -> F(r + offset) - F(r)``."""
    return lambda r, offset: irwin_hall_cdf_difference(r + offset, n - (r + offset), offset, r, n)


def _make_von_mises_difference(kappa):
    """Return `von_mises_cdf_difference` as ``(r, offset) -> F(r + offset) - F(r)``."""
    return lambda r, offset: von_mises_cdf_difference(offset, r, kappa)


def _make_wrapped_cauchy_difference(gamma):
    """Return `wrapped_cauchy_cdf_difference` as ``(r, offset) -> F(r + offset) - F(r)``."""
    return lambda r, offset: wrapped_cauchy_cdf_difference(offset, r, gamma)


# ==================================================================================================
#  Tests
# ==================================================================================================
# Each case is a tuple of:
# - a CDF difference ``(r, offset) -> F(r + offset) - F(r)``;
# - its value in mpmath ``(r, y) -> F(y) - F(r)``;
# - the values of ``r``;
# - the support's ends;
# - the relative tolerance.
# The cases reach the body of a peaked density, a far tail, and next to a pole at either end of a support. The
# distributions with whole-line support other than the normal one each reach both sides of 0 and a far tail. The cases
# of the distributions with a bounded support or a period reach the ranges of their formulas' recipes; the von Mises
# cases reach the mode and +-pi/2, across which the function splits its interval.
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
        lambda r, offset: skew_normal_cdf_difference(offset, r, -2.0),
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
        lambda r, y: MPMATH_CDF_DIFFERENCES["gamma"](r, y, 2000),
        [1950.0, 2000.5, 2080.0],
        (0.0, math.inf),
        1e-13,
    ),
    "gamma, k = 2, far tail": (
        _make_gamma_difference(2.0),
        lambda r, y: MPMATH_CDF_DIFFERENCES["gamma"](r, y, 2),
        [0.002, 40.0, 200.0],
        (0.0, math.inf),
        1e-13,
    ),
    "gamma, k = 0.01, pole at 0": (
        _make_gamma_difference(0.01),
        lambda r, y: MPMATH_CDF_DIFFERENCES["gamma"](r, y, mpmath.mpf(0.01)),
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
    # log B(alpha, beta) comes from logarithms of gamma values of about 3000, whose rounding errors carry over
    "beta, alpha = 300 and beta = 700, concentrated": (
        _make_beta_difference(300.0, 700.0),
        functools.partial(MPMATH_CDF_DIFFERENCES["beta"], alpha=300, beta=700),
        [0.2, 0.3, 0.45],
        (0.0, 1.0),
        1e-11,
    ),
    "logit-normal, 1 bell": (
        _make_logit_normal_difference(0.5, 0.5),
        functools.partial(MPMATH_CDF_DIFFERENCES["logit_normal"], mu=mpmath.mpf(0.5), sigma=mpmath.mpf(0.5)),
        [1e-3, 0.3, 0.9],
        (0.0, 1.0),
        1e-13,
    ),
    "logit-normal, 2 peaks and a far tail": (
        _make_logit_normal_difference(-2.0, 4.0),
        functools.partial(MPMATH_CDF_DIFFERENCES["logit_normal"], mu=-2, sigma=4),
        [1e-12, 0.5, 1.0 - 1e-6],
        (0.0, 1.0),
        1e-13,
    ),
    "Irwin-Hall, n = 2": (
        _make_irwin_hall_difference(2),
        functools.partial(MPMATH_CDF_DIFFERENCES["irwin_hall"], n=2),
        [0.3, 1.0, 1.6],
        (0.0, 2.0),
        1e-14,
    ),
    "Irwin-Hall, n = 32": (
        _make_irwin_hall_difference(32),
        functools.partial(MPMATH_CDF_DIFFERENCES["irwin_hall"], n=32),
        [0.5, 3.0, 15.7, 29.0],
        (0.0, 32.0),
        1e-13,
    ),
    "Irwin-Hall, n = 200": (
        _make_irwin_hall_difference(200),
        functools.partial(MPMATH_CDF_DIFFERENCES["irwin_hall"], n=200),
        [60.0, 95.5, 100.0],
        (0.0, 200.0),
        1e-12,
    ),
    "von Mises, kappa = 0.5": (
        _make_von_mises_difference(0.5),
        functools.partial(MPMATH_CDF_DIFFERENCES["von_mises"], kappa=mpmath.mpf(0.5)),
        [-3.0, -1.0, -1e-3],
        (-math.pi, math.pi),
        1e-13,
    ),
    # in a tail, the rounding error of the density's exponent, about 100 here, carries over to the value
    "von Mises, kappa = 300": (
        _make_von_mises_difference(300.0),
        functools.partial(MPMATH_CDF_DIFFERENCES["von_mises"], kappa=300),
        [-1.2, -0.3, -0.05, -1e-5],
        (-math.pi, math.pi),
        1e-12,
    ),
    "wrapped Cauchy, gamma = 0.01": (
        _make_wrapped_cauchy_difference(0.01),
        functools.partial(MPMATH_CDF_DIFFERENCES["wrapped_cauchy"], gamma=mpmath.mpf(0.01)),
        [-3.0, -0.5, -1e-4],
        (-math.pi, math.pi),
        1e-14,
    ),
    "wrapped Cauchy, gamma = 1": (
        _make_wrapped_cauchy_difference(1.0),
        functools.partial(MPMATH_CDF_DIFFERENCES["wrapped_cauchy"], gamma=1),
        [-3.1, -1.0, -1e-6],
        (-math.pi, math.pi),
        1e-14,
    ),
}


def _offsets(r, lower_end, upper_end):
    """Return offsets from `r`, from 1e-12 to about 3 times its scale on both sides, that stay inside the support.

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
    "case, r, offset",
    [
        (case, r, offset)
        for case, (_, _, roots, (lower_end, upper_end), _) in _CASES.items()
        for r in roots
        for offset in _offsets(r, lower_end, upper_end)
    ],
)
def test_cdf_difference_agrees_with_mpmath(case, r, offset):
    """Each CDF difference is within its tolerance of mpmath's value, relatively, from next to ``offset = 0``, where
    subtracting the 2 values of the CDF in float64 would cancel every digit, to past the scale of the density."""
    # --- arrange ----------------------
    cdf_difference, mpmath_difference, _, _, tolerance = _CASES[case]
    with mpmath.workdps(60):
        expected = float(mpmath_difference(mpmath.mpf(r), mpmath.mpf(r) + mpmath.mpf(offset)))

    # --- act --------------------------
    value = cdf_difference(r, offset)

    # --- assert -----------------------
    assert value == pytest.approx(expected, rel=tolerance, abs=1e-300)


@pytest.mark.parametrize(
    "prefix, cdf_difference, r, y, shape",
    [
        # the CDF at y is so close to 1 that ``F(y)`` itself has an error of about 1e-9
        pytest.param(
            "f_distribution",
            lambda offset, r, *shape: f_distribution_cdf_difference(r + offset, offset, r, *shape),
            1.5,
            1e12,
            (100.0, 1.0),
            id="f_distribution",
        ),
        # the slope of the density's exponent changes within a short distance of r, which a quadrature from r to y
        # misses
        pytest.param(
            "exponentially_modified_gaussian",
            exponentially_modified_gaussian_cdf_difference,
            4.5,
            50.0,
            (0.01,),
            id="exponentially_modified_gaussian",
        ),
    ],
)
def test_cdf_difference_agrees_with_mpmath_over_a_long_interval(prefix, cdf_difference, r, y, shape):
    """Between 2 positions far apart, the CDF difference is within a relative 1e-13 of mpmath's value."""
    # --- arrange ----------------------
    with mpmath.workdps(60):
        expected = float(MPMATH_CDF_DIFFERENCES[prefix](mpmath.mpf(r), mpmath.mpf(y), *map(mpmath.mpf, shape)))

    # --- act --------------------------
    value = cdf_difference(y - r, r, *shape)

    # --- assert -----------------------
    assert value == pytest.approx(expected, rel=1e-13, abs=0.0)


@pytest.mark.parametrize("case, r", [(case, roots[0]) for case, (_, _, roots, _, _) in _CASES.items()])
def test_cdf_difference_is_0_at_an_offset_of_0_and_has_the_sign_of_the_offset(case, r):
    """Each CDF difference is exactly 0 at ``offset = 0``, and has the sign of ``offset`` next to it."""
    # --- arrange ----------------------
    cdf_difference = _CASES[case][0]

    # --- act / assert -----------------
    assert cdf_difference(r, 0.0) == 0.0
    assert cdf_difference(r, 1e-100) > 0.0
    assert cdf_difference(r, -1e-100) < 0.0
