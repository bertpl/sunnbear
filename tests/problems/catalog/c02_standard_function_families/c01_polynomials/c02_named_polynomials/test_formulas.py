"""The intervals of the named polynomial formulas hold the documented zeros, and the associated Legendre and the
generalized Laguerre polynomial agree with mpmath where they are hardest to compute."""

import itertools
import math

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
from sunnbear._core.problems.core.taxonomy import FormulaTaxonomyNode
from tests.problems.helpers.fixed_test_problems import load_fixed_test_problems

from .mpmath_comparison_specs import (
    MPMATH_COMPARISON_SPECS,
    associated_legendre_in_mpmath,
    generalized_laguerre_in_mpmath,
)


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


# The interval of these formulas does not follow the rule that an even degree leaves out the lowest zero.
FORMULAS_WITHOUT_INTERVAL_RULE_FOR_EVEN_DEGREES = {(2, 1, 2, 8), (2, 1, 2, 11), (2, 1, 2, 12), (2, 1, 2, 13)}

# `test_the_lower_bound_of_an_even_degree_lies_between_the_2_lowest_zeros` checks the interval rule at these Jacobi
# parameters: just above the excluded lower limit of ``alpha`` and ``beta``, at their upper limit, and at the upper
# limit of `GegenbauerPolynomial`, whose ``alpha`` is 0.5 higher than the Jacobi parameters.
NEAR_LOWER_LIMIT = f05_jacobi_polynomial.ALPHA_BETA_EXCLUSIVE_LOWER_LIMIT + 0.01
JACOBI_UPPER_LIMIT = f05_jacobi_polynomial.ALPHA_BETA_INCLUSIVE_UPPER_LIMIT
GEGENBAUER_UPPER_LIMIT = f04_gegenbauer_polynomial.ALPHA_INCLUSIVE_UPPER_LIMIT - 0.5


def test_the_specs_name_every_named_polynomial_formula():
    """`MPMATH_COMPARISON_SPECS` names exactly the formulas of the category "Named polynomials"."""
    # --- act --------------------------
    formula_numbers_in_category = {
        formula.number for formula in FormulaRegistry.formulas() if formula.number[:3] == (2, 1, 2)
    }

    # --- assert -----------------------
    assert {spec.formula_number for spec in MPMATH_COMPARISON_SPECS} == formula_numbers_in_category


@pytest.mark.parametrize(
    "formula_number",
    [
        spec.formula_number
        for spec in MPMATH_COMPARISON_SPECS
        if spec.formula_number not in FORMULAS_WITHOUT_INTERVAL_RULE_FOR_EVEN_DEGREES
    ],
    ids=FormulaTaxonomyNode.format_number,
)
def test_the_interval_of_an_even_degree_leaves_out_1_zero(formula_number):
    """From the lower bound of the next odd degree's interval to an even degree's lower bound, the sign changes once."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)
    even_degree_candidates = [
        candidate for candidate in load_fixed_test_problems(formula) if candidate.id.param_values[0] % 2 == 0
    ]
    n_steps = 25

    # --- act / assert -----------------
    assert even_degree_candidates
    for candidate in even_degree_candidates:
        # The interval of the next odd degree holds every zero of that degree, and its lower bound lies below every
        # zero of this even degree too.
        n, *other_params = candidate.id.param_values
        x_lowest = formula.interval_bounds(n + 1.0, *other_params)[0]
        x_values = [x_lowest + (candidate.a - x_lowest) * step / n_steps for step in range(n_steps + 1)]
        is_positive_per_x = [value > 0.0 for x in x_values if (value := candidate.xc_fun(x, 0.0)) != 0.0]
        n_sign_changes = sum(1 for before, after in itertools.pairwise(is_positive_per_x) if before != after)
        assert n_sign_changes == 1, candidate.id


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
    "formula_number, scipy_roots_fun, highest_checked_degree",
    [
        pytest.param((2, 1, 2, 6), special.roots_hermite, 512, id="hermite"),
        pytest.param((2, 1, 2, 7), special.roots_laguerre, 256, id="laguerre"),
    ],
)
def test_the_interval_rule_holds_up_to_high_degrees(formula_number, scipy_roots_fun, highest_checked_degree):
    """Up to a degree far above that of any test problem, a formula's interval holds every zero that scipy gives, except
    the lowest zero of an even degree, and its values at the bounds are finite."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)
    degrees = [2, 3, 4, 8, 16, 33, 64, 128, highest_checked_degree - 1, highest_checked_degree]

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


