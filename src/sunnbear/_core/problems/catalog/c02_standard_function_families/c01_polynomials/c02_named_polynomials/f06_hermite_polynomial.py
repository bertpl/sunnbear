"""This formula is the Hermite polynomial, divided by its norm, with ``x`` shifted by ``c``."""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamConditionsEnum, ParamRecipe, ParamTupleValidity
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY

from .helpers import DEGREE_1_NOTE, degree_sweep_within_value_range_limit, interval_by_parity_latex, is_valid_degree

# The sweep ends at the highest degree within the category's limit on the range of values, `VALUE_RANGE_EXPONENT_LIMIT`.
HIGHEST_SWEPT_DEGREE = 45
# The lower bound of an even degree's interval uses this factor: ``2^(-1/3)`` times the mean of 2.338 and 4.088, the
# absolute values of the first 2 zeros of the Airy function Ai.
LOWEST_ZEROS_AIRY_FACTOR = 2.55


class HermitePolynomialParamConditions(ParamConditionsEnum):
    """`HermitePolynomialParamConditions` holds the conditions on the parameters of `HermitePolynomial`."""

    N_IS_INTEGER_OF_AT_LEAST_2 = r"$\param{n}$ is an integer of at least 2"


class HermitePolynomial(Formula):
    """`HermitePolynomial` is ``H_n(x - c)/sqrt(2^n * n! * sqrt(pi))``, with ``H_n`` the Hermite polynomial.

    ``H_n`` is the physicists' Hermite polynomial, whose weight is ``exp(-x^2)``. The probabilists' Hermite polynomial
    is the same function with ``x`` scaled by ``sqrt(2)``, so it has no formula of its own.

    ``n`` is the degree, an integer of at least 2. The function has ``n`` zeros in its interval for
    an odd ``n``, and ``n - 1`` for an even ``n``.

    The zeros lie inside ``[-sqrt(2*n + 1), sqrt(2*n + 1)]``, about ``pi/sqrt(2*n)`` apart in the middle. The
    amplitude grows about as ``exp(x^2/2)`` from the middle to the bounds, which is far faster than in the formulas
    whose polynomials are orthogonal on ``[-1, 1]``.

    The polynomial is divided by ``sqrt(2^n * n! * sqrt(pi))``, its norm under the weight ``exp(-x^2)``. The amplitude
    in the middle of the interval is then below 1 for every ``n``, while that of ``H_n`` itself grows with the norm.
    The division moves no zero, because it only scales the function.

    ``c`` shifts ``x`` by ``c`` itself, not by ``c/n^2`` as in the formulas whose polynomials are orthogonal on
    ``[-1, 1]``: the zeros next to the bounds lie about ``n^(-1/6)`` apart, so the calibrated range of ``c`` narrows
    only slowly as ``n`` grows.

    References:
        - NIST Digital Library of Mathematical Functions, §18.3, for the definition and the norm. https://dlmf.nist.gov/18.3
        - NIST Digital Library of Mathematical Functions, §18.9(i), for the recurrence. https://dlmf.nist.gov/18.9
        - NIST Digital Library of Mathematical Functions, §18.16(v), for the zeros. https://dlmf.nist.gov/18.16
    """

    number = (2, 1, 2, 6)
    name = "Hermite polynomial"
    stable_id = "b4ckkj3v"
    param_names = ("n",)
    param_conditions = (HermitePolynomialParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, n: float) -> float:
        """Evaluate ``h_n(u)`` at ``u = x - c``, with ``h_k(u) = H_k(u)/sqrt(2^k * k! * sqrt(pi))``.

        The recurrence is ``h_(k+1)(u) = sqrt(2/(k + 1))*u*h_k(u) - sqrt(k/(k + 1))*h_(k-1)(u)``, which follows from
        the recurrence of ``H_k`` and its norm. The recurrence takes ``n`` steps and holds for every ``x``.
        """
        u = x - c
        h_previous = 0.0
        h = math.pi**-0.25
        for k in range(int(n)):
            h_previous, h = h, math.sqrt(2.0 / (k + 1)) * u * h - math.sqrt(k / (k + 1)) * h_previous
        return h

    def interval_bounds(self, n: float) -> tuple[float, float]:
        """Return the interval that holds every zero for an odd ``n``, and every zero but the lowest for an even ``n``.

        Every zero lies inside ``[-sqrt(2*n + 1), sqrt(2*n + 1)]``, which is the interval for an odd ``n``.

        The lower bound for an even ``n`` lies between the 2 lowest zeros, which lie near
        ``-(sqrt(2*n + 1) - 2^(-1/3)*abs(a_k)*(2*n + 1)^(-1/6))``, with ``a_k``, for ``k`` = 1 and 2, the first 2 zeros
        of the Airy function Ai. The lower bound is that expression with the mean of ``abs(a_1)`` and
        ``abs(a_2)`` in place of ``abs(a_k)``.

        That rule is an approximation; the tests check it at sampled degrees, including
        degrees far above `HIGHEST_SWEPT_DEGREE`.
        """
        upper_bound = math.sqrt(2.0 * n + 1.0)
        if int(n) % 2 == 1:
            return (-upper_bound, upper_bound)
        else:
            return (-(upper_bound - LOWEST_ZEROS_AIRY_FACTOR * (2.0 * n + 1.0) ** (-1.0 / 6.0)), upper_bound)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the recipe that sweeps every degree from 1 to `HIGHEST_SWEPT_DEGREE`.

        A higher degree mainly widens the range of values between the middle of the interval and its bounds, and a
        wide range of values is not the purpose of this formula, so the sweep ends at the category's limit on the range
        of values, `VALUE_RANGE_EXPONENT_LIMIT`.
        """
        return (degree_sweep_within_value_range_limit(HIGHEST_SWEPT_DEGREE),)

    def check_param_tuple_validity(self, n: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = HermitePolynomialParamConditions
        if not is_valid_degree(n):
            return ParamTupleValidity.new_invalid(conditions.N_IS_INTEGER_OF_AT_LEAST_2)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        # h_2(u) = (4*u^2 - 2)/sqrt(8*sqrt(pi))
        FormulaTestCase.value(params={"n": 2.0}, x=1.0, c=0.0, expected=2.0 / math.sqrt(8.0 * math.sqrt(math.pi))),
        # c shifts x to u = 1
        FormulaTestCase.value(params={"n": 2.0}, x=1.5, c=0.5, expected=2.0 / math.sqrt(8.0 * math.sqrt(math.pi))),
        FormulaTestCase.invalid(params={"n": 2.5}),  # degree that is not an integer
        FormulaTestCase.invalid(params={"n": 1.0}),  # degree 1, a straight line
        FormulaTestCase.interval_bounds(params={"n": 3.0}, expected=(-math.sqrt(7.0), math.sqrt(7.0))),
        FormulaTestCase.interval_bounds(params={"n": 4.0}, expected=(-(3.0 - 2.55 * 9.0 ** (-1.0 / 6.0)), 3.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class HermitePolynomialPresentation(FormulaPresentation, formula=HermitePolynomial):
    """This class declares what a reader sees of `HermitePolynomial`."""

    param_presentations = (ParamPresentation("n", latex_symbol="n"),)
    expression = r"\frac{H_{\param{n}}(\x - \c)}{\sqrt{2^{\param{n}} \, \param{n}! \, \sqrt{\pi}}}"
    interval = interval_by_parity_latex(
        r"\left[-\sqrt{2 \param{n} + 1}, \sqrt{2 \param{n} + 1}\right]",
        r"\left[-\left(\sqrt{2 \param{n} + 1} - 2.55 \, (2 \param{n} + 1)^{-1/6}\right), "
        r"\sqrt{2 \param{n} + 1}\right]",
    )
    summary = (
        r"The Hermite polynomial, whose amplitude grows about as $e^{(\x - \c)^2/2}$ with the distance from $\x = "
        r"\c$."
    )
    notes = (
        DEGREE_1_NOTE,
        r"$H_{\param{n}}$ is the physicists' Hermite polynomial, orthogonal under the weight $e^{-\x^2}$.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
