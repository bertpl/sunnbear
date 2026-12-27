import math

import mpmath
import pytest

from sunnbear._core.utils.math_functions import (
    generalized_extreme_value_quantile,
    generalized_extreme_value_quantile_of_complement,
)


def _mpmath_quantile(p: mpmath.mpf, xi: float) -> mpmath.mpf:
    """Return the quantile of the generalized extreme value distribution at the probability `p`, for ``0 < p < 1``."""
    if xi == 0:
        return -mpmath.log(-mpmath.log(p))
    else:
        return ((-mpmath.log(p)) ** (-mpmath.mpf(xi)) - 1) / mpmath.mpf(xi)


@pytest.mark.parametrize("xi", [-3.0, -0.5, -1e-9, 0.0, 1e-9, 0.5, 3.0])
@pytest.mark.parametrize("p", [2.0**-1000, 1e-20, 0.01, 0.25, 0.5, 0.99, 1.0 - 2.0**-30, 1.0 - 2.0**-53])
def test_generalized_extreme_value_quantile_agrees_with_mpmath(p, xi):
    """The quantile is within 1e-13 of mpmath's, or within a relative 1e-13 where it is larger than 1."""
    # --- arrange ----------------------
    with mpmath.workdps(60):
        expected = float(_mpmath_quantile(mpmath.mpf(p), xi))

    # --- act --------------------------
    quantile = generalized_extreme_value_quantile(p, xi)

    # --- assert -----------------------
    assert quantile == pytest.approx(expected, rel=1e-13, abs=1e-13)


@pytest.mark.parametrize("xi", [-3.0, -0.5, 0.0, 0.5, 3.0])
@pytest.mark.parametrize("q", [2.0**-100, 1.1 * 2.0**-50, 1e-10, 0.3, 0.9])
def test_generalized_extreme_value_quantile_of_complement_agrees_with_mpmath(q, xi):
    """The quantile at the probability ``1 - q`` is within 1e-13 of mpmath's, or within a relative 1e-13 where it is
    larger than 1, also for a ``q`` so small that the float ``1 - q`` loses most or all of its digits."""
    # --- arrange ----------------------
    with mpmath.workdps(60):
        expected = float(_mpmath_quantile(1 - mpmath.mpf(q), xi))

    # --- act --------------------------
    quantile = generalized_extreme_value_quantile_of_complement(q, xi)

    # --- assert -----------------------
    assert quantile == pytest.approx(expected, rel=1e-13, abs=1e-13)


@pytest.mark.parametrize(
    "xi, lower_end, upper_end", [(0.5, -2.0, math.inf), (0.0, -math.inf, math.inf), (-0.5, -math.inf, 2.0)]
)
def test_generalized_extreme_value_quantile_at_0_and_at_1_is_the_end_of_the_support(xi, lower_end, upper_end):
    """At the probability 0, the quantile is the support's lower end, and at 1 its upper end."""
    # --- act / assert -----------------
    assert generalized_extreme_value_quantile(0.0, xi) == lower_end
    assert generalized_extreme_value_quantile(1.0, xi) == upper_end
    assert generalized_extreme_value_quantile_of_complement(0.0, xi) == upper_end
