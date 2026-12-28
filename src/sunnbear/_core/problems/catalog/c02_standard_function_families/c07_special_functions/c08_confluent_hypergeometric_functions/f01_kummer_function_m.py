"""This formula is Kummer's confluent hypergeometric function M minus a level, ``M(alpha, beta, x - c) - d``."""

import math

from sunnbear._core.problems.catalog.presentation_notes import every_root_moves_by_c_note
from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamConditionsEnum,
    ParamNotation,
    ParamRecipe,
    ParamSubsetGrid,
    ParamTupleValidity,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY
from sunnbear._core.utils.double_double import DoubleDouble, dd_sub_float, two_sum
from sunnbear._core.utils.math_functions import HIGHEST_N_DECADES_OF_FUNCTION_VALUES, dd_kummer_m

# `dd_kummer_m` is verified for ``alpha`` from `_LOWEST_ALPHA` to `_HIGHEST_ALPHA`, and for ``beta`` from `_LOWEST_BETA`
# to `_HIGHEST_BETA`.
_LOWEST_ALPHA = -25.0
_HIGHEST_ALPHA = 20.0
_LOWEST_BETA = 1e-12
_HIGHEST_BETA = 20.0
# `_LOWEST_ABS_FUNCTION_VALUE` is the lowest allowed magnitude at the lower bound, where the function can be close to 0
# without being close to a root. Some solvers square the function's values, and the square of a value below
# `_LOWEST_ABS_FUNCTION_VALUE` could underflow.
_LOWEST_ABS_FUNCTION_VALUE = 10.0 ** (-0.5 * HIGHEST_N_DECADES_OF_FUNCTION_VALUES)


class KummerFunctionMParamConditions(ParamConditionsEnum):
    """`KummerFunctionMParamConditions` holds the conditions on the parameters of `KummerFunctionM`."""

    ALPHA_AND_BETA_ARE_IN_VERIFIED_RANGE = (
        r"$-25 \le \param{alpha} \le 20$ and $10^{-12} \le \param{beta} \le 20$, the range on which the computation of "
        "$M$ is verified"
    )
    FUNCTION_IS_NO_POLYNOMIAL = (
        r"$\param{alpha}$ is not 0 or a negative integer, where $M$ is a polynomial, which does not grow like an "
        "exponential"
    )
    D_IS_NOT_NEGATIVE = r"$\param{d} \ge 0$"
    A_IS_BELOW_B = r"$\param{a} < \param{b}$"
    BOUNDS_HAVE_OPPOSITE_SIGNS = r"$f$ has opposite signs at both bounds, for $\c = 0$"
    AT_LEVEL_0_VALUE_AT_LOWER_BOUND_IS_SQUARABLE = (
        r"$|f| \ge 10^{-150}$ at the lower bound for $\param{d} = 0$ and $\c = 0$, because some solvers square the "
        "function's values"
    )


