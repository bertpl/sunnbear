"""This formula is the Bernoulli polynomial of an odd degree with ``x`` shifted by ``c``, ``B_n(x - c)``."""

import math
from fractions import Fraction

from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamConditionsEnum,
    ParamProductGrid,
    ParamRecipe,
    ParamTupleValidity,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY

from .helpers import DEGREE_1_NOTE, is_valid_degree

# The degrees in `DEGREE_RANGES_WITH_INTERVALS` must not exceed this one, because `BERNOULLI_NUMBERS` holds the
# Bernoulli numbers up to this index only. A higher degree adds real zeros only slowly, about 1 per 4 degrees.
HIGHEST_VALID_DEGREE = 49
# Each entry holds the lowest and the highest degree of a recipe, the bounds ``a`` and ``b`` of the interval that the
# recipe gives to every odd degree between them, and the recipe's summary.
#
# A summary states the largest number of roots over its entry's degrees, so a change to those degrees needs the same
# change to the summary.
DEGREE_RANGES_WITH_INTERVALS = (
    (
        1.0,
        23.0,
        -1.5,
        2.5,
        "Low degrees, with up to 9 roots, on the narrowest interval of this formula's 3 recipes.",
    ),
    (
        25.0,
        39.0,
        -2.5,
        3.5,
        "Medium degrees, with up to 13 roots, on the middle-sized interval of this formula's 3 recipes. Test problems "
        "tend to get easier toward the higher of these degrees.",
    ),
    (
        41.0,
        49.0,
        -3.5,
        4.5,
        "High degrees, with up to 15 roots, on the widest interval of this formula's 3 recipes. Most of the hardest "
        "test problems of this formula are here.",
    ),
)


class BernoulliPolynomialParamConditions(ParamConditionsEnum):
    """`BernoulliPolynomialParamConditions` holds the conditions on the parameters of `BernoulliPolynomial`."""

    N_IS_ODD_INTEGER_IN_RANGE = r"$\param{n}$ is an odd integer from 3 to 49"
    INTERVAL_IS_CENTERED_AT_ONE_HALF = r"$\param{a} < 0.5 < \param{b}$ and $\param{a} + \param{b} = 1$"


