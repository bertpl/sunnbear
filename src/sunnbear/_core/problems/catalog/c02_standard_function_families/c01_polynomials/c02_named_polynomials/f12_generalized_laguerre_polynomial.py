"""This formula is the generalized Laguerre polynomial with ``x`` shifted by ``c``, divided by its value at 0."""

import math

from sunnbear._core.problems.catalog.presentation_notes import every_root_moves_by_c_note
from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamConditionsEnum,
    ParamNotation,
    ParamProductGrid,
    ParamRecipe,
    ParamRounding,
    ParamTupleValidity,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY
from sunnbear._core.utils.math_functions import (
    HIGHEST_ABS_FUNCTION_VALUE,
    LOWEST_ABS_VALUE_AWAY_FROM_ROOTS,
    offset_from_root,
)

from .helpers import is_valid_degree


class GeneralizedLaguerrePolynomialParamConditions(ParamConditionsEnum):
    """This enum holds the conditions on the parameters of `GeneralizedLaguerrePolynomial`."""

    N_IS_ODD_AND_AT_LEAST_3 = (
        r"$\param{n}$ is an odd integer of at least 3: for an even $\param{n}$, $f$ has the same sign at both bounds, "
        r"and for $\param{n} = 1$ it is a straight line"
    )
    ALPHA_IS_ABOVE_MINUS_1 = r"$\param{alpha} > -1$, so that every root lies above 0"
    INTERVAL_HOLDS_ALL_ROOTS = r"$\param{reach} \ge 1$, so that the interval holds every root"
    FUNCTION_IS_NONZERO_BETWEEN_ROOTS = (
        r"$\binom{\param{n} + \param{alpha}}{\param{n}} \le 2^{2000}$, so that the waves between the roots, about "
        r"$\binom{\param{n} + \param{alpha}}{\param{n}}^{-1/2}$ high, do not underflow to 0"
    )
    VALUE_AT_UPPER_BOUND_IS_WITHIN_LIMIT = (
        r"$|f| \le 10^{150}$ at the upper bound, for $\c = 0$, so that $f$ stays far from overflow"
    )


