"""This formula is the Laguerre polynomial with ``x`` shifted by ``c``, ``L_n(x - c)``."""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamConditionsEnum, ParamRecipe, ParamTupleValidity
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY

from .helpers import DEGREE_1_NOTE, degree_sweep_within_value_range_limit, interval_by_parity_latex, is_valid_degree

# The sweep ends at the highest degree within the category's limit on the range of values, `VALUE_RANGE_EXPONENT_LIMIT`.
HIGHEST_SWEPT_DEGREE = 23


class LaguerrePolynomialParamConditions(ParamConditionsEnum):
    """`LaguerrePolynomialParamConditions` holds the conditions on the parameters of `LaguerrePolynomial`."""

    N_IS_INTEGER_OF_AT_LEAST_2 = r"$\param{n}$ is an integer of at least 2"


class LaguerrePolynomial(Formula):
    """`LaguerrePolynomial` is ``L_n(x - c)``, with ``L_n`` the Laguerre polynomial.

    ``n`` is the degree, an integer of at least 2. The function has ``n`` zeros in its interval for
    an odd ``n``, and ``n - 1`` for an even ``n``.

    The zeros lie between 0 and ``4*n + 2``, and the 2 ends of that interval are unlike each other:

    - next to 0, the zeros lie about ``1/n`` apart and the amplitude stays below 1;
    - toward ``4*n + 2``, the zeros spread out and the amplitude grows about as ``exp(x/2)``.

    ``c`` shifts ``x`` by ``c`` itself, not by ``c/n^2`` as in the formulas whose polynomials are orthogonal on
    ``[-1, 1]``. The calibrated range of ``c`` then differs between an odd and an even ``n``:

    - for an odd ``n``, ``c`` can shift the function far to the right, where the zeros lie far apart, and only a
      little to the left, where the lowest zero lies close to the lower bound 0;
    - for an even ``n``, the lower bound lies between 2 of the close zeros next to 0, which limits the shift in both
      directions.

    The polynomial is not divided by a constant, because its amplitude next to 0 already stays below 1:
    ``L_n(0) = 1`` for every ``n``.

    References:
        - NIST Digital Library of Mathematical Functions, §18.3, for the definition. https://dlmf.nist.gov/18.3
        - NIST Digital Library of Mathematical Functions, §18.9(i), for the recurrence. https://dlmf.nist.gov/18.9
        - NIST Digital Library of Mathematical Functions, §18.16(iv), for the zeros. https://dlmf.nist.gov/18.16
    """

    number = (2, 1, 2, 7)
    name = "Laguerre polynomial"
    stable_id = "s0gukqie"
    param_names = ("n",)
    param_conditions = (LaguerrePolynomialParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, n: float) -> float:
        """Evaluate ``L_n(u)`` at ``u = x - c`` by ``(k + 1)*L_(k+1)(u) = (2*k + 1 - u)*L_k(u) - k*L_(k-1)(u)``.

        The recurrence takes ``n`` steps and holds for every ``x``.
        """
        u = x - c
        value_previous = 0.0
        value = 1.0
        for k in range(int(n)):
            value_previous, value = value, ((2 * k + 1 - u) * value - k * value_previous) / (k + 1)
        return value

    def interval_bounds(self, n: float) -> tuple[float, float]:
        """Return the interval that holds every zero for an odd ``n``, and every zero but the lowest for an even ``n``.

        Every zero lies inside ``[0, 4*n + 2]``, which is the interval for an odd ``n``.

        The lower bound for an even ``n`` lies between the 2 lowest zeros, which lie near ``j_1^2/(4*n + 2)`` and
        ``j_2^2/(4*n + 2)``, with ``j_1`` and ``j_2`` the first 2 positive zeros of the Bessel function of order 0.

        McMahon's approximation puts the midpoint of ``j_1`` and ``j_2`` at ``1.25*pi``, so the lower bound is
        ``(1.25*pi)^2/(4*n + 2)``.

        That rule is an approximation; the tests check it at sampled degrees, including
        degrees far above `HIGHEST_SWEPT_DEGREE`.
        """
        upper_bound = 4.0 * n + 2.0
        if int(n) % 2 == 1:
            return (0.0, upper_bound)
        else:
            return ((1.25 * math.pi) ** 2 / upper_bound, upper_bound)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the recipe that sweeps every degree from 1 to `HIGHEST_SWEPT_DEGREE`.

        A higher degree mainly widens the range of values between the 2 ends of the interval, and a wide range of
        values is not the purpose of this formula, so the sweep ends at the category's limit on the range of values,
        `VALUE_RANGE_EXPONENT_LIMIT`.
        """
        return (degree_sweep_within_value_range_limit(HIGHEST_SWEPT_DEGREE),)

    def check_param_tuple_validity(self, n: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = LaguerrePolynomialParamConditions
        if not is_valid_degree(n):
            return ParamTupleValidity.new_invalid(conditions.N_IS_INTEGER_OF_AT_LEAST_2)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"n": 2.0}, x=1.0, c=0.0, expected=-0.5),  # L_2(u) = (u^2 - 4*u + 2)/2
        FormulaTestCase.value(params={"n": 2.0}, x=1.5, c=0.5, expected=-0.5),  # c shifts x to u = 1
        FormulaTestCase.value(params={"n": 3.0}, x=0.0, c=0.0, expected=1.0),  # L_n(0) = 1
        FormulaTestCase.invalid(params={"n": 2.5}),  # degree that is not an integer
        FormulaTestCase.invalid(params={"n": 1.0}),  # degree 1, a straight line
        FormulaTestCase.interval_bounds(params={"n": 3.0}, expected=(0.0, 14.0)),
        FormulaTestCase.interval_bounds(params={"n": 2.0}, expected=((1.25 * math.pi) ** 2 / 10.0, 10.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class LaguerrePolynomialPresentation(FormulaPresentation, formula=LaguerrePolynomial):
    """This class declares what a reader sees of `LaguerrePolynomial`."""

    param_presentations = (ParamPresentation("n", latex_symbol="n"),)
    expression = r"L_{\param{n}}(\x - \c)"
    interval = interval_by_parity_latex(
        r"[0, 4 \param{n} + 2]", r"\left[\frac{(1.25 \pi)^2}{4 \param{n} + 2}, 4 \param{n} + 2\right]"
    )
    summary = "The Laguerre polynomial, whose lowest roots lie close together and whose highest roots lie far apart."
    notes = (DEGREE_1_NOTE,)
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
