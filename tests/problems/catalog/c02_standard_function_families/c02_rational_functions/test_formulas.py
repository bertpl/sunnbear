"""The rational functions agree with mpmath, change sign where their docstrings say, and keep their precision next to
their roots."""

import itertools
import math
from collections.abc import Callable

import mpmath
import pytest

from sunnbear._core.problems.core import FormulaRegistry
from tests.problems.helpers.recipe_candidates import first_middle_and_last_candidate_per_recipe

# mpmath computes the reference values with this many decimal digits.
MPMATH_DIGITS = 60


# ==================================================================================================
#  Secular equation
# ==================================================================================================
@pytest.mark.parametrize("c", [0.0, 0.01])
def test_secular_equation_agrees_with_mpmath(c):
    """`SecularEquation` agrees with its sum in mpmath, to within a few ulps of the sum of the terms' magnitudes."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number((2, 2, 1))

    # --- act / assert -----------------
    for candidate in first_middle_and_last_candidate_per_recipe(formula):
        n, w, a, b = candidate.id.param_values
        for x in (a, math.sqrt(a * b), 0.3 * a + 0.7 * b, b):
            with mpmath.workdps(MPMATH_DIGITS):
                poles = [mpmath.mpf(0), *(i + mpmath.mpf(2) ** -60 for i in range(1, int(n)))]
                terms = [mpmath.mpf(1), mpmath.mpf(c), *(mpmath.mpf(w) / (pole - mpmath.mpf(x)) for pole in poles)]
                expected = float(mpmath.fsum(terms))
                sum_of_magnitudes = float(mpmath.fsum(abs(term) for term in terms))
            assert abs(candidate.xc_fun(x, c) - expected) <= 8 * math.ulp(sum_of_magnitudes), (candidate.id, x)


def test_secular_equation_is_finite_at_the_integers_and_changes_sign_right_after_them():
    """At every integer inside the interval, `SecularEquation` is finite and positive, and at the next float it is
    negative, because the pole next to that integer lies between those 2 floats."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number((2, 2, 1))
    candidates = [candidate for candidate in formula.build_all_candidates() if candidate.b > 1.0]

    # --- act / assert -----------------
    assert len(candidates) == 208  # the recipe across poles
    for candidate in candidates:
        for i in range(1, math.ceil(candidate.b)):
            value_at_integer = candidate.xc_fun(float(i), 0.0)
            assert math.isfinite(value_at_integer), (candidate.id, i)
            assert value_at_integer > 0.0, (candidate.id, i)
            assert candidate.xc_fun(math.nextafter(i, math.inf), 0.0) < 0.0, (candidate.id, i)


# ==================================================================================================
#  Rational Chebyshev function
# ==================================================================================================
@pytest.mark.parametrize("n", [1.0, 3.0, 15.0, 65.0])
@pytest.mark.parametrize("c", [0.0, 0.25])
def test_rational_chebyshev_function_agrees_with_mpmath(n, c):
    """`RationalChebyshevFunction` agrees with mpmath's Chebyshev polynomial of ``(u - 1)/(u + 1)`` to within 1e-13."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number((2, 2, 2))
    f = formula.bind_xc_fun((n, 2.0**20))

    # --- act / assert -----------------
    for x in (0.0, 1e-6, 0.01, 0.7, 1.0, 5.0, 300.0, 1e5, 2.0**20):
        with mpmath.workdps(MPMATH_DIGITS):
            u = mpmath.mpf(x) / (1 + mpmath.mpf(c))
            expected = float(mpmath.chebyt(int(n), (u - 1) / (u + 1)))
        assert f(x, c) == pytest.approx(expected, rel=0.0, abs=1e-13), x


@pytest.mark.parametrize("n", [15.0, 1025.0, 2.0**20 + 1.0])
def test_rational_chebyshev_function_agrees_with_mpmath_next_to_u_equal_to_1(n):
    """On both sides of ``u = 1``, where the 2 forms of `RationalChebyshevFunction` meet, the function agrees with
    mpmath to within the rounding error of the cosine's argument, which grows with ``n``."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number((2, 2, 2))
    f = formula.bind_xc_fun((n, 2.0**60))

    # --- act / assert -----------------
    for x in (1.0 - 1e-6, math.nextafter(1.0, 0.0), 1.0, math.nextafter(1.0, 2.0), 1.0 + 1e-6):
        with mpmath.workdps(MPMATH_DIGITS):
            expected = float(-mpmath.cos(2 * int(n) * mpmath.atan(mpmath.sqrt(mpmath.mpf(x)))))
        assert f(x, 0.0) == pytest.approx(expected, rel=0.0, abs=4.0 * n * math.ulp(1.0)), x


