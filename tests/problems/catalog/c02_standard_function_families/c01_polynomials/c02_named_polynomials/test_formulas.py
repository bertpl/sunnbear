"""The named polynomial formulas agree with mpmath, and the interval of a polynomial of even degree
leaves out exactly its lowest zero.
"""

import itertools
import math

import mpmath
import numpy as np
import pytest

# mpmath gives no zeros of the orthogonal polynomials, so the tests of the intervals take them from scipy.
from scipy import special

from sunnbear._core.problems.catalog.c02_standard_function_families.c01_polynomials.c02_named_polynomials import (
    f04_gegenbauer_polynomial,
    f05_jacobi_polynomial,
    f06_hermite_polynomial,
    f07_laguerre_polynomial,
    f09_wilkinson_polynomial,
    f10_second_wilkinson_polynomial,
)
from sunnbear._core.problems.catalog.c02_standard_function_families.c01_polynomials.c02_named_polynomials import (
    helpers as named_polynomial_helpers,
)
from sunnbear._core.problems.core import FormulaRegistry

# The reference functions compute with this many decimal digits.
MPMATH_DIGITS = 50

# mpmath sums a series until the sum reaches the requested relative precision. Where a polynomial is exactly 0, as
# ``U_2(1/2)`` is, the sum never reaches that precision. With `zeroprec` set to this many bits, mpmath returns 0 for a
# sum whose terms cancel to less than ``2^-ZEROPREC_BITS`` times their size.
ZEROPREC_BITS = 1000


def _chebyshev_first_kind(x: float, c: float, n: float) -> float:
    """Return mpmath's ``T_n(x) + c``."""
    with mpmath.workdps(MPMATH_DIGITS):
        return float(mpmath.chebyt(int(n), mpmath.mpf(x), zeroprec=ZEROPREC_BITS) + mpmath.mpf(c))


def _chebyshev_second_kind(x: float, c: float, n: float) -> float:
    """Return mpmath's ``U_n(x - c/n^2)``, at the argument rounded to a float as the formula rounds it."""
    with mpmath.workdps(MPMATH_DIGITS):
        return float(mpmath.chebyu(int(n), mpmath.mpf(x - c / n**2), zeroprec=ZEROPREC_BITS))


def _legendre(x: float, c: float, n: float) -> float:
    """Return mpmath's ``P_n(x - c/n^2)``, at the argument rounded to a float as the formula rounds it."""
    with mpmath.workdps(MPMATH_DIGITS):
        return float(mpmath.legendre(int(n), mpmath.mpf(x - c / n**2), zeroprec=ZEROPREC_BITS))


def _jacobi(x: float, c: float, n: float, alpha: float, beta: float) -> float:
    """Return mpmath's Jacobi polynomial, divided by its value at 1, at ``x - c/n^2`` rounded to a float as the formula
    rounds it."""
    with mpmath.workdps(MPMATH_DIGITS):
        value_at_argument = mpmath.jacobi(int(n), alpha, beta, mpmath.mpf(x - c / n**2), zeroprec=ZEROPREC_BITS)
        return float(value_at_argument / mpmath.jacobi(int(n), alpha, beta, 1))


def _gegenbauer(x: float, c: float, n: float, alpha: float) -> float:
    """Return the divided Gegenbauer polynomial at ``x - c/n^2``, as mpmath's divided Jacobi polynomial.

    mpmath's Gegenbauer polynomial is 0 everywhere at ``alpha = 0``, so it cannot be divided by its value at 1.
    """
    return _jacobi(x, c, n, alpha - 0.5, alpha - 0.5)


def _hermite(x: float, c: float, n: float) -> float:
    """Return mpmath's ``H_n``, divided by its norm ``sqrt(2^n * n! * sqrt(pi))``, at ``x - c`` rounded to a float as
    the formula rounds it."""
    with mpmath.workdps(MPMATH_DIGITS):
        norm = mpmath.sqrt(mpmath.mpf(2) ** int(n) * mpmath.factorial(int(n)) * mpmath.sqrt(mpmath.pi))
        return float(mpmath.hermite(int(n), mpmath.mpf(x - c), zeroprec=ZEROPREC_BITS) / norm)


def _laguerre(x: float, c: float, n: float) -> float:
    """Return mpmath's ``L_n(x - c)``, at the argument rounded to a float as the formula rounds it."""
    with mpmath.workdps(MPMATH_DIGITS):
        return float(mpmath.laguerre(int(n), 0, mpmath.mpf(x - c), zeroprec=ZEROPREC_BITS))


