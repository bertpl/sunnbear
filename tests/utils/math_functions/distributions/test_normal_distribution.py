import math
import random

import mpmath
import pytest

from sunnbear._core.utils.math_functions import normal_quantile

_MPMATH_DIGITS = 60
_N_RANDOM_PROBABILITIES = 500
# The tails call `math.log`, whose errors differ between platforms; the bound leaves 2 ulps of margin above the
# documented 7 ulps.
_NORMAL_QUANTILE_ULPS = 9.0


def _assert_is_normal_quantile(y: float, p: float):
    """Assert that the exact quantile at `p` lies within `_NORMAL_QUANTILE_ULPS` ulps of `y`.

    The normal CDF increases, so the exact quantile lies within the bound when mpmath's CDF is at most `p` at ``y``
    minus the bound, and at least `p` at ``y`` plus the bound.
    """
    with mpmath.workdps(_MPMATH_DIGITS):
        margin = mpmath.mpf(_NORMAL_QUANTILE_ULPS) * math.ulp(y)
        assert mpmath.ncdf(mpmath.mpf(y) - margin) <= p <= mpmath.ncdf(mpmath.mpf(y) + margin), p


# Each range of q lies within 1 approximation of `normal_quantile`. The test evaluates the function at p = q, or at
# p = 1 - q where `is_upper` is set.
@pytest.mark.parametrize(
    "log2_q_low, log2_q_high, is_upper",
    [
        pytest.param(-1022.0, -46.2, False, id="far-lower-tail"),
        pytest.param(-46.1, -2.9, False, id="near-lower-tail"),
        pytest.param(-2.88, -1.0, False, id="middle-below-one-half"),
        pytest.param(-2.88, -1.0, True, id="middle-above-one-half"),
        pytest.param(-46.1, -2.9, True, id="near-upper-tail"),
        pytest.param(-53.0, -46.2, True, id="far-upper-tail"),
    ],
)
def test_normal_quantile_agrees_with_mpmath(log2_q_low, log2_q_high, is_upper):
    """`normal_quantile` differs from the exact quantile by at most `_NORMAL_QUANTILE_ULPS` ulps, in the middle and in
    both tails."""
    # --- arrange ----------------------
    rng = random.Random(log2_q_low)
    probabilities = [2.0 ** rng.uniform(log2_q_low, log2_q_high) for _ in range(_N_RANDOM_PROBABILITIES)]
    if is_upper:
        probabilities = [1.0 - q for q in probabilities]

    # --- act / assert -----------------
    for p in probabilities:
        _assert_is_normal_quantile(normal_quantile(p), p)


@pytest.mark.parametrize("d", [2.0**-53, 2.0**-30, 0.125, math.exp(-2.0), 0.25, 0.5 - 2.0**-53])
def test_normal_quantile_is_odd_about_one_half(d):
    """`normal_quantile` has opposite values at ``1 - d`` and at its exact complement ``1 - (1 - d)``."""
    # --- arrange ----------------------
    upper = 1.0 - d

    # --- act / assert -----------------
    assert normal_quantile(1.0 - upper) == -normal_quantile(upper)


@pytest.mark.parametrize("p", [math.exp(-32.0), math.exp(-2.0), 1.0 - math.exp(-2.0), 1.0 - math.exp(-32.0)])
def test_normal_quantile_is_accurate_where_its_approximations_meet(p):
    """At and next to a boundary between 2 approximations, `normal_quantile` differs from the exact quantile by at most
    `_NORMAL_QUANTILE_ULPS` ulps."""
    # --- arrange ----------------------
    probabilities = [math.nextafter(p, 0.0), p, math.nextafter(p, 1.0)]

    # --- act / assert -----------------
    for probability in probabilities:
        _assert_is_normal_quantile(normal_quantile(probability), probability)


@pytest.mark.parametrize("p, expected", [(0.5, 0.0), (5e-324, -38.467405617144344)])
def test_normal_quantile_at_special_values(p, expected):
    """`normal_quantile` is 0 at 1/2, and finite at the smallest positive float64."""
    # --- act / assert -----------------
    assert normal_quantile(p) == pytest.approx(expected, rel=1e-14, abs=0.0)
