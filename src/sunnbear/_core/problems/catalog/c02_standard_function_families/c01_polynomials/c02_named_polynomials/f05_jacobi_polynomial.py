"""This formula is the Jacobi polynomial, divided by its value at 1, with ``x`` shifted by ``c``."""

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

from .helpers import (
    DEGREE_1_NOTE,
    GEGENBAUER_JACOBI_DEGREE_AXIS,
    interval_by_parity_latex,
    is_valid_degree,
    jacobi_interval_bounds,
)

# ``alpha`` and ``beta`` have to be above this value: the Jacobi polynomials are orthogonal on ``[-1, 1]`` only above
# it.
ALPHA_BETA_EXCLUSIVE_LOWER_LIMIT = -1.0
# Up to this value of ``alpha`` and ``beta``, the tests check that the lower bound from `jacobi_interval_bounds` lies
# between the 2 lowest zeros.
ALPHA_BETA_INCLUSIVE_UPPER_LIMIT = 3.0
ALPHA_BETA_STEP = 0.1


class JacobiPolynomialParamConditions(ParamConditionsEnum):
    """`JacobiPolynomialParamConditions` holds the conditions on the parameters of `JacobiPolynomial`."""

    N_IS_INTEGER_OF_AT_LEAST_2 = r"$\param{n}$ is an integer of at least 2"
    ALPHA_IS_IN_RANGE = r"$-1 < \param{alpha} \le 3$"
    BETA_IS_IN_RANGE = r"$-1 < \param{beta} \le 3$"