class GeneralizedLaguerrePolynomial(Formula):
    """`GeneralizedLaguerrePolynomial` is ``L_n^(alpha)(x - c)/L_n^(alpha)(0)`` on ``[0, reach*(4*n + 2*alpha + 2)]``.

    ``L_n^(alpha)`` is the generalized Laguerre polynomial, which is also called the associated Laguerre polynomial. Its
    ``n`` roots are positive and lie below ``4*n + 2*alpha + 2``. The last of the waves between them is the highest one,
    and beyond the last root the function grows like ``x^n``.

    - ``n`` is the degree, an odd integer of at least 3. It is also the number of roots.
    - ``alpha`` is the polynomial's 2nd parameter, above -1. The larger it is, the further right the roots lie, and the
      lower the waves between them. At ``alpha = -1``, the lowest root would lie at 0.
    - ``reach`` is the upper bound, as a multiple of ``4*n + 2*alpha + 2``. It is at least 1, so that the interval holds
      every root.

    For an odd ``n``, the function is 1 at the lower bound and negative at the upper bound. For an even ``n``, the
    function has the same sign at both bounds, so an even ``n`` is not valid.

    The polynomial is divided by its value at 0, which is the binomial coefficient of ``n + alpha`` over ``n``. For a
    large ``alpha``, this value can exceed `HIGHEST_ABS_FUNCTION_VALUE`.

    The division makes the waves between the roots low for a large ``alpha`` at a high degree.

    A tuple is valid only when the polynomial's value at 0 is at most 2^2000, because the waves would otherwise be so
    low that they underflow to 0. At the upper bound, the function must also be at most `HIGHEST_ABS_FUNCTION_VALUE` in
    magnitude.

    ``c`` shifts x, so every root moves by ``c``.

    References:
        - NIST Digital Library of Mathematical Functions, §18.3, for the definition. https://dlmf.nist.gov/18.3
        - NIST Digital Library of Mathematical Functions, §18.6(i), for the value at 0. https://dlmf.nist.gov/18.6
        - NIST Digital Library of Mathematical Functions, §18.9(i), for the recurrence. https://dlmf.nist.gov/18.9
        - NIST Digital Library of Mathematical Functions, §18.16(iv), for the zeros. https://dlmf.nist.gov/18.16
    """

    number = (2, 1, 2, 12)
    name = "Generalized Laguerre polynomial"
    stable_id = "r5dweoce"
    param_names = ("n", "alpha", "reach")
    param_conditions = (GeneralizedLaguerrePolynomialParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, n: float, alpha: float, reach: float) -> float:
        """Evaluate ``R_n(u)`` at ``u = x - c``, with ``R_k(u) = L_k^(alpha)(u)/L_k^(alpha)(0)``.

        The recurrence is ``(k + 1 + alpha)*R_(k+1)(u) = (2*k + 1 + alpha - u)*R_k(u) - k*R_(k-1)(u)``, which follows
        from the recurrence of ``L_k^(alpha)`` and its value at 0. It takes ``n`` steps.
        """
        # For a large alpha, the roots lie close to alpha, where u - alpha is much smaller than u. The recurrence needs
        # only u - alpha, which is computed with full precision.
        u_minus_alpha = offset_from_root(x, c, alpha)
        r_previous = 0.0
        r = 1.0
        for k in range(int(n)):
            r_previous, r = r, ((2 * k + 1 - u_minus_alpha) * r - k * r_previous) / (k + 1 + alpha)
        return r

    def interval_bounds(self, n: float, alpha: float, reach: float) -> tuple[float, float]:
        """Return the interval ``[0, reach*(4*n + 2*alpha + 2)]``."""
        return (0.0, reach * (4.0 * n + 2.0 * alpha + 2.0))

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 4 recipes: a small and a large ``alpha``, each with a short and with a long interval.

        - A small ``alpha``, up to just beyond the roots: ``n`` from 3 to 129 and ``alpha`` from -1 to 5, at
          ``reach = 1``.
        - A large ``alpha``, up to just beyond the roots: the same degrees, with ``alpha`` from 2^4 to 2^40, at
          ``reach = 1``.
        - A small ``alpha``, far beyond the roots: ``n`` from 3 to 33, ``alpha`` from -1 to 10 and ``reach`` from 2 to
          2^30.
        - A large ``alpha``, far beyond the roots: the same degrees and values of ``reach``, with ``alpha`` from 2^4 to
          2^20.

        `check_param_tuple_validity` drops the tuples with ``alpha = -1``, those whose waves are too low, and those
        whose function is too large at the upper bound.
        """
        n_up_to_129_axis = ParamAxis("n", 1.5, 7.0, 0.25, ParamNotation.POW2, ParamRounding.NEAREST_ODD_INTEGER)
        n_up_to_33_axis = ParamAxis("n", 1.5, 5.0, 0.25, ParamNotation.POW2, ParamRounding.NEAREST_ODD_INTEGER)
        unit_reach_axis = ParamAxis("reach", 1.0, 1.0, 1.0)
        return (
            ParamProductGrid(
                axes=(n_up_to_129_axis, ParamAxis("alpha", -1.0, 5.0, 0.1), unit_reach_axis),
                n_tuples=100,
                summary=(
                    "The lowest roots lie close to 0, and the roots lie further apart to the right. Test problems with "
                    "more roots are harder."
                ),
            ),
            ParamProductGrid(
                axes=(n_up_to_129_axis, ParamAxis("alpha", 4.0, 40.0, 0.25, ParamNotation.POW2), unit_reach_axis),
                n_tuples=160,
                summary=(
                    "The roots lie away from 0, up to extremely far from it. Far from 0, they lie close together "
                    "compared with the width of the interval. The further out the roots, the harder the test problems."
                ),
            ),
            ParamProductGrid(
                axes=(
                    n_up_to_33_axis,
                    ParamAxis("alpha", -1.0, 10.0, 0.1),
                    ParamAxis("reach", 1.0, 30.0, 0.25, ParamNotation.POW2),
                ),
                n_tuples=130,
                summary=(
                    r"The lowest roots lie close to 0, and the interval reaches beyond all roots, up to extremely far, "
                    r"where the function grows like a power of $\x$. The further it reaches, the harder the test "
                    r"problems."
                ),
            ),
            ParamProductGrid(
                axes=(
                    n_up_to_33_axis,
                    ParamAxis("alpha", 4.0, 20.0, 0.5, ParamNotation.POW2),
                    ParamAxis("reach", 1.0, 30.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=70,
                summary=(
                    r"The roots lie away from 0, up to very far from it, and the interval reaches beyond all of them, "
                    r"up to extremely far, where the function grows like a power of $\x$. The further it reaches, the "
                    r"harder the test problems."
                ),
            ),
        )

    def check_param_tuple_validity(self, n: float, alpha: float, reach: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = GeneralizedLaguerrePolynomialParamConditions
        if not (is_valid_degree(n) and n % 2.0 == 1.0):
            return ParamTupleValidity.new_invalid(conditions.N_IS_ODD_AND_AT_LEAST_3)
        elif not alpha > -1.0:
            return ParamTupleValidity.new_invalid(conditions.ALPHA_IS_ABOVE_MINUS_1)
        elif not reach >= 1.0:
            return ParamTupleValidity.new_invalid(conditions.INTERVAL_HOLDS_ALL_ROOTS)
        elif not self._typical_wave_height(n, alpha) >= LOWEST_ABS_VALUE_AWAY_FROM_ROOTS:
            return ParamTupleValidity.new_invalid(conditions.FUNCTION_IS_NONZERO_BETWEEN_ROOTS)

        _, b = self.interval_bounds(n, alpha, reach)
        if not abs(self.parametrized_fun(b, 0.0, n, alpha, reach)) <= HIGHEST_ABS_FUNCTION_VALUE:
            return ParamTupleValidity.new_invalid(conditions.VALUE_AT_UPPER_BOUND_IS_WITHIN_LIMIT)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        # L_3^(1)(u) = 4 - 6*u + 2*u^2 - u^3/6, and its value at 0 is 4
        FormulaTestCase.value(params={"n": 3.0, "alpha": 1.0, "reach": 1.0}, x=0.0, c=0.0, expected=1.0),
        FormulaTestCase.value(params={"n": 3.0, "alpha": 1.0, "reach": 1.0}, x=2.0, c=0.0, expected=-1.0 / 3.0),
        FormulaTestCase.value(params={"n": 3.0, "alpha": 1.0, "reach": 1.0}, x=6.0, c=0.0, expected=1.0),
        FormulaTestCase.value(params={"n": 3.0, "alpha": 1.0, "reach": 1.0}, x=16.0, c=0.0, expected=-197.0 / 3.0),
        # c shifts x to u = 2
        FormulaTestCase.value(params={"n": 3.0, "alpha": 1.0, "reach": 1.0}, x=2.5, c=0.5, expected=-1.0 / 3.0),
        FormulaTestCase.invalid(params={"n": 3.5, "alpha": 1.0, "reach": 1.0}),  # degree that is not an integer
        FormulaTestCase.invalid(params={"n": 4.0, "alpha": 1.0, "reach": 1.0}),  # even degree
        FormulaTestCase.invalid(params={"n": 1.0, "alpha": 1.0, "reach": 1.0}),  # degree 1, a straight line
        FormulaTestCase.invalid(params={"n": 3.0, "alpha": -1.0, "reach": 1.0}),  # the lowest root at 0
        FormulaTestCase.invalid(params={"n": 3.0, "alpha": 1.0, "reach": 0.5}),
        # the waves are only about 1e-668 high
        FormulaTestCase.invalid(params={"n": 129.0, "alpha": 2.0**40, "reach": 1.0}),
        FormulaTestCase.invalid(params={"n": 33.0, "alpha": 1.0, "reach": 2.0**30}),  # f too large at the upper bound
        FormulaTestCase.invalid(params={"n": 129.0, "alpha": 1.0, "reach": 2.0**30}),  # f infinite at the upper bound
        FormulaTestCase.interval_bounds(params={"n": 3.0, "alpha": 1.0, "reach": 2.0}, expected=(0.0, 32.0)),
    )

    # --------------------------------------------------------------------------
    #  Helpers
    # --------------------------------------------------------------------------
    @staticmethod
    def _typical_wave_height(n: float, alpha: float) -> float:
        """Return ``1/sqrt(L_n^(alpha)(0))``, the typical height of the waves between the roots.

        It is the root mean square of f under the density proportional to ``x^alpha*exp(-x)``, which is large where the
        roots lie. That follows from the norm of ``L_n^(alpha)`` (DLMF, Table 18.3.1). At the degrees of the recipes,
        the lowest wave is at most a few times lower than this height.
        """
        # each factor gets its own square root, because the product of the factors, L_n^(alpha)(0), can overflow
        return math.prod(math.sqrt(k / (alpha + k)) for k in range(1, int(n) + 1))


# ==================================================================================================
#  Presentation
# ==================================================================================================
class GeneralizedLaguerrePolynomialPresentation(FormulaPresentation, formula=GeneralizedLaguerrePolynomial):
    """This class declares what a reader sees of `GeneralizedLaguerrePolynomial`."""

    param_presentations = (
        ParamPresentation(
            "n", latex_symbol="n", meaning="The degree, an odd number, which is also the number of roots."
        ),
        ParamPresentation(
            "alpha",
            latex_symbol=r"\alpha",
            meaning=(
                "The polynomial's 2nd parameter. The larger it is, the further right the roots lie, and the lower the "
                "waves between them."
            ),
        ),
        ParamPresentation(
            "reach",
            latex_symbol="R",
            meaning=(
                r"The upper bound of the interval, as a multiple of $4 \param{n} + 2 \param{alpha} + 2$. Every root "
                "lies below that value."
            ),
        ),
    )
    expression = r"\frac{L_{\param{n}}^{(\param{alpha})}(\x - \c)}{L_{\param{n}}^{(\param{alpha})}(0)}"
    interval = r"[0, \param{reach} (4 \param{n} + 2 \param{alpha} + 2)]"
    summary = (
        "The generalized Laguerre polynomial, which describes the radial part of the hydrogen atom's orbitals. Its "
        r"roots lie on waves of different heights, and beyond the last root the function grows like a power of $\x$."
    )
    notes = (
        r"The function is divided by $L_{\param{n}}^{(\param{alpha})}(0) = \binom{\param{n} + \param{alpha}}"
        r"{\param{n}}$. For a large $\param{alpha}$, this value can exceed $10^{150}$, the highest $|f|$ allowed "
        "in a test problem.",
        every_root_moves_by_c_note(),
        r"$f$ is computed from $\x - \c - \param{alpha}$, the offset of $\x$ from $\param{alpha} + \c$. That offset is "
        r"computed from the exact sum of $\param{alpha}$ and $\c$. For a large $\param{alpha}$, the offset is much "
        r"smaller than $\x$ next to the roots, so $f$ keeps its precision there.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
