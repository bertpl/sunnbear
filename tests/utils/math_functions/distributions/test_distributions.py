"""Each distribution's log-density, its difference between 2 positions and its derivative agree with mpmath, and so do
the CDF functions of the distributions with half-line support."""

import math

import mpmath
import pytest

from sunnbear._core.utils.math_functions import distributions
from tests.utils.math_functions.distributions.mpmath_cdf_differences import (
    MPMATH_CDF_DIFFERENCES,
    MPMATH_CDFS_AND_COMPLEMENTS,
)
from tests.utils.math_functions.distributions.mpmath_log_densities import (
    MPMATH_LOG_DENSITIES,
    MPMATH_LOG_NORMALIZING_CONSTANTS,
)

# _CASES maps each distribution's prefix to how its functions take a position, to its shape tuples and to its roots r:
# - "whole line or circle": the support is a circle, or the whole line at some shape at least, and the log-density ratio
#   takes ``(offset, r)``;
# - "starts at 0": the support is a half-line, or [0, n] for Irwin-Hall, and the log-density ratio takes ``(y, offset,
#   r)``;
# - "unit interval": the support is [0, 1], and each function also takes ``1 - y`` after ``y``.
# The 4th entry is the support's upper end at a shape tuple, or None for an unbounded or periodic support and for every
# "whole line or circle" entry.
_CASES = {
    "normal": ("whole line or circle", [()], [-1.5, 0.7], None),
    "students_t": ("whole line or circle", [(0.5,), (3.0,), (100.0,)], [-2.0, 0.8], None),
    "cauchy": ("whole line or circle", [()], [-2.0, 0.5], None),
    "logistic": ("whole line or circle", [()], [-3.0, 0.4], None),
    "laplace": ("whole line or circle", [()], [-2.0, 1.2], None),
    "gumbel": ("whole line or circle", [()], [-1.5, 2.0], None),
    "generalized_normal": ("whole line or circle", [(0.5,), (2.0,), (8.0,)], [-1.5, 0.6], None),
    "skew_normal": ("whole line or circle", [(0.0,), (4.0,), (-3.0,)], [-6.0, -1.0, 0.8], None),
    "exponentially_modified_gaussian": ("whole line or circle", [(0.5,), (5.0,)], [-6.0, 0.5, 4.0], None),
    "generalized_extreme_value": ("whole line or circle", [(0.0,), (0.4,), (-0.4,)], [-1.5, 0.8, 1.9], None),
    "von_mises": ("whole line or circle", [(0.5,), (20.0,)], [0.3, 2.5], None),
    "wrapped_cauchy": ("whole line or circle", [(0.1,), (2.0,)], [0.3, 2.5], None),
    "gamma": ("starts at 0", [(0.5,), (3.0,)], [0.3, 4.0], None),
    "chi_squared": ("starts at 0", [(1.0,), (7.0,)], [0.5, 6.0], None),
    "log_normal": ("starts at 0", [(0.3,), (2.0,)], [0.2, 3.0], None),
    "weibull": ("starts at 0", [(0.6,), (3.0,)], [0.4, 1.5], None),
    "f_distribution": ("starts at 0", [(1.0, 5.0), (10.0, 3.0)], [0.3, 2.5], None),
    "inverse_gaussian": ("starts at 0", [(0.2,), (10.0,)], [0.3, 1.8], None),
    "inverse_gamma": ("starts at 0", [(0.5,), (4.0,)], [0.1, 2.0], None),
    "log_logistic": ("starts at 0", [(0.7,), (4.0,)], [0.3, 2.0], None),
    "chi": ("starts at 0", [(1.0,), (5.0,)], [0.4, 2.5], None),
    "burr_xii": ("starts at 0", [(0.7, 4.0), (4.0, 0.5)], [0.3, 2.0], None),
    "irwin_hall": ("starts at 0", [(3,), (12,)], [0.7, 1.4, 2.6], lambda n: n),
    "beta": ("unit interval", [(0.5, 3.0), (4.0, 0.7)], [0.2, 0.75], lambda alpha, beta: 1.0),
    "logit_normal": ("unit interval", [(0.0, 0.5), (1.0, 2.0)], [0.2, 0.75], lambda mu, sigma: 1.0),
}