def _bernoulli(x: float, c: float, n: float, a: float, b: float) -> float:
    """Return mpmath's ``B_n(x - c)``."""
    with mpmath.workdps(MPMATH_DIGITS):
        return float(mpmath.bernpoly(int(n), mpmath.mpf(x) - mpmath.mpf(c)))


def _wilkinson(x: float, c: float, n: float) -> float:
    """Return the product over ``k = 1..n`` of ``(u - k)/k`` at ``u = x - c``, as mpmath's ``binomial(u - 1, n)``."""
    with mpmath.workdps(MPMATH_DIGITS):
        return float(mpmath.binomial(mpmath.mpf(x) - mpmath.mpf(c) - 1, int(n)))


def _second_wilkinson(x: float, c: float, n: float) -> float:
    """Return the product over ``k = 1..n`` of ``(x - 2^-(k + c))``, through mpmath's q-Pochhammer symbol.

    The product equals ``x^n`` times the product over ``k = 0..n-1`` of ``(1 - z*q^k)``, with ``z = 2^-(1 + c)/x`` and
    ``q = 1/2``, and that second product is the q-Pochhammer symbol.
    """
    with mpmath.workdps(MPMATH_DIGITS):
        x_exact = mpmath.mpf(x)
        z = mpmath.mpf(2) ** (-(1 + mpmath.mpf(c))) / x_exact
        return float(x_exact ** int(n) * mpmath.qp(z, mpmath.mpf(1) / 2, int(n)))


def _bernoulli_amplitude(n: float, a: float, b: float) -> float:
    """Return ``2*n!/(2*pi)^n``, the amplitude of ``B_n`` between its outermost real zeros."""
    return 2.0 * math.factorial(int(n)) / (2.0 * math.pi) ** n


def _value_range_ratio(formula, n: int) -> float:
    """Return the range of values of a formula whose only parameter is the degree, at degree `n` and ``c = 0``.

    The comment on `VALUE_RANGE_EXPONENT_LIMIT` in `helpers` defines the range of values: the largest absolute value on
    the interval divided by the lowest peak of the absolute value between 2 neighboring roots. The interval must hold at
    least 2 roots, so that at least 1 peak lies between 2 neighboring roots.
    """
    a, b = formula.interval_bounds(float(n))
    # 200 x-values per root, spaced evenly and, for a positive lower bound, also evenly in ``log(x)``, so that they also
    # sample the roots of `SecondWilkinsonPolynomial`, which lie closer together toward its lower bound
    n_x_values = 200 * (n + 1)
    x_values = np.linspace(a, b, n_x_values)
    if a > 0.0:
        x_values = np.union1d(x_values, np.geomspace(a, b, n_x_values))
    values = np.array([formula.parametrized_fun(float(x), 0.0, float(n)) for x in x_values])
    # an x-value at which the function is exactly 0 is dropped, so that a root on the grid still separates its 2
    # neighboring peaks
    values = values[values != 0.0]
    segments = np.split(np.abs(values), np.flatnonzero(np.diff(np.sign(values))) + 1)
    # the first and the last segment run from a bound to the nearest root, so they hold no peak between 2 roots
    lowest_peak = min(float(segment.max()) for segment in segments[1:-1])
    return float(np.abs(values).max()) / lowest_peak


# Each entry holds, for a named polynomial formula:
# - its number;
# - the function that gives the formula's value from mpmath;
# - the function that gives the scale of a candidate's values near its zeros, from its parameters.
#
# `test_every_formula_agrees_with_its_reference` scales its absolute tolerance by that scale. For a formula that is a
# product of factors, the scale is 0, so only the relative tolerance applies: its values span many orders of magnitude,
# and each is accurate relative to its own size.
NAMED_POLYNOMIAL_FORMULAS = [
    pytest.param((2, 1, 2, 1), _chebyshev_first_kind, lambda *params: 1.0, id="chebyshev_1st_kind"),
    pytest.param((2, 1, 2, 2), _chebyshev_second_kind, lambda *params: 1.0, id="chebyshev_2nd_kind"),
    pytest.param((2, 1, 2, 3), _legendre, lambda *params: 1.0, id="legendre"),
    pytest.param((2, 1, 2, 4), _gegenbauer, lambda *params: 1.0, id="gegenbauer"),
    pytest.param((2, 1, 2, 5), _jacobi, lambda *params: 1.0, id="jacobi"),
    pytest.param((2, 1, 2, 6), _hermite, lambda *params: 1.0, id="hermite"),
    pytest.param((2, 1, 2, 7), _laguerre, lambda *params: 1.0, id="laguerre"),
    pytest.param((2, 1, 2, 8), _bernoulli, _bernoulli_amplitude, id="bernoulli"),
    pytest.param((2, 1, 2, 9), _wilkinson, lambda *params: 0.0, id="wilkinson"),
    pytest.param((2, 1, 2, 10), _second_wilkinson, lambda *params: 0.0, id="second_wilkinson"),
]

