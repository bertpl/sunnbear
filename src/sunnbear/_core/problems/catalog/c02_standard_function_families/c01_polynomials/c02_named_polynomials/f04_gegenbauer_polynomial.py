"""This formula is the Gegenbauer polynomial, divided by its value at 1, with ``x`` shifted by ``c``."""

import math

from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamConditionsEnum,
    ParamRecipe,
    ParamSubsetGrid,
    ParamTupleValidity,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY

from .helpers import (
    DEGREE_1_NOTE,
    GEGENBAUER_JACOBI_DEGREE_AXIS,
    interval_by_parity_latex,
    is_valid_degree,
    jacobi_interval_bounds,
)

# ``alpha`` has to be above this value: the Gegenbauer polynomials are orthogonal on ``[-1, 1]`` only above it, and at
# this value their outermost zeros lie on the bounds -1 and 1.
ALPHA_EXCLUSIVE_LOWER_LIMIT = -0.5
# Up to this ``alpha``, the tests check that the lower bound from `jacobi_interval_bounds` lies between the 2 lowest
# zeros. A little above this ``alpha``, the lower bound no longer lies between them.
ALPHA_INCLUSIVE_UPPER_LIMIT = 7.0
ALPHA_STEP = 0.05


class GegenbauerPolynomialParamConditions(ParamConditionsEnum):
    """`GegenbauerPolynomialParamConditions` holds the conditions on the parameters of `GegenbauerPolynomial`."""

    N_IS_INTEGER_OF_AT_LEAST_2 = r"$\param{n}$ is an integer of at least 2"
    ALPHA_IS_IN_RANGE = r"$-0.5 < \param{alpha} \le 7$"


