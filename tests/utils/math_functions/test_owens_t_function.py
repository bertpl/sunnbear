import math

import pytest
from scipy import special

from sunnbear._core.utils.math_functions import owens_t, owens_t_function

# _H_VALUES and _A_VALUES reach every region of the table that picks the method: they lie on both sides of each bound
# of a region along h, and of most bounds along a. _A_VALUES also holds values of a above 1, which the function maps to
# 1/a.
_H_VALUES = [0.0, 0.01, 0.05, 0.08, 0.1, 0.2, 0.3, 0.5, 1.0, 1.65, 2.0, 2.35, 3.0, 3.38, 4.0, 5.0, 8.0, 12.0, 38.0]
_A_VALUES = [0.0, 0.01, 0.05, 0.1, 0.2, 0.4, 0.7, 0.95, 0.999995, 1.0, 1.5, 3.0, 10.0, 31.6, 1e3]


@pytest.mark.parametrize("h", _H_VALUES)
@pytest.mark.parametrize("a", _A_VALUES)
def test_owens_t_agrees_with_scipy(h, a):
    """`owens_t` is within 1e-12 of SciPy's value, relatively, in every region of its method table.

    Far in a tail, a rounding error of 1e-16 in the argument of ``erfc`` weighs ``2*x^2`` times in its value, which is
    300 times at ``h = 12``.
    """
    # --- arrange ----------------------
    expected = float(special.owens_t(h, a))

    # --- act --------------------------
    value = owens_t(h, a)

    # --- assert -----------------------
    assert value == pytest.approx(expected, rel=1e-12, abs=1e-300)


@pytest.mark.parametrize(
    "h, a",
    [
        (-1.0, 0.5),
        (1.0, -0.5),
        (-2.0, -3.0),
        (math.inf, 0.5),
        (0.5, math.inf),
        (0.5, -math.inf),
        (math.inf, math.inf),
        (0.0, math.inf),
        (math.nan, 1.0),
        (1.0, math.nan),
    ],
)
def test_owens_t_of_nan_infinite_and_negative_arguments(h, a):
    """`owens_t` is even in ``h`` and odd in ``a``, has SciPy's limits at infinity, and is NaN for a NaN argument."""
    # --- arrange ----------------------
    expected = float(special.owens_t(h, a))

    # --- act --------------------------
    value = owens_t(h, a)

    # --- assert -----------------------
    assert value == pytest.approx(expected, rel=1e-12, abs=0.0, nan_ok=True)


def test_method_6_at_a_of_1_is_the_closed_form():
    """At ``a = 1``, method 6 has no correction term and returns the closed form ``Phi(h)*(1 - Phi(h))/2``.

    `owens_t` uses the closed form itself at ``a = 1``, so it never calls method 6 there.
    """
    # --- arrange ----------------------
    h = 0.7
    upper_tail = 0.5 * math.erfc(h / math.sqrt(2.0))

    # --- act --------------------------
    value = owens_t_function._t6(h, 1.0)

    # --- assert -----------------------
    assert value == pytest.approx(upper_tail * (1.0 - upper_tail) / 2.0, rel=1e-15, abs=0.0)
