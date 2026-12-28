"""This formula is the Whittaker function M, ``M_(kappa,mu)(x*exp(-c))``, right of the start of its domain at 0."""

import math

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
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ScalesX
from sunnbear._core.utils.double_double import two_product
from sunnbear._core.utils.math_functions import HIGHEST_N_DECADES_OF_FUNCTION_VALUES, dd_whittaker_m

# `_HIGHEST_KAPPA` and `_HIGHEST_MU` are the highest parameters for which `dd_whittaker_m` is verified.
_HIGHEST_KAPPA = 30.0
_HIGHEST_MU = 10.0
# `_LOWEST_ABS_FUNCTION_VALUE` is the lowest allowed ``|f|`` at both bounds: f can be close to 0 there without being
# close to a root. Some solvers square the function's values, and the square of a value below
# `_LOWEST_ABS_FUNCTION_VALUE` could underflow.
_LOWEST_ABS_FUNCTION_VALUE = 10.0 ** (-0.5 * HIGHEST_N_DECADES_OF_FUNCTION_VALUES)


class WhittakerFunctionMParamConditions(ParamConditionsEnum):
    """`WhittakerFunctionMParamConditions` holds the conditions on the parameters of `WhittakerFunctionM`."""

    MU_IS_IN_VERIFIED_RANGE = (
        r"$0 \le \param{mu} \le 10$, the range on which the computation of $M_{\param{kappa},\param{mu}}$ is verified"
    )
    KAPPA_IS_IN_RANGE = (
        r"$\param{mu} + \frac{1}{2} < \param{kappa} \le 30$; below this range, the function has no root, and above it, "
        "the computation is not verified"
    )
    BOUNDS_ARE_POSITIVE_AND_ORDERED = r"$0 < \param{a} < \param{b}$"
    BOUNDS_HAVE_OPPOSITE_SIGNS = r"$f$ has opposite signs at both bounds, for $\c = 0$"
    VALUES_AT_BOUNDS_ARE_SQUARABLE = (
        r"$|f| \ge 10^{-150}$ at both bounds, for $\c = 0$, because some solvers square the function's values"
    )


