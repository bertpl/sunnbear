"""The formula of the associated Legendre polynomial agrees with mpmath, relative to the size of each value, up to the
ends of the domain."""

import mpmath
import pytest

from sunnbear._core.problems.core import FormulaRegistry
from tests.problems.helpers.recipe_candidates import first_middle_and_last_candidate_per_recipe

_FORMULA_NUMBER = (2, 1, 2, 11)


def _mpmath_scaled_associated_legendre(x: float, c: float, n: float, m: float) -> float:
    """Return ``N*P_l^m(u)`` for an odd ``n``, at ``u = (x - c)/(1 + abs(c))``, from a hypergeometric function.

    This form needs no recurrence over the degree. It is equation 14.3.4 of the NIST Digital Library of Mathematical
    Functions, times the constant ``N`` of `AssociatedLegendrePolynomial`: https://dlmf.nist.gov/14.3

    The function is odd for an odd ``n``, so the hypergeometric series is summed at ``abs(u)``. For a negative ``u``
    and a high degree, its terms would cancel so strongly that mpmath reaches its limit on the number of digits.
    """
    order, degree = int(m), int(m + n)
    with mpmath.workdps(50):
        u = (mpmath.mpf(x) - mpmath.mpf(c)) / (1 + abs(mpmath.mpf(c)))
        factorial_ratio = mpmath.factorial(degree + order) / mpmath.factorial(degree - order)
        factor = mpmath.sqrt((2 * degree + 1) * factorial_ratio / 2)
        factor /= mpmath.mpf(2) ** order * mpmath.factorial(order)
        series = mpmath.hyp2f1(degree + order + 1, order - degree, order + 1, (1 - abs(u)) / 2)
        return float(mpmath.sign(u) * factor * (1 - u**2) ** (mpmath.mpf(order) / 2) * series)


@pytest.mark.parametrize("c", [0.0, 0.25, -0.25])
def test_formula_agrees_with_mpmath_on_the_interval(c):
    """At each recipe's first, middle and last tuple, the formula agrees with mpmath across the interval."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(_FORMULA_NUMBER)

    # --- act / assert -----------------
    for candidate in first_middle_and_last_candidate_per_recipe(formula):
        n, m, _, _ = candidate.id.param_values
        for share in (0.0, 0.03, 0.37, 0.77, 1.0):
            x = candidate.a + share * (candidate.b - candidate.a)
            expected = _mpmath_scaled_associated_legendre(x, c, n, m)
            assert candidate.xc_fun(x, c) == pytest.approx(expected, rel=1e-11, abs=0.0), (candidate.id, x)


@pytest.mark.parametrize("c", [0.0, 0.25, -0.25])
@pytest.mark.parametrize("n, m", [(1.0, 1.0), (1.0, 20.0), (1025.0, 1.0), (1025.0, 20.0)])
def test_formula_agrees_with_mpmath_next_to_both_ends_of_the_domain(n, m, c):
    """Down to a distance of 2^-50 from -1 and from 1, the formula agrees with mpmath relative to its small value."""
    # --- arrange ----------------------
    xc_fun = FormulaRegistry.formula_from_number(_FORMULA_NUMBER).bind_xc_fun((n, m, 0.5, 0.5))

    # --- act / assert -----------------
    for distance in (2.0**-50, 2.0**-40, 2.0**-20):
        for x in (-1.0 + distance, 1.0 - distance):
            expected = _mpmath_scaled_associated_legendre(x, c, n, m)
            assert xc_fun(x, c) == pytest.approx(expected, rel=1e-10, abs=0.0), x