class JacobiPolynomial(Formula):
    """`JacobiPolynomial` is ``P_n^(alpha, beta)(u)/P_n^(alpha, beta)(1)`` at ``u = x - c/n^2``.

    ``P_n^(alpha, beta)`` is the Jacobi polynomial.

    - ``n`` is the degree, an integer of at least 2. The function has ``n`` zeros in its interval for an odd ``n``,
      and ``n - 1`` for an even ``n``.
    - ``alpha`` sets how the amplitude changes toward the bound 1, and ``beta`` how it changes toward the bound -1.
      Toward the bound of a parameter, the amplitude:

      - grows, for a parameter value above -0.5;
      - stays the same, at -0.5;
      - shrinks, for a parameter value below -0.5.

      ``alpha`` and ``beta`` each lie above `ALPHA_BETA_EXCLUSIVE_LOWER_LIMIT` and are at most
      `ALPHA_BETA_INCLUSIVE_UPPER_LIMIT`.

    With ``alpha`` unequal to ``beta``, the function behaves differently at its 2 ends. With ``alpha`` equal to
    ``beta`` it is the function of `GegenbauerPolynomial`, whose ``alpha`` is 0.5 higher.

    The pairs ``(-0.5, 0.5)`` and ``(0.5, -0.5)`` give the Chebyshev polynomials of the 3rd and the 4th kind, up
    to a constant factor.

    The polynomial is divided by its value at 1, so that the function is 1 at ``u = 1`` for every parameter tuple, as
    the function of `GegenbauerPolynomial` is. The division moves no zero, because it only scales the function.

    References:
        - NIST Digital Library of Mathematical Functions, §18.3, for the definition and for the Chebyshev polynomials
          of the 3rd and the 4th kind. https://dlmf.nist.gov/18.3
        - NIST Digital Library of Mathematical Functions, §18.6(i), for the value at 1. https://dlmf.nist.gov/18.6
        - NIST Digital Library of Mathematical Functions, §18.9(i), for the recurrence. https://dlmf.nist.gov/18.9
    """

    number = (2, 1, 2, 5)
    name = "Jacobi polynomial"
    stable_id = "v8xo1auf"
    param_names = ("n", "alpha", "beta")
    param_conditions = (JacobiPolynomialParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, n: float, alpha: float, beta: float) -> float:
        """Evaluate ``R_n(u)`` at ``u = x - c/n^2``, with ``R_k(u) = P_k^(alpha, beta)(u)/P_k^(alpha, beta)(1)``.

        With ``s = alpha + beta`` and ``t = 2*k + s``, the recurrence is
        ``2*(k + s)*(t - 2)*(k + alpha)*R_k(u) = (t - 1)*(t*(t - 2)*u + alpha^2 - beta^2)*R_(k-1)(u)
        - 2*(k - 1)*(k + beta - 1)*t*R_(k-2)(u)``, which follows from the recurrence of ``P_k^(alpha, beta)`` and its
        value at 1. The recurrence takes ``n`` steps and holds for every ``x``.
        """
        u = x - c / (n * n)
        s = alpha + beta
        r_previous = 1.0
        r = 1.0 + (s + 2.0) * (u - 1.0) / (2.0 * (alpha + 1.0))
        for k in range(2, int(n) + 1):
            t = 2.0 * k + s
            r_previous, r = (
                r,
                (
                    (t - 1.0) * (t * (t - 2.0) * u + alpha * alpha - beta * beta) * r
                    - 2.0 * (k - 1.0) * (k + beta - 1.0) * t * r_previous
                )
                / (2.0 * (k + s) * (t - 2.0) * (k + alpha)),
            )
        return r

    def interval_bounds(self, n: float, alpha: float, beta: float) -> tuple[float, float]:
        """Return ``[-1, 1]`` for an odd ``n``, and the interval that leaves out the lowest zero for an even ``n``."""
        return jacobi_interval_bounds(n, alpha, beta)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 1 subset of a grid of `GEGENBAUER_JACOBI_DEGREE_AXIS` and the valid ranges of ``alpha`` and ``beta``.

        ``alpha`` and ``beta`` start 1 step above `ALPHA_BETA_EXCLUSIVE_LOWER_LIMIT`, which is not a valid value, and
        end at `ALPHA_BETA_INCLUSIVE_UPPER_LIMIT`, the highest value at which the tests check the interval bounds.
        """
        alpha_axis, beta_axis = (
            ParamAxis(
                param_name,
                ALPHA_BETA_EXCLUSIVE_LOWER_LIMIT + ALPHA_BETA_STEP,
                ALPHA_BETA_INCLUSIVE_UPPER_LIMIT,
                ALPHA_BETA_STEP,
            )
            for param_name in ("alpha", "beta")
        )
        summary = (
            "From 1 root to almost 1000 roots, with an amplitude that can shrink toward 1 bound and grow toward the "
            "other. Test problems tend to get harder with more roots."
        )
        return (
            ParamProductGrid(
                axes=(GEGENBAUER_JACOBI_DEGREE_AXIS, alpha_axis, beta_axis), n_tuples=500, summary=summary
            ),
        )

    def check_param_tuple_validity(self, n: float, alpha: float, beta: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = JacobiPolynomialParamConditions
        if not is_valid_degree(n):
            return ParamTupleValidity.new_invalid(conditions.N_IS_INTEGER_OF_AT_LEAST_2)
        elif not ALPHA_BETA_EXCLUSIVE_LOWER_LIMIT < alpha <= ALPHA_BETA_INCLUSIVE_UPPER_LIMIT:
            return ParamTupleValidity.new_invalid(conditions.ALPHA_IS_IN_RANGE)
        elif not ALPHA_BETA_EXCLUSIVE_LOWER_LIMIT < beta <= ALPHA_BETA_INCLUSIVE_UPPER_LIMIT:
            return ParamTupleValidity.new_invalid(conditions.BETA_IS_IN_RANGE)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        # Legendre's P_2(0.5)
        FormulaTestCase.value(params={"n": 2.0, "alpha": 0.0, "beta": 0.0}, x=0.5, c=0.0, expected=-0.125),
        # c shifts x by c/4, to u = 0.5
        FormulaTestCase.value(params={"n": 2.0, "alpha": 0.0, "beta": 0.0}, x=1.0, c=2.0, expected=-0.125),
        # U_2(0.75)/3, with U_2 the Chebyshev polynomial of the 2nd kind
        FormulaTestCase.value(params={"n": 2.0, "alpha": 0.5, "beta": 0.5}, x=0.75, c=0.0, expected=1.25 / 3.0),
        # the Chebyshev polynomial of the 3rd kind: cos(2.5*t)/cos(0.5*t) at t = acos(0.5) = pi/3
        FormulaTestCase.value(params={"n": 2.0, "alpha": -0.5, "beta": 0.5}, x=0.5, c=0.0, expected=-1.0),
        FormulaTestCase.invalid(params={"n": 1.0, "alpha": 1.0, "beta": 0.0}),  # degree 1, a straight line
        FormulaTestCase.invalid(params={"n": 2.0, "alpha": -1.0, "beta": 0.0}),  # alpha at its lower limit
        FormulaTestCase.invalid(params={"n": 2.0, "alpha": 0.0, "beta": 3.5}),  # beta above the highest value
        FormulaTestCase.interval_bounds(params={"n": 3.0, "alpha": -0.5, "beta": 0.5}, expected=(-1.0, 1.0)),
        # -cos(theta) with theta = (1.25 + 0.25)*pi/(4 + 0.5) = pi/3
        FormulaTestCase.interval_bounds(params={"n": 4.0, "alpha": -0.5, "beta": 0.5}, expected=(-0.5, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class JacobiPolynomialPresentation(FormulaPresentation, formula=JacobiPolynomial):
    """This class declares what a reader sees of `JacobiPolynomial`."""

    param_presentations = (
        ParamPresentation("n", latex_symbol="n"),
        ParamPresentation("alpha", latex_symbol=r"\alpha"),
        ParamPresentation("beta", latex_symbol=r"\beta"),
    )
    definitions = ((r"\tmp{u}", r"\x - \frac{\c}{\param{n}^2}"),)
    expression = (
        r"\frac{P^{(\param{alpha}, \param{beta})}_{\param{n}}(\tmp{u})}"
        r"{P^{(\param{alpha}, \param{beta})}_{\param{n}}(1)}"
    )
    interval = interval_by_parity_latex(
        "[-1, 1]",
        r"\left[-\cos\left(\frac{(1.25 + \param{beta}/2) \pi}"
        r"{\param{n} + (\param{alpha} + \param{beta} + 1)/2}\right), 1\right]",
    )
    summary = (
        r"The Jacobi polynomial, whose amplitude toward the upper bound depends on $\param{alpha}$, and toward the "
        r"lower bound on $\param{beta}$."
    )
    notes = (DEGREE_1_NOTE,)
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=lambda n: 1.0 / (n * n))