# _STEPS are the positions of y relative to the root, as fractions of the root's distance to the nearest support end,
# or to 0 on the whole line: next to the root, where the 2 log-densities nearly cancel, and far from it.
_STEPS = [1e-12, -1e-9, 1e-4, 0.3, -0.45]


def _distribution_cases():
    """Return a `pytest.param` per distribution, shape tuple and root."""
    return [
        pytest.param(prefix, shape, r, id=f"{prefix}-{shape}-{r}")
        for prefix, (_, shapes, roots, _) in _CASES.items()
        for shape in shapes
        for r in roots
    ]


def _positions(prefix, shape, r):
    """Return the y-values of a case: ``r`` plus each of `_STEPS`, and on the whole line also 0 and ``-r``.

    Each y other than 0 and ``-r`` lies within a factor 2 of ``r``, so ``offset = y - r`` is exact; for 0 and ``-r``,
    ``offset`` is ``-r`` and ``-2*r``, which are exact too.
    """
    support_kind, _, _, upper_end_of = _CASES[prefix]
    if support_kind == "whole line or circle":
        scale = abs(r)
    else:
        if upper_end_of is not None:
            upper_end = upper_end_of(*shape)
        else:
            upper_end = math.inf
        scale = min(r, upper_end - r)
    positions = [r + step * scale for step in _STEPS]
    if support_kind == "whole line or circle":
        positions += [0.0, -r]
    return positions


def _log_density_args(prefix, y):
    """Return the leading arguments of a log-density function at `y`: ``(y, 1 - y)`` on the unit interval, else
    ``(y,)``."""
    if _CASES[prefix][0] == "unit interval":
        return (y, 1.0 - y)
    else:
        return (y,)


def _log_density_ratio_args(prefix, y, r):
    """Return the arguments of the log-density ratio before the shape parameters, for its kind of support."""
    support_kind = _CASES[prefix][0]
    offset = y - r
    if support_kind == "whole line or circle":
        return (offset, r)
    elif support_kind == "starts at 0":
        return (y, offset, r)
    else:
        return (y, 1.0 - y, offset, r)


def test_the_cases_name_every_distribution():
    """`_CASES` and `MPMATH_LOG_DENSITIES` name exactly the distributions whose module defines a log-density."""
    # --- arrange ----------------------
    prefixes = {name.removesuffix("_log_density") for name in distributions.__all__ if name.endswith("_log_density")}

    # --- act / assert -----------------
    assert set(_CASES) == prefixes
    assert set(MPMATH_LOG_DENSITIES) == prefixes


@pytest.mark.parametrize("prefix, shape, r", _distribution_cases())
def test_log_density_agrees_with_mpmath(prefix, shape, r):
    """At the root and across the interval, the log-density is within 1e-13 of mpmath's, relatively."""
    # --- arrange ----------------------
    log_density = getattr(distributions, f"{prefix}_log_density")
    mpmath_log_density = MPMATH_LOG_DENSITIES[prefix]

    # --- act / assert -----------------
    for y in _positions(prefix, shape, r):
        with mpmath.workdps(60):
            expected = float(mpmath_log_density(mpmath.mpf(y), *shape))
        value = log_density(*_log_density_args(prefix, y), *shape)
        assert value == pytest.approx(expected, rel=1e-13, abs=1e-15), y