@pytest.mark.parametrize("c", [0.0, 0.25, -0.25])
@pytest.mark.parametrize("n", [1.0, 1025.0])
@pytest.mark.parametrize(
    "m, distances",
    [
        (1.0, (2.0**-50, 2.0**-40, 2.0**-20)),
        (20.0, (2.0**-50, 2.0**-40, 2.0**-20)),
        (50.0, (2.0**-19, 2.0**-10)),  # closer to an end, the bound of an interval is not valid at this order
    ],
)
def test_the_associated_legendre_polynomial_agrees_with_mpmath_next_to_both_ends_of_the_domain(n, m, distances, c):
    """Down to an extremely small distance from -1 and from 1, the formula agrees with mpmath relative to its small
    value."""
    # --- arrange ----------------------
    params = (n, m, 0.5, 0.5)
    f = FormulaRegistry.formula_from_number((2, 1, 2, 11)).bind_xc_fun(params)

    # --- act / assert -----------------
    for distance in distances:
        for x in (-1.0 + distance, 1.0 - distance):
            expected = float(associated_legendre_in_mpmath(x, c, *params))
            assert f(x, c) == pytest.approx(expected, rel=1e-10, abs=0.0), x


@pytest.mark.parametrize(
    "n, alpha",
    [
        *((3, alpha) for alpha in (-0.9, 0.2, 5.0, 2.0**10, 2.0**20, 2.0**40)),
        *((129, alpha) for alpha in (-0.9, 0.2, 5.0, 2.0**10)),
        # at a larger alpha, the condition on the height of the waves limits the degree
        (45, 2.0**20),
        (27, 2.0**40),
    ],
)
def test_the_interval_of_the_generalized_laguerre_polynomial_holds_every_zero(n, alpha):
    """At ``reach = 1``, from the lowest to a high valid degree, every zero that scipy gives lies between the bounds."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number((2, 1, 2, 12))
    zeros = special.roots_genlaguerre(n, alpha)[0]

    # --- act --------------------------
    a, b = formula.interval_bounds(float(n), alpha, 1.0)

    # --- assert -----------------------
    assert len(zeros) == n
    assert a < min(zeros)
    assert max(zeros) < b


@pytest.mark.parametrize("c", [0.0, 0.4, -0.3])
@pytest.mark.parametrize(
    "n, alpha",
    [
        *((n, alpha) for n in (3.0, 45.0) for alpha in (2.0**4, 2.0**12, 2.0**20)),
        *((129.0, alpha) for alpha in (2.0**4, 2.0**12)),
        *((n, 2.0**40) for n in (3.0, 27.0)),
    ],
)
def test_the_generalized_laguerre_polynomial_agrees_with_mpmath_on_its_low_waves(n, alpha, c):
    """At a large ``alpha``, where the waves can be lower than 10^-100, the formula agrees with mpmath relative to its
    own size at x-values between the lowest and the highest zero."""
    # --- arrange ----------------------
    f = FormulaRegistry.formula_from_number((2, 1, 2, 12)).bind_xc_fun((n, alpha, 1.0))

    # --- act / assert -----------------
    # the zeros lie within a few times sqrt(alpha) of alpha
    for i in range(-3, 13):
        x = alpha + i * math.sqrt(alpha)
        expected = float(generalized_laguerre_in_mpmath(x, c, n, alpha, 1.0))
        assert f(x, c) == pytest.approx(expected, rel=1e-11, abs=0.0), x


def test_every_real_zero_of_a_bernoulli_candidate_lies_well_inside_its_interval():
    """A Bernoulli candidate is positive from 0.25 below its upper bound to 3 above it, so no real zero lies there."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number((2, 1, 2, 8))

    # --- act / assert -----------------
    for candidate in load_fixed_test_problems(formula):
        x_values = np.linspace(candidate.b - 0.25, candidate.b + 3.0, 60)
        for x in x_values:
            assert candidate.xc_fun(float(x), 0.0) > 0.0, (candidate.id, x)