@pytest.mark.parametrize("n", [15.0, 1025.0, 2.0**20 + 1.0])
def test_rational_chebyshev_function_agrees_with_mpmath_next_to_its_last_root(n):
    """Next to its last root, `RationalChebyshevFunction` agrees with mpmath to within 1e-14 at every ``n``.

    The form ``-cos(2*n*atan(sqrt(u)))`` would fail at the largest ``n``, because ``atan(sqrt(u))`` rounds to the same
    float for many neighboring values of x there.
    """
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number((2, 2, 2))
    f = formula.bind_xc_fun((n, 2.0**60))
    last_root = math.tan(math.pi / (4.0 * n)) ** -2

    # --- act / assert -----------------
    for relative_distance in (-1e-3, -1e-12, 0.0, 1e-12, 1e-3):
        x = last_root * (1.0 + relative_distance)
        with mpmath.workdps(MPMATH_DIGITS):
            expected = float(-mpmath.cos(2 * int(n) * mpmath.atan(mpmath.sqrt(mpmath.mpf(x)))))
        assert f(x, 0.0) == pytest.approx(expected, rel=0.0, abs=1e-14), relative_distance


def test_rational_chebyshev_function_changes_sign_n_times():
    """At ``c = 0``, `RationalChebyshevFunction` changes sign ``n`` times on its interval."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number((2, 2, 2))
    # a larger n would make the test slow
    candidates = [candidate for candidate in formula.build_all_candidates() if candidate.id.param_values[0] <= 1025.0]

    # --- act / assert -----------------
    for candidate in candidates:
        n = int(candidate.id.param_values[0])
        # use the bounds and the extrema between the roots, so that 1 root lies between every 2 neighboring x-values
        x_values = [candidate.a, *(math.tan(0.5 * math.pi * k / n) ** 2 for k in range(1, n)), candidate.b]
        signs = [math.copysign(1.0, candidate.xc_fun(x, 0.0)) for x in x_values]
        n_sign_changes = sum(1 for sign_before, sign_after in itertools.pairwise(signs) if sign_before != sign_after)
        assert n_sign_changes == n, candidate.id


# ==================================================================================================
#  Serpentine curve and Runge's function
# ==================================================================================================
def _serpentine(x: mpmath.mpf) -> mpmath.mpf:
    """Return the serpentine ``x/(1 + x^2)``."""
    return x / (1 + x**2)


def _runges_function(x: mpmath.mpf) -> mpmath.mpf:
    """Return Runge's function ``1/(1 + 25*x^2)``."""
    return 1 / (1 + 25 * x**2)