class WhittakerFunctionM(Formula):
    """`WhittakerFunctionM` is ``M_(kappa,mu)(u)``, with ``u = x*exp(-c)``, on ``[a, b]``.

    ``M_(kappa,mu)`` is the solution of ``y'' = (1/4 - kappa/u + (mu^2 - 1/4)/u^2)*y`` that starts as ``u^(mu + 1/2)``
    at 0. It has ``kappa - mu - 1/2`` roots above 0, rounded up to an integer.

    Right of its last root, the function grows in size as ``u^(-kappa)*exp(u/2)``. If ``kappa - mu - 1/2`` is an
    integer, the function falls to 0 there instead, as ``u^kappa*exp(-u/2)``.

    - ``kappa`` is the 1st parameter, above ``mu + 1/2`` and at most 30. The further it lies above ``mu + 1/2``, the
      more roots there are.
    - ``mu`` is the 2nd parameter, from 0 to 10. The higher it is, the flatter the function's start.
    - ``a`` is the lower bound of the interval, and so its distance from 0, where the function's domain starts.
    - ``b`` is the upper bound of the interval.

    A tuple is valid only when the function has opposite signs at both bounds. In general, a ``b`` above 850 is not
    valid either, because `dd_whittaker_m` returns NaN there: Kummer's function, which is a factor of
    ``M_(kappa,mu)``, overflows.

    ``c`` scales x, so that the start of the domain at 0 never moves into the interval. A root at ``x0`` moves to
    ``x0*exp(c)``.

    The formula computes ``u`` and the function in double-double arithmetic, because the terms of the function's series
    nearly cancel next to a root.

    References:
        - NIST Digital Library of Mathematical Functions, §13.14 for the definition and the behavior at 0 and for a
          large argument, and §13.22 for the zeros. https://dlmf.nist.gov/13.14
    """

    number = (2, 7, 8, 3)
    name = "Whittaker function M"
    stable_id = "fanqjg0q"
    param_names = ("kappa", "mu", "a", "b")
    param_conditions = (WhittakerFunctionMParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, kappa: float, mu: float, a: float, b: float) -> float:
        """Evaluate ``M_(kappa,mu)(x*exp(-c))``."""
        return dd_whittaker_m(kappa, mu, two_product(x, math.exp(-c))).hi

    def interval_bounds(self, kappa: float, mu: float, a: float, b: float) -> tuple[float, float]:
        """Return the interval ``[a, b]``."""
        return (a, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 2 recipes: a steep start, and a flat start.

        - A steep start: ``mu`` from 0 to 1.5, with ``kappa`` from 0.5 to 25.
        - A flat start: ``mu`` from 2 to 10, with ``kappa`` from 2 to 25.

        In both, ``a`` runs from 2^-40 to 1, and ``b`` from 8 to 512.
        """
        return (
            ParamSubsetGrid(
                axes=(
                    ParamAxis("kappa", 0.5, 25.0, 0.1),
                    ParamAxis("mu", 0.0, 1.5, 0.25),
                    ParamAxis("a", -40.0, 0.0, 0.5, ParamNotation.POW2),
                    ParamAxis("b", 3.0, 9.0, 0.1, ParamNotation.POW2),
                ),
                n_tuples=280,
                summary=(
                    "The function leaves 0 quickly, has 1 to many roots on its waves, and then in general grows like "
                    "an exponential. The wider the interval, the harder the test problems."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("kappa", 2.0, 25.0, 0.1),
                    ParamAxis("mu", 2.0, 10.0, 0.25),
                    ParamAxis("a", -40.0, 0.0, 0.5, ParamNotation.POW2),
                    ParamAxis("b", 3.0, 9.0, 0.1, ParamNotation.POW2),
                ),
                n_tuples=280,
                summary=(
                    "The function starts flat, up to extremely flat, has 1 to many roots on its waves, and then in "
                    "general grows like an exponential."
                ),
            ),
        )

    def check_param_tuple_validity(self, kappa: float, mu: float, a: float, b: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = WhittakerFunctionMParamConditions
        if not 0.0 <= mu <= _HIGHEST_MU:
            return ParamTupleValidity.new_invalid(conditions.MU_IS_IN_VERIFIED_RANGE)
        elif not mu + 0.5 < kappa <= _HIGHEST_KAPPA:
            return ParamTupleValidity.new_invalid(conditions.KAPPA_IS_IN_RANGE)
        elif not 0.0 < a < b:
            return ParamTupleValidity.new_invalid(conditions.BOUNDS_ARE_POSITIVE_AND_ORDERED)
        elif not self._has_opposite_signs_at_bounds(kappa, mu, a, b):
            return ParamTupleValidity.new_invalid(conditions.BOUNDS_HAVE_OPPOSITE_SIGNS)

        abs_value_at_a = abs(self.parametrized_fun(a, 0.0, kappa, mu, a, b))
        abs_value_at_b = abs(self.parametrized_fun(b, 0.0, kappa, mu, a, b))
        if not min(abs_value_at_a, abs_value_at_b) >= _LOWEST_ABS_FUNCTION_VALUE:
            return ParamTupleValidity.new_invalid(conditions.VALUES_AT_BOUNDS_ARE_SQUARABLE)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        # M_(2,1/2)(x) = x*(1 - x/2)*exp(-x/2)
        FormulaTestCase.value(params={"kappa": 2.0, "mu": 0.5, "a": 0.25, "b": 8.0}, x=2.0, c=0.0, expected=0.0),
        FormulaTestCase.value(
            params={"kappa": 2.0, "mu": 0.5, "a": 0.25, "b": 8.0},
            x=4.0,
            c=0.0,
            expected=-4.0 * math.exp(-2.0),
            rtol=1e-14,
        ),
        # c = log(2) scales x by 1/2
        FormulaTestCase.value(
            params={"kappa": 2.0, "mu": 0.5, "a": 0.25, "b": 8.0},
            x=8.0,
            c=math.log(2.0),
            expected=-4.0 * math.exp(-2.0),
            rtol=1e-14,
        ),
        # M_(5/2,1)(x) = x^(3/2)*(1 - x/3)*exp(-x/2)
        FormulaTestCase.value(
            params={"kappa": 2.5, "mu": 1.0, "a": 0.25, "b": 8.0},
            x=1.0,
            c=0.0,
            expected=2.0 / 3.0 * math.exp(-0.5),
            rtol=1e-14,
        ),
        FormulaTestCase.invalid(params={"kappa": 2.0, "mu": -0.25, "a": 0.25, "b": 8.0}),
        FormulaTestCase.invalid(params={"kappa": 12.0, "mu": 10.5, "a": 0.25, "b": 64.0}),
        FormulaTestCase.invalid(params={"kappa": 30.5, "mu": 0.5, "a": 0.25, "b": 256.0}),
        FormulaTestCase.invalid(params={"kappa": 1.0, "mu": 0.5, "a": 0.25, "b": 8.0}),  # no root
        FormulaTestCase.invalid(params={"kappa": 2.0, "mu": 0.5, "a": 0.0, "b": 8.0}),
        FormulaTestCase.invalid(params={"kappa": 2.0, "mu": 0.5, "a": 8.0, "b": 0.25}),
        FormulaTestCase.invalid(params={"kappa": 3.0, "mu": 0.5, "a": 0.25, "b": 8.0}),  # 2 roots, so the same sign
        FormulaTestCase.invalid(params={"kappa": 2.0, "mu": 0.5, "a": 2.0**-510, "b": 8.0}),  # f too small at a
        FormulaTestCase.invalid(params={"kappa": 2.0, "mu": 0.5, "a": 0.25, "b": 800.0}),  # f too small at b
        FormulaTestCase.interval_bounds(params={"kappa": 2.0, "mu": 0.5, "a": 0.25, "b": 8.0}, expected=(0.25, 8.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class WhittakerFunctionMPresentation(FormulaPresentation, formula=WhittakerFunctionM):
    """This class declares what a reader sees of `WhittakerFunctionM`."""

    param_presentations = (
        ParamPresentation(
            "kappa",
            latex_symbol=r"\kappa",
            meaning=r"The further $\param{kappa}$ lies above $\param{mu} + \frac{1}{2}$, the more roots there are.",
        ),
        ParamPresentation(
            "mu",
            latex_symbol=r"\mu",
            meaning=r"Next to 0, the function is about $\tmp{u}^{\param{mu} + 1/2}$, so a higher $\param{mu}$ gives a "
            "flatter start.",
        ),
        ParamPresentation(
            "a",
            latex_symbol="a",
            meaning="The lower bound of the interval, which is also its distance from 0.",
        ),
        ParamPresentation("b", latex_symbol="b", meaning="The upper bound of the interval."),
    )
    definitions = ((r"\tmp{u}", r"\x e^{-\c}"),)
    expression = r"M_{\param{kappa},\param{mu}}(\tmp{u})"
    interval = r"[\param{a}, \param{b}]"
    summary = (
        "The Whittaker function M of 2 real parameters. It starts at 0 like a power of its argument, has 1 to many "
        "roots on its waves, and then in general grows like an exponential."
    )
    notes = (
        r"$M_{\param{kappa},\param{mu}}(\x)$ is the Whittaker function M: the solution of "
        r"$y'' = \left(\frac{1}{4} - \frac{\param{kappa}}{\x} + \frac{\param{mu}^2 - 1/4}{\x^2}\right) y$ that starts "
        r"as $\x^{\param{mu} + 1/2}$ at 0.",
        r"The function has $\param{kappa} - \param{mu} - \frac{1}{2}$ roots above 0, rounded up to an integer. The "
        "interval can leave out some of them.",
        r"Right of its last root, the function in general grows in size as $\x^{-\param{kappa}} e^{\x/2}$. If "
        r"$\param{kappa} - \param{mu} - \frac{1}{2}$ is an integer, the function falls to 0 instead, as "
        r"$\x^{\param{kappa}} e^{-\x/2}$.",
        r"$\c$ stretches the curve along the x-axis, so every root is multiplied by $e^{\c}$. Each root stays the same "
        r"point of the curve for every $\c$. A shift could move 0, where the function's domain starts, into the "
        "interval.",
        r"$\tmp{u}$ and the function are computed with more digits than a float holds, because the function is "
        "computed as a sum whose terms nearly cancel next to a root.",
    )
    effect_of_c = ScalesX()