@pytest.mark.parametrize("prefix, shape, r", _distribution_cases())
def test_log_density_ratio_agrees_with_mpmath(prefix, shape, r):
    """The log-density ratio ``log p(y) - log p(r)`` is within 1e-12 of mpmath's, relatively, next to the root and far
    from it, where it may switch to another form."""
    # --- arrange ----------------------
    log_density_ratio = getattr(distributions, f"{prefix}_log_density_ratio")
    mpmath_log_density = MPMATH_LOG_DENSITIES[prefix]

    # --- act / assert -----------------
    for y in _positions(prefix, shape, r):
        with mpmath.workdps(60):
            expected = float(mpmath_log_density(mpmath.mpf(y), *shape) - mpmath_log_density(mpmath.mpf(r), *shape))
        value = log_density_ratio(*_log_density_ratio_args(prefix, y, r), *shape)
        assert value == pytest.approx(expected, rel=1e-12, abs=1e-40), y


@pytest.mark.parametrize("prefix, shape, r", _distribution_cases())
def test_log_density_derivative_agrees_with_mpmath(prefix, shape, r):
    """The derivative of the log-density is within 1e-11 of mpmath's numerical derivative, relatively, next to the root
    and away from it."""
    # --- arrange ----------------------
    log_density_derivative = getattr(distributions, f"{prefix}_log_density_derivative")
    mpmath_log_density = MPMATH_LOG_DENSITIES[prefix]

    # --- act / assert -----------------
    positions = _positions(prefix, shape, r)
    for y in (positions[0], positions[3], positions[4]):
        with mpmath.workdps(60):
            expected = float(mpmath.diff(lambda t: mpmath_log_density(t, *shape), mpmath.mpf(y)))
        value = log_density_derivative(*_log_density_args(prefix, y), *shape)
        assert value == pytest.approx(expected, rel=1e-11, abs=1e-13), y


@pytest.mark.parametrize(
    "function, args, expected",
    [
        pytest.param(distributions.gumbel_log_density, (-800.0,), -math.inf, id="gumbel-log-density"),
        pytest.param(distributions.gumbel_log_density_ratio, (-801.0, 1.0), -math.inf, id="gumbel-ratio"),
        pytest.param(distributions.gumbel_log_density_derivative, (-800.0,), math.inf, id="gumbel-derivative"),
        pytest.param(distributions.gumbel_cdf, (-800.0,), 0.0, id="gumbel-cdf"),
        pytest.param(
            distributions.gumbel_cdf_difference, (-800.0, -6.0), -math.exp(-math.exp(6.0)), id="gumbel-cdf-difference"
        ),
        pytest.param(
            distributions.generalized_extreme_value_log_density, (3.0, -0.5), -math.inf, id="gev-log-density-above"
        ),
        pytest.param(
            distributions.generalized_extreme_value_log_density, (-3.0, 0.5), -math.inf, id="gev-log-density-below"
        ),
        pytest.param(
            distributions.generalized_extreme_value_log_density_ratio, (2.0, 1.0, -0.5), -math.inf, id="gev-ratio-above"
        ),
        pytest.param(
            distributions.generalized_extreme_value_log_density_ratio,
            (-2.0, -1.0, 0.5),
            -math.inf,
            id="gev-ratio-below",
        ),
        pytest.param(
            distributions.generalized_extreme_value_log_density_derivative, (-800.0, 0.0), math.inf, id="gev-derivative"
        ),
        pytest.param(
            distributions.generalized_extreme_value_cdf_difference,
            (2.0, 1.0, -0.5),
            -math.expm1(-0.25),
            id="gev-cdf-difference-above",
        ),
        pytest.param(
            distributions.generalized_extreme_value_cdf_difference,
            (-2.0, -1.0, 0.5),
            -math.exp(-4.0),
            id="gev-cdf-difference-below",
        ),
        pytest.param(distributions.weibull_log_density, (1e300, 10.0), -math.inf, id="weibull-log-density"),
        pytest.param(distributions.weibull_log_density_ratio, (1e300, 1e300, 1.0, 10.0), -math.inf, id="weibull-ratio"),
        pytest.param(distributions.weibull_log_density_derivative, (1e300, 10.0), -math.inf, id="weibull-derivative"),
        pytest.param(
            distributions.generalized_normal_log_density, (1e300, 10.0), -math.inf, id="gen-normal-log-density"
        ),
        pytest.param(
            distributions.generalized_normal_log_density_derivative, (1e300, 10.0), -math.inf, id="gen-normal-up"
        ),
        pytest.param(
            distributions.generalized_normal_log_density_derivative, (-1e300, 10.0), math.inf, id="gen-normal-low"
        ),
        pytest.param(distributions.generalized_normal_log_density_derivative, (0.0, 3.0), 0.0, id="gen-normal-mode"),
        pytest.param(distributions.irwin_hall_log_density, (3.5, 3), -math.inf, id="irwin-hall-past-the-end"),
    ],
)
def test_function_returns_its_limit_where_a_term_overflows_or_the_density_is_0(function, args, expected):
    """Where ``e^-y`` or a power of ``y`` overflows, or the density is 0, a function returns its limit, never NaN, and
    does not raise; at the generalized normal density's mode, the derivative is 0."""
    # --- act / assert -----------------
    assert function(*args) == pytest.approx(expected, rel=1e-14, abs=0.0)