# `test_every_formula_agrees_with_its_reference` compares a formula with its reference at those of these degrees
# that the formula sweeps.
COMPARED_DEGREES = (1.0, 2.0, 3.0, 8.0, 20.0, 21.0, 23.0, 31.0, 40.0, 45.0, 49.0, 51.0, 63.0, 129.0, 1000.0)

# `test_the_lower_bound_of_an_even_degree_lies_between_the_2_lowest_zeros` checks the interval rule at these Jacobi
# parameters: just above the excluded lower limit of ``alpha`` and ``beta``, at their upper limit, and at the upper
# limit of `GegenbauerPolynomial`, whose ``alpha`` is 0.5 higher than the Jacobi parameters.
NEAR_LOWER_LIMIT = f05_jacobi_polynomial.ALPHA_BETA_EXCLUSIVE_LOWER_LIMIT + 0.01
JACOBI_UPPER_LIMIT = f05_jacobi_polynomial.ALPHA_BETA_INCLUSIVE_UPPER_LIMIT
GEGENBAUER_UPPER_LIMIT = f04_gegenbauer_polynomial.ALPHA_INCLUSIVE_UPPER_LIMIT - 0.5


def test_the_parametrization_names_every_named_polynomial_formula():
    """`NAMED_POLYNOMIAL_FORMULAS` names exactly the formulas of the category "Named polynomials"."""
    # --- act --------------------------
    formula_numbers_in_category = {
        formula.number for formula in FormulaRegistry.formulas() if formula.number[:3] == (2, 1, 2)
    }

    # --- assert -----------------------
    assert {param.values[0] for param in NAMED_POLYNOMIAL_FORMULAS} == formula_numbers_in_category


@pytest.mark.parametrize("formula_number, reference_fun, abs_tolerance_scale_fun", NAMED_POLYNOMIAL_FORMULAS)
def test_the_interval_of_an_even_degree_leaves_out_1_zero(formula_number, reference_fun, abs_tolerance_scale_fun):
    """From the lower bound of the next odd degree's interval to an even degree's lower bound, the sign changes once."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)
    even_degree_candidates = [
        candidate for candidate in formula.build_all_candidates() if candidate.id.param_values[0] % 2 == 0
    ]
    n_steps = 25

    # --- act / assert -----------------
    for candidate in even_degree_candidates:
        # The interval of the next odd degree holds every zero of that degree, and its lower bound lies below every
        # zero of this even degree too.
        n, *other_params = candidate.id.param_values
        x_lowest = formula.interval_bounds(n + 1.0, *other_params)[0]
        x_values = [x_lowest + (candidate.a - x_lowest) * step / n_steps for step in range(n_steps + 1)]
        is_positive_per_x = [value > 0.0 for x in x_values if (value := candidate.xc_fun(x, 0.0)) != 0.0]
        n_sign_changes = sum(1 for before, after in itertools.pairwise(is_positive_per_x) if before != after)
        assert n_sign_changes == 1, candidate.id


@pytest.mark.parametrize("formula_number, reference_fun, abs_tolerance_scale_fun", NAMED_POLYNOMIAL_FORMULAS)
def test_every_formula_agrees_with_its_reference(formula_number, reference_fun, abs_tolerance_scale_fun):
    """At each degree of `COMPARED_DEGREES`, a formula equals its reference across the interval, for 3 values of c."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)
    compared_candidates = [
        candidate for candidate in formula.build_all_candidates() if candidate.id.param_values[0] in COMPARED_DEGREES
    ]

    # --- act / assert -----------------
    # Each formula sweeps only some of `COMPARED_DEGREES`; requiring 4 of them keeps a recipe change from leaving the
    # comparison with almost no degrees.
    assert len({candidate.id.param_values[0] for candidate in compared_candidates}) >= 4
    for candidate in compared_candidates:
        abs_tolerance = 1e-9 * abs_tolerance_scale_fun(*candidate.id.param_values)
        for x in np.linspace(candidate.a, candidate.b, 7):
            for c in (0.0, 0.4, -0.3):
                expected = reference_fun(float(x), c, *candidate.id.param_values)
                value = candidate.xc_fun(float(x), c)
                assert value == pytest.approx(expected, rel=1e-9, abs=abs_tolerance), (candidate.id, x, c)