class KummerFunctionM(Formula):
    """`KummerFunctionM` is ``M(alpha, beta, x - c) - d`` on ``[a, b]``.

    ``M`` is Kummer's confluent hypergeometric function, also called 1F1. Its power series defines it::

        M(alpha, beta, x) = 1 + alpha/beta*x + alpha*(alpha + 1)/(beta*(beta + 1))*x^2/2! + ...

    - ``alpha`` is the 1st parameter, from -25 to 20, which the literature calls ``a``. It decides the shape of the
      function:

      - for ``alpha < 0``, the function has ``ceil(-alpha)`` zeros, all at a positive x, and then grows in size as
        ``exp(x)*x^(alpha - beta)``;
      - for ``alpha > 0``, the function grows in that way too. To the left, it in general falls as ``|x|^(-alpha)``. If
        ``alpha > beta``, it has ``ceil(alpha - beta)`` zeros, all at a negative x.

      The values ``alpha = 0, -1, -2, ...`` are not valid: the function is a polynomial there, which does not grow like
      an exponential.
    - ``beta`` is the 2nd parameter, from 1e-12 to 20, which the literature calls ``b``.
    - ``d`` is the level, of at least 0. If ``d = 0``, the roots are the zeros of ``M``.
    - ``a`` and ``b`` are the bounds of the interval.

    A tuple is valid only when the function has opposite signs at both bounds.

    ``c`` shifts x. The formula computes ``x - c`` as a double-double, and subtracts ``d`` from a double-double value of
    ``M``, because the 2 nearly cancel next to a root.

    References:
        - NIST Digital Library of Mathematical Functions, §13.2 for the definition and the behavior at a large argument,
          and §13.9 for the zeros. https://dlmf.nist.gov/13.2
    """

    number = (2, 7, 8, 1)
    name = "Kummer function M"
    stable_id = "q4b8ojho"
    param_names = ("alpha", "beta", "d", "a", "b")
    param_conditions = (KummerFunctionMParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, alpha: float, beta: float, d: float, a: float, b: float) -> float:
        """Evaluate ``M(alpha, beta, x - c) - d``."""
        value = dd_kummer_m(DoubleDouble(alpha, 0.0), DoubleDouble(beta, 0.0), two_sum(x, -c))
        return dd_sub_float(value, d).hi

    def interval_bounds(self, alpha: float, beta: float, d: float, a: float, b: float) -> tuple[float, float]:
        """Return the interval ``[a, b]``."""
        return (a, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 4 recipes: waves before the growth, a function that always rises, waves on the tail, and a plateau.

        - Waves before the growth: ``alpha`` from -25 to 0 and ``d = 0``, with ``beta`` from 1/4 to 10, ``a = 0``, and
          ``b`` from 10 to 350.
        - A function that always rises: ``alpha`` from 1/2 to 5 and ``beta`` from 5 to 15, with ``d`` from 2^-60 to
          2^20, ``a`` from -2^40 to -2^10, and ``b`` from 10 to 350. ``M`` has no zeros there, so ``d`` is above 0.
        - Waves on the tail: ``alpha`` from 1 to 20 and ``d = 0``, with ``beta`` from 1/4 to 10, ``a`` from -2^40 to
          -2^5, and ``b`` from 0 to 50. Only the tuples with ``alpha > beta`` have roots.
        - A plateau: ``alpha`` from -2^-5 to -2^-450 and ``d = 0``, with ``beta`` from 1/2 to 10, ``a`` from -2^40 to
          -1, and ``b`` from 50 to 350.
        """
        return (
            ParamSubsetGrid(
                axes=(
                    ParamAxis("alpha", -25.0, 0.0, 0.1),
                    ParamAxis("beta", 0.25, 10.0, 0.25),
                    ParamAxis("d", 0.0, 0.0, 1.0),
                    ParamAxis("a", 0.0, 0.0, 1.0),
                    ParamAxis("b", 10.0, 350.0, 5.0),
                ),
                n_tuples=280,
                summary=(
                    "The function starts at 1, has 1 to 25 roots, which lie on waves if there are several, and then "
                    "grows in size like an exponential. The further the interval reaches into the growth, the harder "
                    "the test problems."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("alpha", 0.5, 5.0, 0.25),
                    ParamAxis("beta", 5.0, 15.0, 0.5),
                    ParamAxis("d", -60.0, 20.0, 2.0, ParamNotation.POW2),
                    ParamAxis("a", 10.0, 40.0, 0.5, ParamNotation.NEG_POW2),
                    ParamAxis("b", 10.0, 350.0, 10.0),
                ),
                n_tuples=200,
                summary=(
                    "The function always rises: on the left in general slowly, like a power, and on the right like an "
                    "exponential. The further the interval reaches to the left, the harder the test problems."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("alpha", 1.0, 20.0, 0.1),
                    ParamAxis("beta", 0.25, 10.0, 0.25),
                    ParamAxis("d", 0.0, 0.0, 1.0),
                    ParamAxis("a", 5.0, 40.0, 0.5, ParamNotation.NEG_POW2),
                    ParamAxis("b", 0.0, 50.0, 5.0),
                ),
                n_tuples=220,
                summary=(
                    "The roots lie on waves left of the exponential growth, and the interval reaches past them into "
                    "the tail, in some test problems extremely far. In general, that tail falls slowly, like a power."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("alpha", -450.0, -5.0, 5.0, ParamNotation.NEG_POW2),
                    ParamAxis("beta", 0.5, 10.0, 0.5),
                    ParamAxis("d", 0.0, 0.0, 1.0),
                    ParamAxis("a", 0.0, 40.0, 0.5, ParamNotation.NEG_POW2),
                    ParamAxis("b", 50.0, 350.0, 10.0),
                ),
                n_tuples=160,
                summary=(
                    "The function is almost constant on a plateau, in some test problems an extremely wide one, and "
                    "then falls steeply toward minus infinity at the right end of the interval."
                ),
            ),
        )

    def check_param_tuple_validity(self, alpha: float, beta: float, d: float, a: float, b: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = KummerFunctionMParamConditions
        if not (_LOWEST_ALPHA <= alpha <= _HIGHEST_ALPHA and _LOWEST_BETA <= beta <= _HIGHEST_BETA):
            return ParamTupleValidity.new_invalid(conditions.ALPHA_AND_BETA_ARE_IN_VERIFIED_RANGE)
        elif alpha <= 0.0 and alpha == math.floor(alpha):
            return ParamTupleValidity.new_invalid(conditions.FUNCTION_IS_NO_POLYNOMIAL)
        elif not d >= 0.0:
            return ParamTupleValidity.new_invalid(conditions.D_IS_NOT_NEGATIVE)
        elif not a < b:
            return ParamTupleValidity.new_invalid(conditions.A_IS_BELOW_B)
        elif not self._has_opposite_signs_at_bounds(alpha, beta, d, a, b):
            return ParamTupleValidity.new_invalid(conditions.BOUNDS_HAVE_OPPOSITE_SIGNS)

        abs_value_at_a = abs(self.parametrized_fun(a, 0.0, alpha, beta, d, a, b))
        if d == 0.0 and abs_value_at_a < _LOWEST_ABS_FUNCTION_VALUE:
            return ParamTupleValidity.new_invalid(conditions.AT_LEVEL_0_VALUE_AT_LOWER_BOUND_IS_SQUARABLE)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        # M(alpha, beta, 0) = 1
        FormulaTestCase.value(
            params={"alpha": 1.0, "beta": 2.0, "d": 2.0, "a": -8.0, "b": 8.0}, x=0.0, c=0.0, expected=-1.0
        ),
        # M(alpha, alpha, x) = exp(x)
        FormulaTestCase.value(
            params={"alpha": 1.5, "beta": 1.5, "d": 0.5, "a": -8.0, "b": 8.0},
            x=2.0,
            c=0.0,
            expected=math.exp(2.0) - 0.5,
            rtol=1e-14,
        ),
        # M(1, 2, x) = (exp(x) - 1)/x
        FormulaTestCase.value(
            params={"alpha": 1.0, "beta": 2.0, "d": 2.0, "a": -8.0, "b": 8.0},
            x=5.0,
            c=1.0,
            expected=0.25 * math.expm1(4.0) - 2.0,
            rtol=1e-14,
        ),
        FormulaTestCase.value(
            params={"alpha": 1.0, "beta": 2.0, "d": 0.125, "a": -64.0, "b": 8.0},
            x=-64.0,
            c=0.0,
            expected=1.0 / 64.0 - 0.125,
            rtol=1e-14,
        ),
        # M(1/2, 3/2, -t^2) = sqrt(pi)/2*erf(t)/t
        FormulaTestCase.value(
            params={"alpha": 0.5, "beta": 1.5, "d": 0.25, "a": -16.0, "b": 4.0},
            x=-4.0,
            c=0.0,
            expected=0.25 * math.sqrt(math.pi) * math.erf(2.0) - 0.25,
            rtol=1e-14,
        ),
        # M(-1/2, 1/2, -t^2) = exp(-t^2) + sqrt(pi)*t*erf(t)
        FormulaTestCase.value(
            params={"alpha": -0.5, "beta": 0.5, "d": 0.0, "a": -4.0, "b": 8.0},
            x=-0.5,
            c=0.5,
            expected=math.exp(-1.0) + math.sqrt(math.pi) * math.erf(1.0),
            rtol=1e-14,
        ),
        FormulaTestCase.invalid(params={"alpha": -25.5, "beta": 1.0, "d": 0.0, "a": 0.0, "b": 200.0}),
        FormulaTestCase.invalid(params={"alpha": 20.5, "beta": 1.0, "d": 2.0, "a": -8.0, "b": 8.0}),
        FormulaTestCase.invalid(params={"alpha": -1.0, "beta": 1.0, "d": 0.0, "a": 0.0, "b": 8.0}),  # 1 - x
        FormulaTestCase.invalid(params={"alpha": 1.0, "beta": 0.0, "d": 2.0, "a": -8.0, "b": 8.0}),
        FormulaTestCase.invalid(params={"alpha": 1.0, "beta": 1e-13, "d": 2.0, "a": -8.0, "b": 8.0}),
        FormulaTestCase.invalid(params={"alpha": 1.0, "beta": 20.5, "d": 2.0, "a": -8.0, "b": 100.0}),
        FormulaTestCase.invalid(params={"alpha": -0.5, "beta": 0.5, "d": -1.0, "a": 0.0, "b": 8.0}),
        FormulaTestCase.invalid(params={"alpha": 1.0, "beta": 2.0, "d": 2.0, "a": 8.0, "b": -8.0}),
        FormulaTestCase.invalid(params={"alpha": 1.0, "beta": 2.0, "d": 2.0, "a": -8.0, "b": 1.0}),  # M(b) is below d
        FormulaTestCase.invalid(params={"alpha": -0.5, "beta": 0.5, "d": 0.0, "a": 0.0, "b": 800.0}),  # M overflows
        # M is too small at the lower bound: M(2, 1, x) = (1 + x)*exp(x)
        FormulaTestCase.invalid(params={"alpha": 2.0, "beta": 1.0, "d": 0.0, "a": -400.0, "b": 1.0}),
        FormulaTestCase.interval_bounds(
            params={"alpha": 1.0, "beta": 2.0, "d": 2.0, "a": -8.0, "b": 4.0}, expected=(-8.0, 4.0)
        ),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class KummerFunctionMPresentation(FormulaPresentation, formula=KummerFunctionM):
    """This class declares what a reader sees of `KummerFunctionM`."""

    param_presentations = (
        ParamPresentation(
            "alpha",
            latex_symbol=r"\alpha",
            meaning=(
                "The first parameter of $M$, which the literature calls $a$. The lower it is below 0, the more roots "
                "the function has before it grows."
            ),
        ),
        ParamPresentation(
            "beta",
            latex_symbol=r"\beta",
            meaning=(
                r"The second parameter of $M$, which the literature calls $b$. The further $\param{alpha}$ lies above "
                "it, the more roots the function has left of its growth."
            ),
        ),
        ParamPresentation(
            "d", latex_symbol="d", meaning=r"The level. If $\param{d} = 0$, the roots are those of $M$ itself."
        ),
        ParamPresentation("a", latex_symbol="a", meaning="The lower bound of the interval."),
        ParamPresentation("b", latex_symbol="b", meaning="The upper bound of the interval."),
    )
    expression = r"M(\param{alpha}, \param{beta}, \x - \c) - \param{d}"
    interval = r"[\param{a}, \param{b}]"
    summary = (
        r"Kummer's confluent hypergeometric function minus a level. For a negative $\param{alpha}$, the function has 1 "
        r"to many roots, and then grows in size like an exponential. For a positive $\param{alpha}$, it grows like an "
        "exponential to the right, and in general falls like a power to the left."
    )
    notes = (
        r"$M$ is Kummer's confluent hypergeometric function, also called ${}_1F_1$, which its power series defines: "
        r"$$M(\param{alpha}, \param{beta}, \x) = \sum_{k=0}^{\infty} \frac{(\param{alpha})_k}{(\param{beta})_k} "
        r"\frac{\x^k}{k!},$$ where $(q)_k = q (q + 1) \cdots (q + k - 1)$.",
        r"For $\param{alpha} < 0$, $M$ has $-\param{alpha}$ roots, rounded up to an integer, all at a positive $\x$. "
        r"For $\param{alpha} > \param{beta}$, it has $\param{alpha} - \param{beta}$ roots, rounded up to an integer, "
        r"all at a negative $\x$. Otherwise, it has no root, and the formula needs a level above 0.",
        r"To the right, $M$ grows in size as $e^{\x} \x^{\param{alpha} - \param{beta}}$. To the left, it in general "
        r"behaves as $|\x|^{-\param{alpha}}$, which falls slowly for a positive $\param{alpha}$. If $\param{alpha} - "
        r"\param{beta}$ is 0 or a positive integer, $M$ is $e^{\x}$ times a polynomial, and that tail falls like an "
        "exponential instead.",
        every_root_moves_by_c_note(),
        r"$\x - \c$ is computed exactly, as the sum of 2 floats, and the level is subtracted from a value of $M$ with "
        r"more correct digits than a float holds, so that $f$ is not 0 on a band around a root.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