def test_the_normalizing_constants_name_every_distribution_with_a_normalized_density():
    """`MPMATH_LOG_NORMALIZING_CONSTANTS` names exactly the distributions whose module defines a
    ``<prefix>_log_normalized_density``."""
    # --- arrange ----------------------
    suffix = "_log_normalized_density"
    prefixes = {name.removesuffix(suffix) for name in distributions.__all__ if name.endswith(suffix)}

    # --- act / assert -----------------
    assert set(MPMATH_LOG_NORMALIZING_CONSTANTS) == prefixes


# _NORMALIZED_DENSITY_POSITIONS holds the y-values of the normalized densities' test per kind of support of
# `_CASES`, out to where the normalized density itself may underflow to 0; on the unit interval, next to both ends
# and in the body.
_NORMALIZED_DENSITY_POSITIONS = {
    "whole line or circle": [-40.0, -1.5, 0.0, 0.7],
    "starts at 0": [1e-3, 0.7, 3.0, 40.0],
    "unit interval": [1e-6, 0.3, 0.7, 1.0 - 1e-6],
}


@pytest.mark.parametrize(
    "prefix, shape, y",
    [
        pytest.param(prefix, shape, y, id=f"{prefix}-{shape}-{y}")
        for prefix in MPMATH_LOG_NORMALIZING_CONSTANTS
        for shape in _CASES[prefix][1]
        for y in _NORMALIZED_DENSITY_POSITIONS[_CASES[prefix][0]]
    ],
)
def test_log_normalized_density_agrees_with_mpmath(prefix, shape, y):
    """Each ``<prefix>_log_normalized_density`` is within 1e-14 of mpmath's, relatively, also where the normalized
    density itself may underflow to 0."""
    # --- arrange ----------------------
    log_normalized_density = getattr(distributions, f"{prefix}_log_normalized_density")
    upper_end_args = (1.0 - y,) if _CASES[prefix][0] == "unit interval" else ()
    with mpmath.workdps(40):
        expected = float(
            MPMATH_LOG_DENSITIES[prefix](mpmath.mpf(y), *shape) + MPMATH_LOG_NORMALIZING_CONSTANTS[prefix](*shape)
        )

    # --- act --------------------------
    value = log_normalized_density(y, *upper_end_args, *shape)

    # --- assert -----------------------
    assert value == pytest.approx(expected, rel=1e-14)


