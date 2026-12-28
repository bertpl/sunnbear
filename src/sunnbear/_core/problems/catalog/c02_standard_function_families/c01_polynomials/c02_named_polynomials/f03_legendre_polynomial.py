"""This formula is the Legendre polynomial with ``x`` shifted by ``c``, ``P_n(x - c/n^2)``."""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamConditionsEnum, ParamRecipe, ParamTupleValidity
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY

from .helpers import (
    DEGREE_1_NOTE,
    chebyshev_legendre_recipe,
    interval_by_parity_latex,
    is_valid_degree,
    jacobi_interval_bounds,
)


class LegendrePolynomialParamConditions(ParamConditionsEnum):
    """`LegendrePolynomialParamConditions` holds the conditions on the parameters of `LegendrePolynomial`."""

    N_IS_INTEGER_OF_AT_LEAST_2 = r"$\param{n}$ is an integer of at least 2"


class LegendrePolynomial(Formula):
    """`LegendrePolynomial` is ``P_n(x - c/n^2)``, with ``P_n`` the Legendre polynomial.

    ``n`` is the degree, an integer of at least 2. The function has ``n`` zeros in its interval for an odd ``n``, and
    ``n - 1`` for an even ``n``.

    The amplitude of ``P_n`` grows from about ``sqrt(2/(pi*n))`` in the middle of ``[-1, 1]`` to 1 at the bounds -1
    and 1.

    ``c`` shifts ``x``, so the function keeps its form and, across the range of ``c``, the number of zeros in its
    interval.

    Adding ``c`` to the function value would not keep the number of zeros in the interval: the amplitude in the middle
    of ``[-1, 1]`` shrinks as ``n`` grows, so for a high degree nearly every ``c`` would leave only the zeros near the
    bounds.

    References:
        - NIST Digital Library of Mathematical Functions, §18.3, for the definition. https://dlmf.nist.gov/18.3
        - NIST Digital Library of Mathematical Functions, §18.9(i), for the recurrence. https://dlmf.nist.gov/18.9
    """

    number = (2, 1, 2, 3)
    name = "Legendre polynomial"
    stable_id = "esx3vsc2"
    param_names = ("n",)
    param_conditions = (LegendrePolynomialParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, n: float) -> float:
        """Evaluate ``P_n(u)`` at ``u = x - c/n^2`` by ``(k + 1)*P_(k+1)(u) = (2*k + 1)*u*P_k(u) - k*P_(k-1)(u)``.

        The recurrence takes ``n`` steps and holds for every ``x``.
        """
        u = x - c / (n * n)
        p_previous = 1.0
        p = u
        for k in range(1, int(n)):
            p_previous, p = p, ((2 * k + 1) * u * p - k * p_previous) / (k + 1)
        return p

    def interval_bounds(self, n: float) -> tuple[float, float]:
        """Return ``[-1, 1]`` for an odd ``n``, and ``[-cos(2.5*pi/(2*n + 1)), 1]`` for an even ``n``.

        ``P_n`` is the Jacobi polynomial with both parameters 0.
        """
        return jacobi_interval_bounds(n, 0.0, 0.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the recipe of `chebyshev_legendre_recipe`, which sweeps the degree on a logarithmic scale."""
        return (chebyshev_legendre_recipe(remark="Test problems tend to get harder with more roots."),)

    def check_param_tuple_validity(self, n: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = LegendrePolynomialParamConditions
        if not is_valid_degree(n):
            return ParamTupleValidity.new_invalid(conditions.N_IS_INTEGER_OF_AT_LEAST_2)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"n": 2.0}, x=0.5, c=0.0, expected=-0.125),  # P_2(u) = (3*u^2 - 1)/2
        FormulaTestCase.value(params={"n": 2.0}, x=1.0, c=2.0, expected=-0.125),  # c shifts x by c/4, to u = 0.5
        FormulaTestCase.value(params={"n": 3.0}, x=0.5, c=0.0, expected=-0.4375),  # P_3(u) = (5*u^3 - 3*u)/2
        FormulaTestCase.invalid(params={"n": 2.5}),  # degree that is not an integer
        FormulaTestCase.invalid(params={"n": 1.0}),  # degree 1, a straight line
        FormulaTestCase.interval_bounds(params={"n": 3.0}, expected=(-1.0, 1.0)),
        FormulaTestCase.interval_bounds(params={"n": 4.0}, expected=(-math.cos(2.5 * math.pi / 9.0), 1.0)),
        FormulaTestCase.interval_bounds(params={"n": 2.0}, expected=(0.0, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class LegendrePolynomialPresentation(FormulaPresentation, formula=LegendrePolynomial):
    """This class declares what a reader sees of `LegendrePolynomial`."""

    param_presentations = (ParamPresentation("n", latex_symbol="n"),)
    definitions = ((r"\tmp{u}", r"\x - \frac{\c}{\param{n}^2}"),)
    expression = r"P_{\param{n}}(\tmp{u})"
    interval = interval_by_parity_latex("[-1, 1]", r"\left[-\cos\left(\frac{2.5 \pi}{2 \param{n} + 1}\right), 1\right]")
    summary = r"The Legendre polynomial, whose amplitude grows with the distance from $\x = \c / \param{n}^2$."
    notes = (DEGREE_1_NOTE,)
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=lambda n: 1.0 / (n * n))