class BernoulliPolynomial(Formula):
    """`BernoulliPolynomial` is ``B_n(x - c)`` on ``[a, b]``, with ``B_n`` the Bernoulli polynomial of an odd degree.

    Between its outermost real zeros, ``B_n`` is close to a sine whose zeros lie 0.5 apart and whose amplitude is the
    same everywhere. Beyond those zeros it grows as ``x^n``.

    - ``n`` is the degree, an odd integer from 3 to `HIGHEST_VALID_DEGREE`.
    - ``a`` and ``b`` are the bounds of the interval, which lie equally far from 0.5, so that ``a + b = 1``.

    The interval is a parameter because no closed-form expression gives it: most zeros of ``B_n`` are complex, and
    the number of real zeros does not grow steadily with ``n``, so the largest real zero does not either.

    Each recipe therefore gives 1 interval to a range of degrees, and the interval is wide enough to hold every real
    zero of each degree in that range.

    Only an odd ``n`` is valid. ``B_n(1 - x) = (-1)^n * B_n(x)``, so on an interval around 0.5 an odd degree has
    opposite signs at the 2 bounds, while an even degree has the same sign at both.

    ``c`` shifts ``x`` by ``c`` itself, not by ``c/n^2`` as in the formulas whose polynomials are orthogonal on
    ``[-1, 1]``, because the zeros lie 0.5 apart for every ``n``.

    References:
        - NIST Digital Library of Mathematical Functions, §24.2(i), for the definition. https://dlmf.nist.gov/24.2
        - NIST Digital Library of Mathematical Functions, §24.4(i) and §24.4(ii), for the difference equation and the
          symmetry. https://dlmf.nist.gov/24.4
        - NIST Digital Library of Mathematical Functions, §24.12(i), for the real zeros. https://dlmf.nist.gov/24.12
    """

    number = (2, 1, 2, 8)
    name = "Bernoulli polynomial"
    stable_id = "p2juckhh"
    param_names = ("n", "a", "b")
    param_conditions = (BernoulliPolynomialParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, n: float, a: float, b: float) -> float:
        """Evaluate ``B_n(u)`` at ``u = x - c`` from the polynomial's values on ``[0, 1)``.

        Evaluating ``B_n(u) = sum over k = 0..n of binomial(n, k)*B_k*u^(n-k)`` at ``u`` itself loses accuracy near
        the zeros as ``n`` and ``abs(u)`` grow, because its terms cancel.

        The terms cancel far less on ``[0, 1)``, so the function evaluates the sum only there, and reaches every other
        ``u`` through 2 identities: a reflection about 0.5, and steps of 1 along x.
        """
        degree = int(n)
        u = x - c
        # B_n(1 - u) = -B_n(u) for an odd n, which maps a u below 0.5 to one above it.
        if u < 0.5:
            u = 1.0 - u
            sign = -1.0
        else:
            sign = 1.0
        # u is at least 0.5 here, so int(u) is its whole part.
        n_whole_steps = int(u)
        t = u - n_whole_steps
        # Horner's rule evaluates the sum at t, which lies in [0, 1).
        value = 0.0
        binomial = 1.0
        for k in range(degree + 1):
            value = value * t + binomial * BERNOULLI_NUMBERS[k]
            binomial = binomial * (degree - k) / (k + 1)
        # B_n(z + 1) = B_n(z) + n*z^(n-1) takes the value from t to u, 1 whole step at a time.
        for step in range(n_whole_steps):
            value += degree * (t + step) ** (degree - 1)
        return sign * value

    def interval_bounds(self, n: float, a: float, b: float) -> tuple[float, float]:
        """Return the interval ``[a, b]``, which the parameters give."""
        return (a, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 1 recipe per entry of `DEGREE_RANGES_WITH_INTERVALS`: its odd degrees, on its interval.

        Each interval has half-integer bounds, and in every candidate the largest real zero lies at least 0.25 inside
        the upper bound. `[-1.5, 2.5]` would lose that margin at degree 25, and `[-2.5, 3.5]` at degree 41, which is
        where the next interval takes over.
        """
        return tuple(
            ParamProductGrid(
                axes=(
                    ParamAxis("n", lowest_degree, highest_degree, 2.0),
                    ParamAxis("a", a, a, 1.0),
                    ParamAxis("b", b, b, 1.0),
                ),
                summary=summary,
            )
            for lowest_degree, highest_degree, a, b, summary in DEGREE_RANGES_WITH_INTERVALS
        )

    def check_param_tuple_validity(self, n: float, a: float, b: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = BernoulliPolynomialParamConditions
        if not (is_valid_degree(n) and n <= HIGHEST_VALID_DEGREE and int(n) % 2 == 1):
            return ParamTupleValidity.new_invalid(conditions.N_IS_ODD_INTEGER_IN_RANGE)
        elif not (a < 0.5 < b and a + b == 1.0):
            return ParamTupleValidity.new_invalid(conditions.INTERVAL_IS_CENTERED_AT_ONE_HALF)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        # B_3(u) = u^3 - 1.5*u^2 + 0.5*u
        FormulaTestCase.value(params={"n": 3.0, "a": -1.5, "b": 2.5}, x=0.75, c=0.0, expected=-0.046875),
        # c shifts x to u = 0.75
        FormulaTestCase.value(params={"n": 3.0, "a": -1.5, "b": 2.5}, x=1.0, c=0.25, expected=-0.046875),
        # 2 whole steps above [0, 1): B_3(2.5) = 15.625 - 9.375 + 1.25
        FormulaTestCase.value(params={"n": 3.0, "a": -1.5, "b": 2.5}, x=2.5, c=0.0, expected=7.5),
        # below 0.5: B_3(-1.5) = -B_3(2.5)
        FormulaTestCase.value(params={"n": 3.0, "a": -1.5, "b": 2.5}, x=-1.5, c=0.0, expected=-7.5),
        FormulaTestCase.invalid(params={"n": 2.5, "a": -1.5, "b": 2.5}),  # degree that is not an integer
        FormulaTestCase.invalid(params={"n": 4.0, "a": -1.5, "b": 2.5}),  # even degree
        FormulaTestCase.invalid(params={"n": 1.0, "a": -1.5, "b": 2.5}),  # degree 1, a straight line
        FormulaTestCase.invalid(params={"n": 51.0, "a": -3.5, "b": 4.5}),  # degree above the highest one
        FormulaTestCase.invalid(params={"n": 3.0, "a": -1.5, "b": 3.0}),  # interval that is not centered on 0.5
        FormulaTestCase.interval_bounds(params={"n": 3.0, "a": -1.5, "b": 2.5}, expected=(-1.5, 2.5)),
    )


# ==================================================================================================
#  Helpers
# ==================================================================================================
def _compute_bernoulli_numbers(highest_index: int) -> tuple[float, ...]:
    """Return the Bernoulli numbers ``B_0`` to ``B_highest_index``, with ``B_1 = -1/2``.

    The numbers follow in exact arithmetic from ``sum over k = 0..m of binomial(m + 1, k)*B_k = 0`` for every ``m`` of
    at least 1, and are rounded to floats at the end.
    """
    numbers = [Fraction(1)]
    for m in range(1, highest_index + 1):
        sum_of_lower_terms = sum((math.comb(m + 1, k) * numbers[k] for k in range(m)), start=Fraction(0))
        numbers.append(-sum_of_lower_terms / (m + 1))
    return tuple(float(number) for number in numbers)


# `BernoulliPolynomial.parametrized_fun` reads this table as a global, because numba compiles that function without
# its class.
BERNOULLI_NUMBERS = _compute_bernoulli_numbers(HIGHEST_VALID_DEGREE)


# ==================================================================================================
#  Presentation
# ==================================================================================================
class BernoulliPolynomialPresentation(FormulaPresentation, formula=BernoulliPolynomial):
    """This class declares what a reader sees of `BernoulliPolynomial`."""

    param_presentations = (
        ParamPresentation("n", latex_symbol="n"),
        ParamPresentation("a", latex_symbol="a"),
        ParamPresentation("b", latex_symbol="b"),
    )
    expression = r"B_{\param{n}}(\x - \c)"
    interval = r"[\param{a}, \param{b}]"
    summary = "The Bernoulli polynomial of an odd degree, close to a sine between its outermost real roots."
    notes = (DEGREE_1_NOTE,)
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