@pytest.mark.parametrize("step", [1e-9, -1e-4, 2.0**-10, -(2.0**-9), 0.3, -0.45, 300.0])
@pytest.mark.parametrize("beta, k, r", [(1024.0, 2.0**-10, 1e4), (1024.0, 2.0**-10, 1.001), (1024.0, 0.25, 2.0)])
def test_burr_xii_log_densities_keep_their_precision_in_the_tail_for_a_large_beta(beta, k, r, step):
    """For ``beta = 2^10``, the log-density and its ratio are within 2e-13 of mpmath's, absolutely, which is the
    relative error that they cause in the density."""
    # --- arrange ----------------------
    y = r * (1.0 + step)
    mpmath_log_density = MPMATH_LOG_DENSITIES["burr_xii"]
    with mpmath.workdps(60):
        expected_at_r = mpmath_log_density(mpmath.mpf(r), beta, k)
        expected_ratio = float(mpmath_log_density(mpmath.mpf(y), beta, k) - expected_at_r)

    # --- act --------------------------
    log_density = distributions.burr_xii_log_density(r, beta, k)
    ratio = distributions.burr_xii_log_density_ratio(y, y - r, r, beta, k)

    # --- assert -----------------------
    assert log_density == pytest.approx(float(expected_at_r), rel=1e-15, abs=2e-13)
    assert ratio == pytest.approx(expected_ratio, rel=1e-13, abs=2e-13)


# ==================================================================================================
#  CDFs
# ==================================================================================================
# _CDF_CASES maps each distribution with half-line support, as `MPMATH_CDFS_AND_COMPLEMENTS` lists them, to its shape
# tuples and its roots r. The roots reach both tails and the body. The shape tuples reach:
# - a pole of the density at the support's end;
# - a nearly normal shape;
# - a shape with a power tail.
_CDF_CASES = {
    "gamma": ([(0.25,), (3.0,), (64.0,)], [1e-3, 0.5, 3.0, 60.0, 300.0]),
    "chi_squared": ([(1.0,), (7.0,), (100.0,)], [1e-2, 0.5, 6.0, 100.0, 400.0]),
    "log_normal": ([(0.01,), (0.3,), (2.0,)], [1e-6, 0.2, 0.99, 1.0, 3.0, 1e5]),
    "weibull": ([(0.6,), (3.0,), (128.0,)], [1e-3, 0.4, 0.99, 1.0, 1.5, 30.0]),
    "f_distribution": ([(1.0, 5.0), (10.0, 3.0), (1000.0, 1000.0)], [1e-4, 0.3, 1.0, 2.5, 1e4]),
    "inverse_gaussian": ([(0.03,), (1.0,), (10000.0,)], [1e-3, 0.3, 0.99, 1.0, 1.8, 300.0]),
    "inverse_gamma": ([(0.5,), (4.0,), (64.0,)], [5e-3, 0.02, 0.1, 2.0, 1e3]),
    "log_logistic": ([(0.7,), (4.0,), (128.0,)], [1e-6, 0.3, 0.99, 1.0, 2.0, 1e6]),
    "chi": ([(1.0,), (5.0,), (250.0,)], [1e-2, 0.4, 2.5, 15.8, 30.0]),
    "burr_xii": ([(0.7, 32.0), (4.0, 0.125), (128.0, 2.0), (1024.0, 2.0**-10)], [1e-6, 0.3, 0.99, 1.0, 2.0, 1e6]),
}

# _CDF_STEPS are the positions of y relative to the root, as multiples of r: next to the root, where the 2 values of the
# CDF nearly cancel, and far from it on both sides.
_CDF_STEPS = [1e-12, -1e-9, 1e-4, -0.01, 0.3, -0.45, -0.99, 3.0, 300.0]


def _cdf_cases():
    """Return a `pytest.param` per distribution, shape tuple and root whose density at the root is at least 2^-1000.

    Below that density, no formula of the category "Continuous cumulative distributions" takes the root.
    """
    params = []
    for prefix, (shapes, roots) in _CDF_CASES.items():
        log_normalized_density = getattr(distributions, f"{prefix}_log_normalized_density")
        for shape in shapes:
            for r in roots:
                if log_normalized_density(r, *shape) >= -1000.0 * math.log(2.0):
                    params.append(pytest.param(prefix, shape, r, id=f"{prefix}-{shape}-{r}"))
    return params