class GegenbauerPolynomial(Formula):
    """`GegenbauerPolynomial` is ``C_n^(alpha)(u)/C_n^(alpha)(1)`` at ``u = x - c/n^2``.

    ``C_n^(alpha)`` is the Gegenbauer polynomial, which is also called the ultraspherical polynomial.

    - ``n`` is the degree, an integer of at least 2. The function has ``n`` zeros in its interval for an odd ``n``,
      and ``n - 1`` for an even ``n``.
    - ``alpha`` sets how the amplitude changes from the middle of ``[-1, 1]`` to its bounds:

      - below 0, the amplitude shrinks toward the bounds;
      - at 0, it is the same everywhere;
      - above 0, it grows toward the bounds, faster for a higher ``alpha``.

      ``alpha`` lies above `ALPHA_EXCLUSIVE_LOWER_LIMIT` and is at most `ALPHA_INCLUSIVE_UPPER_LIMIT`. It is not the
      ``alpha`` of `JacobiPolynomial`, which is 0.5 lower for the same polynomial.

    The polynomial of another formula follows at 3 values of ``alpha``:

    - 0 gives ``T_n``, the Chebyshev polynomial of the 1st kind;
    - 0.5 gives the Legendre polynomial;
    - 1 gives ``U_n/(n + 1)``, with ``U_n`` the Chebyshev polynomial of the 2nd kind.

    The polynomial is divided by its value at 1 for 2 reasons:

    - The function is then 1 at ``u = 1`` for every ``n`` and ``alpha``. ``C_n^(alpha)(1)`` itself is negative for an
      ``alpha`` below 0, so without the division the function would end at a positive value at ``u = 1`` for an
      ``alpha`` above 0, and at a negative value for an ``alpha`` below 0.
    - The divided polynomial has a limit at ``alpha = 0``, which is ``T_n``, while ``C_n^(0)`` itself is 0 everywhere.

    The division moves no zero, because it only scales the function.

    References:
        - NIST Digital Library of Mathematical Functions, §18.3, for the definition, where the parameter is called
          lambda. https://dlmf.nist.gov/18.3
        - NIST Digital Library of Mathematical Functions, §18.6(i), for the value at 1. https://dlmf.nist.gov/18.6
        - NIST Digital Library of Mathematical Functions, §18.9(i), for the recurrence. https://dlmf.nist.gov/18.9
    """

    number = (2, 1, 2, 4)
    name = "Gegenbauer polynomial"
    stable_id = "s650jh4g"
    param_names = ("n", "alpha")
    param_conditions = (GegenbauerPolynomialParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, n: float, alpha: float) -> float:
        """Evaluate ``R_n(u)`` at ``u = x - c/n^2``, with ``R_k(u) = C_k^(alpha)(u)/C_k^(alpha)(1)``.

        The recurrence is ``(k + 2*alpha - 1)*R_k(u) = 2*(k + alpha - 1)*u*R_(k-1)(u) - (k - 1)*R_(k-2)(u)``, which
        follows from the recurrence of ``C_k^(alpha)`` and its value at 1. The recurrence takes ``n`` steps, holds for
        every ``x`` and needs no separate case at ``alpha = 0``.
        """
        u = x - c / (n * n)
        r_previous = 1.0
        r = u
        for k in range(2, int(n) + 1):
            r_previous, r = r, (2.0 * (k + alpha - 1.0) * u * r - (k - 1.0) * r_previous) / (k + 2.0 * alpha - 1.0)
        return r

    def interval_bounds(self, n: float, alpha: float) -> tuple[float, float]:
        """Return ``[-1, 1]`` for an odd ``n``, and ``[-cos((1 + alpha/2)*pi/(n + alpha)), 1]`` for an even ``n``.

        ``C_n^(alpha)`` is the Jacobi polynomial with both parameters ``alpha - 0.5``, up to a constant factor.
        """
        return jacobi_interval_bounds(n, alpha - 0.5, alpha - 0.5)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 1 subset grid of the degrees of `GEGENBAUER_JACOBI_DEGREE_AXIS` and the valid range of ``alpha``.

        ``alpha`` starts 1 step above `ALPHA_EXCLUSIVE_LOWER_LIMIT`, which is not a valid value, and ends at
        `ALPHA_INCLUSIVE_UPPER_LIMIT`, the highest ``alpha`` at which the tests check the interval bounds.
        """
        alpha_axis = ParamAxis(
            "alpha", ALPHA_EXCLUSIVE_LOWER_LIMIT + ALPHA_STEP, ALPHA_INCLUSIVE_UPPER_LIMIT, ALPHA_STEP
        )
        summary = (
            "From 1 root to almost 1000 roots. The amplitude shrinks toward the bounds for some test "
            "problems, and grows strongly toward them for others. Test problems tend to get harder with more roots."
        )
        return (ParamSubsetGrid(axes=(GEGENBAUER_JACOBI_DEGREE_AXIS, alpha_axis), n_tuples=500, summary=summary),)

    def check_param_tuple_validity(self, n: float, alpha: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = GegenbauerPolynomialParamConditions
        if not is_valid_degree(n):
            return ParamTupleValidity.new_invalid(conditions.N_IS_INTEGER_OF_AT_LEAST_2)
        elif not ALPHA_EXCLUSIVE_LOWER_LIMIT < alpha <= ALPHA_INCLUSIVE_UPPER_LIMIT:
            return ParamTupleValidity.new_invalid(conditions.ALPHA_IS_IN_RANGE)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"n": 2.0, "alpha": 0.0}, x=0.5, c=0.0, expected=-0.5),  # T_2(0.5)
        FormulaTestCase.value(params={"n": 2.0, "alpha": 0.0}, x=1.0, c=2.0, expected=-0.5),  # c shifts x to u = 0.5
        FormulaTestCase.value(params={"n": 3.0, "alpha": 0.5}, x=0.5, c=0.0, expected=-0.4375),  # Legendre's P_3(0.5)
        FormulaTestCase.value(params={"n": 2.0, "alpha": 1.0}, x=0.75, c=0.0, expected=1.25 / 3.0),  # U_2(0.75)/3
        FormulaTestCase.value(params={"n": 4.0, "alpha": -0.4}, x=1.0, c=0.0, expected=1.0),  # 1 at u = 1
        FormulaTestCase.invalid(params={"n": 2.5, "alpha": 0.6}),  # degree that is not an integer
        FormulaTestCase.invalid(params={"n": 1.0, "alpha": 0.6}),  # degree 1, a straight line
        FormulaTestCase.invalid(params={"n": 2.0, "alpha": -0.5}),  # alpha at its lower limit
        FormulaTestCase.invalid(params={"n": 2.0, "alpha": 7.5}),  # alpha above the highest one
        FormulaTestCase.interval_bounds(params={"n": 3.0, "alpha": 1.0}, expected=(-1.0, 1.0)),
        FormulaTestCase.interval_bounds(params={"n": 4.0, "alpha": 1.0}, expected=(-math.cos(0.3 * math.pi), 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class GegenbauerPolynomialPresentation(FormulaPresentation, formula=GegenbauerPolynomial):
    """This class declares what a reader sees of `GegenbauerPolynomial`."""

    param_presentations = (
        ParamPresentation("n", latex_symbol="n"),
        ParamPresentation("alpha", latex_symbol=r"\alpha"),
    )
    definitions = ((r"\tmp{u}", r"\x - \frac{\c}{\param{n}^2}"),)
    expression = r"\frac{C^{(\param{alpha})}_{\param{n}}(\tmp{u})}{C^{(\param{alpha})}_{\param{n}}(1)}"
    interval = interval_by_parity_latex(
        "[-1, 1]", r"\left[-\cos\left(\frac{(1 + \param{alpha}/2) \pi}{\param{n} + \param{alpha}}\right), 1\right]"
    )
    summary = (
        r"The Gegenbauer polynomial, whose amplitude between the outermost roots, with the distance from $\x = \c /"
        r" \param{n}^2$, shrinks for $\param{alpha} < 0$, stays the same for $\param{alpha} = 0$ and grows for "
        r"$\param{alpha} > 0$."
    )
    notes = (
        DEGREE_1_NOTE,
        r"At $\param{alpha} = 0$, where $C^{(0)}_{\param{n}}$ is 0 everywhere, the function is the limit of the "
        r"expression as $\param{alpha} \to 0$: the Chebyshev polynomial of the 1st kind, "
        r"$T_{\param{n}}(\tmp{u})$.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=lambda n: 1.0 / (n * n))