@pytest.mark.parametrize("n", [2, 4, 6, 8, 16, 32, 64, 128, 1024])
@pytest.mark.parametrize(
    "alpha, beta",
    [
        pytest.param(NEAR_LOWER_LIMIT, NEAR_LOWER_LIMIT, id="both_near_the_lower_limit"),
        pytest.param(NEAR_LOWER_LIMIT, JACOBI_UPPER_LIMIT, id="alpha_near_the_lower_limit_beta_highest"),
        pytest.param(JACOBI_UPPER_LIMIT, NEAR_LOWER_LIMIT, id="alpha_highest_beta_near_the_lower_limit"),
        pytest.param(JACOBI_UPPER_LIMIT, JACOBI_UPPER_LIMIT, id="both_highest"),
        pytest.param(GEGENBAUER_UPPER_LIMIT, GEGENBAUER_UPPER_LIMIT, id="highest_alpha_of_the_gegenbauer_polynomial"),
    ],
)
def test_the_lower_bound_of_an_even_degree_lies_between_the_2_lowest_zeros(alpha, beta, n):
    """At the limits of the formulas' valid parameters, the interval rule holds for an even degree."""
    # --- arrange ----------------------
    zeros = np.sort(special.roots_jacobi(n, alpha, beta)[0])

    # --- act --------------------------
    a, b = named_polynomial_helpers.jacobi_interval_bounds(float(n), alpha, beta)

    # --- assert -----------------------
    assert zeros[0] < a < zeros[1]
    assert b == 1.0


@pytest.mark.parametrize(
    "formula_number, scipy_roots_fun, highest_valid_degree",
    [
        pytest.param((2, 1, 2, 6), special.roots_hermite, f06_hermite_polynomial.HIGHEST_VALID_DEGREE, id="hermite"),
        pytest.param((2, 1, 2, 7), special.roots_laguerre, f07_laguerre_polynomial.HIGHEST_VALID_DEGREE, id="laguerre"),
    ],
)
def test_the_interval_rule_holds_up_to_the_highest_valid_degree(formula_number, scipy_roots_fun, highest_valid_degree):
    """Up to its highest valid degree, a formula's interval holds every zero that scipy gives, except the lowest zero of
    an even degree, and its values at the bounds are finite."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)
    degrees = [2, 3, 4, 8, 16, 33, 64, 128, highest_valid_degree - 1, highest_valid_degree]

    # --- act / assert -----------------
    for n in degrees:
        zeros = np.sort(scipy_roots_fun(n)[0])
        a, b = formula.interval_bounds(float(n))
        values_at_bounds = [formula.bind_xc_fun((float(n),))(bound, 0.0) for bound in (a, b)]
        if n % 2 == 0:
            assert zeros[0] < a < zeros[1], n
        else:
            assert a < zeros[0], n
        assert zeros[-1] < b, n
        assert all(math.isfinite(value) for value in values_at_bounds), n


@pytest.mark.parametrize(
    "formula_number, highest_degree_within_limit",
    [
        pytest.param((2, 1, 2, 6), f06_hermite_polynomial.HIGHEST_SWEPT_DEGREE, id="hermite"),
        pytest.param((2, 1, 2, 7), f07_laguerre_polynomial.HIGHEST_SWEPT_DEGREE, id="laguerre"),
        pytest.param((2, 1, 2, 9), f09_wilkinson_polynomial.HIGHEST_SWEPT_DEGREE, id="wilkinson"),
        pytest.param(
            (2, 1, 2, 10),
            f10_second_wilkinson_polynomial.FIRST_DEGREE_BEYOND_VALUE_RANGE_LIMIT - 1,
            id="second_wilkinson",
        ),
    ],
)
def test_the_range_of_values_exceeds_its_limit_just_above_the_highest_degree_within_it(
    formula_number, highest_degree_within_limit
):
    """At ``c = 0``, the range of values is at most ``10^VALUE_RANGE_EXPONENT_LIMIT`` at the given degree, not the next.

    For the Second Wilkinson polynomial, the checked degree is the last one before its sweep exceeds the limit.
    """
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)
    limit = 10.0**named_polynomial_helpers.VALUE_RANGE_EXPONENT_LIMIT

    # --- act --------------------------
    ratio_at_degree = _value_range_ratio(formula, highest_degree_within_limit)
    ratio_at_next_degree = _value_range_ratio(formula, highest_degree_within_limit + 1)

    # --- assert -----------------------
    assert ratio_at_degree <= limit < ratio_at_next_degree


def test_every_real_zero_of_a_bernoulli_candidate_lies_well_inside_its_interval():
    """A Bernoulli candidate is positive from 0.25 below its upper bound to 3 above it, so no real zero lies there."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number((2, 1, 2, 8))

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        x_values = np.linspace(candidate.b - 0.25, candidate.b + 3.0, 60)
        for x in x_values:
            assert candidate.xc_fun(float(x), 0.0) > 0.0, (candidate.id, x)
