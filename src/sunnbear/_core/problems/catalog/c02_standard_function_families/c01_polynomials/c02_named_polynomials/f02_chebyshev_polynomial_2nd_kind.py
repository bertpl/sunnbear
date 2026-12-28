"""This formula is the Chebyshev polynomial of the 2nd kind with ``x`` shifted by ``c``, ``U_n(x - c/n^2)``."""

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


class ChebyshevSecondKindPolynomialParamConditions(ParamConditionsEnum):
    """This enum holds the conditions on the parameters of `ChebyshevSecondKindPolynomial`."""

    N_IS_INTEGER_OF_AT_LEAST_2 = r"$\param{n}$ is an integer of at least 2"


class ChebyshevSecondKindPolynomial(Formula):
    """`ChebyshevSecondKindPolynomial` is ``U_n(x - c/n^2)``, with ``U_n`` the Chebyshev polynomial of the 2nd kind.

    ``n`` is the degree, an integer of at least 2. The function has ``n`` zeros in its interval for an odd ``n``, and
    ``n - 1`` for an even ``n``.

    The amplitude of ``U_n`` grows from about 1 in the middle of ``[-1, 1]`` to ``n + 1`` at the bounds -1 and 1.

    ``c`` shifts ``x``, so the function keeps its form and, across the range of ``c``, the number of zeros in its
    interval.

    Adding ``c`` to the function value would not keep the number of zeros in the interval: the values at the bounds
    grow with ``n``, so the range of ``c`` would have to grow with them. For a high degree, nearly every ``c`` in that
    range would then exceed the amplitude of about 1 in the middle of ``[-1, 1]`` and leave only the zero next to one
    of the bounds.

    References:
        - NIST Digital Library of Mathematical Functions, §18.3, for the definition. https://dlmf.nist.gov/18.3
        - NIST Digital Library of Mathematical Functions, §18.5(i), for the trigonometric form. https://dlmf.nist.gov/18.5
    """

    number = (2, 1, 2, 2)
    name = "Chebyshev polynomial (2nd kind)"
    stable_id = "cga36z37"
    param_names = ("n",)
    param_conditions = (ChebyshevSecondKindPolynomialParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, n: float) -> float:
        """Evaluate ``U_n(u)`` at ``u = x - c/n^2``, from ``abs(u)``, since ``U_n(-u) = (-1)^n * U_n(u)``."""
        u = x - c / (n * n)
        abs_u = abs(u)
        if abs_u < 1.0:
            # Below 1, sin((n + 1)*t)/sin(t) gives U_n(abs(u)) at the same cost for every n.
            t = math.acos(abs_u)
            value_at_abs_u = math.sin((n + 1.0) * t) / math.sin(t)
        elif abs_u == 1.0:
            # At 1, sin((n + 1)*t)/sin(t) is 0/0, and U_n(1) = n + 1.
            value_at_abs_u = n + 1.0
        else:
            # Because of the shift, abs(u) can exceed 1 by at most a few times 1/n^2. Above 1, sinh and acosh replace
            # sin and acos.
            t = math.acosh(abs_u)
            value_at_abs_u = math.sinh((n + 1.0) * t) / math.sinh(t)
        if u < 0.0 and int(n) % 2 == 1:
            return -value_at_abs_u
        else:
            return value_at_abs_u

    def interval_bounds(self, n: float) -> tuple[float, float]:
        """Return ``[-1, 1]`` for an odd ``n``, and ``[-cos(1.5*pi/(n + 1)), 1]`` for an even ``n``.

        ``U_n`` is the Jacobi polynomial with both parameters 0.5, up to a constant factor.
        """
        return jacobi_interval_bounds(n, 0.5, 0.5)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the recipe of `chebyshev_legendre_recipe`, which sweeps the degree on a logarithmic scale."""
        return (chebyshev_legendre_recipe(),)

    def check_param_tuple_validity(self, n: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = ChebyshevSecondKindPolynomialParamConditions
        if not is_valid_degree(n):
            return ParamTupleValidity.new_invalid(conditions.N_IS_INTEGER_OF_AT_LEAST_2)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"n": 2.0}, x=0.75, c=0.0, expected=1.25),  # U_2(u) = 4*u^2 - 1
        FormulaTestCase.value(params={"n": 2.0}, x=1.0, c=1.0, expected=1.25),  # c shifts x by c/4, to u = 0.75
        FormulaTestCase.value(params={"n": 3.0}, x=-0.5, c=0.0, expected=1.0),  # U_3(u) = 8*u^3 - 4*u, an odd function
        FormulaTestCase.value(params={"n": 3.0}, x=1.0, c=0.0, expected=4.0),  # U_n(1) = n + 1
        FormulaTestCase.value(params={"n": 3.0}, x=-1.0, c=0.0, expected=-4.0),  # U_n(-1) = (-1)^n * (n + 1)
        FormulaTestCase.value(params={"n": 2.0}, x=1.0, c=-4.0, expected=15.0),  # beyond 1, at u = 2
        FormulaTestCase.value(params={"n": 3.0}, x=-1.0, c=9.0, expected=-56.0),  # beyond -1, at u = -2
        FormulaTestCase.invalid(params={"n": 2.5}),  # degree that is not an integer
        FormulaTestCase.invalid(params={"n": 1.0}),  # degree 1, a straight line
        FormulaTestCase.interval_bounds(params={"n": 3.0}, expected=(-1.0, 1.0)),
        FormulaTestCase.interval_bounds(params={"n": 4.0}, expected=(-math.cos(0.3 * math.pi), 1.0)),
        FormulaTestCase.interval_bounds(params={"n": 2.0}, expected=(0.0, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class ChebyshevSecondKindPolynomialPresentation(FormulaPresentation, formula=ChebyshevSecondKindPolynomial):
    """This class declares what a reader sees of `ChebyshevSecondKindPolynomial`."""

    param_presentations = (ParamPresentation("n", latex_symbol="n"),)
    definitions = ((r"\tmp{u}", r"\x - \frac{\c}{\param{n}^2}"),)
    expression = r"U_{\param{n}}(\tmp{u})"
    interval = interval_by_parity_latex("[-1, 1]", r"\left[-\cos\left(\frac{1.5 \pi}{\param{n} + 1}\right), 1\right]")
    summary = (
        r"The Chebyshev polynomial of the 2nd kind, whose amplitude grows with the distance from $\x = \c / "
        r"\param{n}^2$."
    )
    notes = (DEGREE_1_NOTE,)
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=lambda n: 1.0 / (n * n))