def test_the_cdf_tables_name_every_distribution_with_a_cdf_difference():
    """`MPMATH_CDF_DIFFERENCES` names exactly the distributions whose module defines a CDF difference, and `_CDF_CASES`
    exactly those of `MPMATH_CDFS_AND_COMPLEMENTS`."""
    # --- arrange ----------------------
    prefixes = {
        name.removesuffix("_cdf_difference") for name in distributions.__all__ if name.endswith("_cdf_difference")
    }

    # --- act / assert -----------------
    assert set(MPMATH_CDF_DIFFERENCES) == prefixes
    assert set(_CDF_CASES) == set(MPMATH_CDFS_AND_COMPLEMENTS)


@pytest.mark.parametrize("prefix, shape, r", _cdf_cases())
def test_cdf_and_its_complement_agree_with_mpmath(prefix, shape, r):
    """The CDF and its complement are each within 1e-12 of mpmath's, relatively, also where they are small."""
    # --- arrange ----------------------
    cdf = getattr(distributions, f"{prefix}_cdf")
    cdf_complement = getattr(distributions, f"{prefix}_cdf_complement")
    mpmath_cdf, mpmath_cdf_complement = MPMATH_CDFS_AND_COMPLEMENTS[prefix]
    with mpmath.workdps(60):
        expected = float(mpmath_cdf(mpmath.mpf(r), *shape))
        expected_complement = float(mpmath_cdf_complement(mpmath.mpf(r), *shape))

    # --- act / assert -----------------
    assert cdf(r, *shape) == pytest.approx(expected, rel=1e-12, abs=1e-300)
    assert cdf_complement(r, *shape) == pytest.approx(expected_complement, rel=1e-12, abs=1e-300)


@pytest.mark.parametrize("prefix, shape, r", _cdf_cases())
def test_cdf_difference_agrees_with_mpmath(prefix, shape, r):
    """The CDF difference ``F(y) - F(r)`` is within 1e-12 of mpmath's, relatively, next to the root, where subtracting
    the 2 values of the CDF in float64 would cancel every digit, and far from it on both sides; at ``y = r`` it is 0."""
    # --- arrange ----------------------
    cdf_difference = getattr(distributions, f"{prefix}_cdf_difference")
    mpmath_cdf_difference = MPMATH_CDF_DIFFERENCES[prefix]

    # --- act / assert -----------------
    assert cdf_difference(r, 0.0, r, *shape) == 0.0
    for step in _CDF_STEPS:
        y = r * (1.0 + step)
        offset = y - r
        with mpmath.workdps(60):
            expected = float(mpmath_cdf_difference(mpmath.mpf(r), mpmath.mpf(y), *shape))
        assert cdf_difference(y, offset, r, *shape) == pytest.approx(expected, rel=1e-12, abs=1e-300), y


@pytest.mark.parametrize(
    "function, args, expected",
    [
        pytest.param(distributions.weibull_cdf, (0.0, 2.0), 0.0, id="weibull-cdf-at-0"),
        pytest.param(distributions.weibull_cdf_complement, (1e300, 10.0), 0.0, id="weibull-complement-overflow"),
        pytest.param(
            distributions.weibull_cdf_difference, (1e300, 1e300, 1.0, 10.0), math.exp(-1.0), id="weibull-difference"
        ),
    ],
)
def test_weibull_cdf_functions_take_their_limits_where_the_power_is_0_or_overflows(function, args, expected):
    """Where ``y^k`` is 0 or overflows, the Weibull CDF functions return their limits and do not raise."""
    # --- act / assert -----------------
    assert function(*args) == expected