@pytest.mark.parametrize("c", [0.0, 2.0**-30])
@pytest.mark.parametrize(
    "formula_number", [pytest.param((2, 2, 3), id="serpentine_curve"), pytest.param((2, 2, 4), id="runges_function")]
)
def test_curve_minus_its_value_at_the_root_changes_sign_next_to_the_root(formula_number, c):
    """On each side of its root, at a distance of ``2^-44`` times the interval's width, every candidate is nonzero, with
    the same sign as at the bound on that side."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        root = candidate.id.param_values[0] + c
        # bisection's 40 evaluations narrow the interval to 2^-40 of its width, and this distance is 1/16 of that
        distance = (candidate.b - candidate.a) * 2.0**-44
        sign_at_a = math.copysign(1.0, candidate.xc_fun(candidate.a, 0.0))
        assert sign_at_a * candidate.xc_fun(root - distance, c) > 0.0, candidate.id
        assert sign_at_a * candidate.xc_fun(root + distance, c) < 0.0, candidate.id


@pytest.mark.parametrize("c", [0.0, 0.01])
@pytest.mark.parametrize(
    "formula_number, curve",
    [
        pytest.param((2, 2, 3), _serpentine, id="serpentine_curve"),
        pytest.param((2, 2, 4), _runges_function, id="runges_function"),
    ],
)
def test_curve_minus_its_value_at_the_root_agrees_with_mpmath(
    formula_number, curve: Callable[[mpmath.mpf], mpmath.mpf], c
):
    """The formula is within a relative 1e-13 of the difference of 2 values of the curve in mpmath, also at ``10^-9``
    from the root."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)

    # --- act / assert -----------------
    for candidate in first_middle_and_last_candidate_per_recipe(formula):
        a, b, r = candidate.a, candidate.b, candidate.id.param_values[0]
        root = r + c
        for x in (a, 0.5 * (a + root), root - 1e-9, root + 1e-9, 0.5 * (root + b), b):
            with mpmath.workdps(MPMATH_DIGITS):
                expected = float(curve(mpmath.mpf(x) - mpmath.mpf(c)) - curve(mpmath.mpf(r)))
            assert candidate.xc_fun(x, c) == pytest.approx(expected, rel=1e-13, abs=0.0), (candidate.id, x)


def test_serpentine_curve_param_conditions_leave_1_root_in_the_interval():
    """On a grid of parameter values, the parameter conditions of `SerpentineCurve` accept exactly the tuples for
    which the function has 1 sign left of the root and the opposite sign right of it, at ``c = 0``."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number((2, 2, 3))
    n_x_values_per_side = 400

    # --- act / assert -----------------
    for r, d1, d2 in itertools.product((-3.0, -0.3, 0.0, 0.3, 1.0, 3.0), (0.1, 1.0, 5.0), (0.1, 1.0, 5.0)):
        f = formula.bind_xc_fun((r, d1, d2))
        shares = [i / n_x_values_per_side for i in range(1, n_x_values_per_side + 1)]
        signs_left = {math.copysign(1.0, f(r - share * d1, 0.0)) for share in shares}
        signs_right = {math.copysign(1.0, f(r + share * d2, 0.0)) for share in shares}
        has_sign_change_only_at_root = len(signs_left) == len(signs_right) == 1 and signs_left != signs_right
        assert formula.is_param_tuple_valid(r, d1, d2) == has_sign_change_only_at_root, (r, d1, d2)


# ==================================================================================================
#  Hyperbola
# ==================================================================================================
@pytest.mark.parametrize("c", [0.0, 0.01, -0.5])
def test_hyperbola_agrees_with_mpmath(c):
    """`Hyperbola` is within a few ulps of its expression in mpmath, at both bounds, next to the root and next to the
    pole."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number((2, 2, 5))

    # --- act / assert -----------------
    for candidate in first_middle_and_last_candidate_per_recipe(formula):
        d, b = candidate.id.param_values
        for x in (-1.0, -1.0 + 2.0**-40, 0.5 * (c - 1.0), c - 1e-9, c, c + 1e-9, 0.5 * b, b):
            with mpmath.workdps(MPMATH_DIGITS):
                w = 1 / (1 + mpmath.mpf(d))
                expected = float((mpmath.mpf(x) - mpmath.mpf(c)) / (1 + w * mpmath.mpf(x)))
            assert candidate.xc_fun(x, c) == pytest.approx(expected, rel=1e-15, abs=0.0), (candidate.id, x)
