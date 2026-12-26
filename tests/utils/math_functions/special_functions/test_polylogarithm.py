"""`polylogarithm` agrees with mpmath over its range, is 0 at its root, and is NaN outside its range."""

import math

import mpmath
import pytest

from sunnbear._core.utils.math_functions import polylogarithm


@pytest.mark.parametrize("s", [-1.0, -0.999999, -0.9, -0.3, 0.0, 1e-9, 0.5, 1.0, 1.0 + 1e-7, 1.5, 2.0, 3.7, 4.0])
def test_polylogarithm_agrees_with_mpmath(s):
    """`polylogarithm` has a relative error of at most 1e-14, from far left of its root to next to 1."""
    # --- arrange / act / assert -------
    # the function switches from its power series to its integral at ``|x| = 1/4``
    for x in (
        *(-1e100, -1e90, -1e12, -1e3, -7.0, -3.0, -1.0, -0.26, -0.25, -0.2, -1e-9),
        *(1e-20, 0.1, 0.2, 0.25, 0.26, 0.75, 0.9, 1.0 - 2.0**-20, 1.0 - 2.0**-53),
    ):
        with mpmath.workdps(40):
            expected = mpmath.re(mpmath.polylog(s, x))
            assert abs(polylogarithm(x, s) - expected) <= 1e-14 * abs(expected), x


@pytest.mark.parametrize("s", [-1.0, 0.5, 1.0, 1.1, 2.0, 4.0])
def test_polylogarithm_at_its_root_and_at_1(s):
    """The function is exactly 0 at 0, and at 1 it is ``zeta(s)`` for an order above 1 and infinite otherwise."""
    # --- arrange ----------------------
    if s > 1.0:
        expected_at_1 = float(mpmath.zeta(s))
    else:
        expected_at_1 = math.inf

    # --- act / assert -----------------
    assert polylogarithm(0.0, s) == 0.0
    assert polylogarithm(1.0, s) == pytest.approx(expected_at_1, rel=1e-14)


@pytest.mark.parametrize(
    "x, s", [(1.0 + 2.0**-52, 2.0), (-1.1e100, 2.0), (0.5, -1.1), (0.5, 4.1), (math.nan, 2.0), (0.5, math.nan)]
)
def test_polylogarithm_is_nan_outside_its_range(x, s):
    """`polylogarithm` is NaN right of 1, below -1e100, for an order outside ``[-1, 4]``, and for NaN."""
    assert math.isnan(polylogarithm(x, s))
