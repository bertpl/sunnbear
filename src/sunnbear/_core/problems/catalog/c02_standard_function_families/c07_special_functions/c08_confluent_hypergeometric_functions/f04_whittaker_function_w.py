"""This formula is the Whittaker function W, ``W_(kappa,mu)(x*exp(-c))``, right of the start of its domain at 0."""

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
from sunnbear._core.utils.math_functions import HIGHEST_N_DECADES_OF_FUNCTION_VALUES, dd_whittaker_w

# `_HIGHEST_KAPPA` and `_HIGHEST_MU` are the highest parameters for which `dd_whittaker_w` is verified.
_HIGHEST_KAPPA = 25.0
_HIGHEST_MU = 5.0
# `_LOWEST_ABS_FUNCTION_VALUE` is the lowest allowed ``|f|`` at both bounds: f can be close to 0 there without being
# close to a root. Some solvers square the function's values, and the square of a value below
# `_LOWEST_ABS_FUNCTION_VALUE` could underflow.
_LOWEST_ABS_FUNCTION_VALUE = 10.0 ** (-0.5 * HIGHEST_N_DECADES_OF_FUNCTION_VALUES)


class WhittakerFunctionWParamConditions(ParamConditionsEnum):
    """`WhittakerFunctionWParamConditions` holds the conditions on the parameters of `WhittakerFunctionW`."""

    MU_IS_IN_VERIFIED_RANGE = (
        r"$0 \le \param{mu} \le 5$, the range on which the computation of $W_{\param{kappa},\param{mu}}$ is verified"
    )
    KAPPA_IS_IN_RANGE = (
        r"$\param{mu} + \frac{1}{2} < \param{kappa} \le 25$; below this range, the function has no root, and above it, "
        "the computation is not verified"
    )
    BOUNDS_ARE_POSITIVE_AND_ORDERED = r"$0 < \param{a} < \param{b}$"
    BOUNDS_HAVE_OPPOSITE_SIGNS = r"$f$ has opposite signs at both bounds, for $\c = 0$"
    VALUES_AT_BOUNDS_ARE_SQUARABLE = (
        r"$|f| \ge 10^{-150}$ at both bounds, for $\c = 0$, because some solvers square the function's values"
    )


class WhittakerFunctionW(Formula):
    """`WhittakerFunctionW` is ``W_(kappa,mu)(u)``, with ``u = x*exp(-c)``, on ``[a, b]``.

    ``W_(kappa,mu)`` is the solution of ``y'' = (1/4 - kappa/u + (mu^2 - 1/4)/u^2)*y`` that behaves as
    ``u^kappa*exp(-u/2)`` for a large ``u``. It has ``kappa - mu - 1/2`` roots above 0, rounded up to an integer.

    Next to 0, the function in general behaves as a constant times ``u^(1/2 - mu)``, with a further factor ``ln(u)`` at
    ``mu = 0``. If ``kappa - mu - 1/2`` is an integer, the function starts as a constant times ``u^(mu + 1/2)``
    instead.

    - ``kappa`` is the 1st parameter, above ``mu + 1/2`` and at most 25. The further it lies above ``mu + 1/2``, the
      more roots there are.
    - ``mu`` is the 2nd parameter, from 0 to 5. Above 1/2, the function in general has a pole at 0, which is steeper
      for a higher ``mu``.
    - ``a`` is the lower bound of the interval, and so its distance from 0, where the function's domain starts.
    - ``b`` is the upper bound of the interval.

    A tuple is valid only when the function has opposite signs at both bounds.

    ``c`` scales x, so that the start of the domain at 0 never moves into the interval. A root at ``x0`` moves to
    ``x0*exp(c)``.

    The formula computes ``u`` and the function in double-double arithmetic, because the terms of the function's series
    nearly cancel next to a root.

    References:
        - NIST Digital Library of Mathematical Functions, §13.14 for the definition and the behavior at 0 and for a
          large argument, and §13.22 for the zeros. https://dlmf.nist.gov/13.14
    """

    number = (2, 7, 8, 4)
    name = "Whittaker function W"
    stable_id = "xqcliss5"
    param_names = ("kappa", "mu", "a", "b")
    param_conditions = (WhittakerFunctionWParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, kappa: float, mu: float, a: float, b: float) -> float:
        """Evaluate ``W_(kappa,mu)(x*exp(-c))``."""
        return dd_whittaker_w(kappa, mu, two_product(x, math.exp(-c))).hi

    def interval_bounds(self, kappa: float, mu: float, a: float, b: float) -> tuple[float, float]:
        """Return the interval ``[a, b]``."""
        return (a, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 2 recipes: no pole at 0, and next to a pole at 0.

        - No pole at 0: ``mu`` from 0 to 0.5, with ``kappa`` from 0.5 to 25.
        - Next to a pole at 0: ``mu`` from 0.75 to 5, with ``kappa`` from 1 to 25.

        In both, ``a`` runs from 2^-40 to 1, and ``b`` from 10 to 650.
        """
        return (
            ParamSubsetGrid(
                axes=(
                    ParamAxis("kappa", 0.5, 25.0, 0.1),
                    ParamAxis("mu", 0.0, 0.5, 0.05),
                    ParamAxis("a", -40.0, 0.0, 0.5, ParamNotation.POW2),
                    ParamAxis("b", 10.0, 650.0, 10.0),
                ),
                n_tuples=280,
                summary=(
                    "The function has 1 to many roots on its waves, and then falls to 0 like an exponential. Next to "
                    "0 it stays finite."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("kappa", 1.0, 25.0, 0.1),
                    ParamAxis("mu", 0.75, 5.0, 0.25),
                    ParamAxis("a", -40.0, 0.0, 0.5, ParamNotation.POW2),
                    ParamAxis("b", 10.0, 650.0, 10.0),
                ),
                n_tuples=300,
                summary=(
                    "The function has a pole at 0 in most test problems, then 1 to many roots on its waves, and then "
                    "a tail that falls to 0 like an exponential."
                ),
            ),
        )

    def check_param_tuple_validity(self, kappa: float, mu: float, a: float, b: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = WhittakerFunctionWParamConditions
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
        # W_(2,1/2)(x) = x*(x - 2)*exp(-x/2)
        FormulaTestCase.value(params={"kappa": 2.0, "mu": 0.5, "a": 0.25, "b": 8.0}, x=2.0, c=0.0, expected=0.0),
        FormulaTestCase.value(
            params={"kappa": 2.0, "mu": 0.5, "a": 0.25, "b": 8.0},
            x=4.0,
            c=0.0,
            expected=8.0 * math.exp(-2.0),
            rtol=1e-14,
        ),
        # c = log(2) scales x by 1/2
        FormulaTestCase.value(
            params={"kappa": 2.0, "mu": 0.5, "a": 0.25, "b": 8.0},
            x=8.0,
            c=math.log(2.0),
            expected=8.0 * math.exp(-2.0),
            rtol=1e-14,
        ),
        # W_(5/4,1/4)(x) = x^(1/4)*(x - 1/2)*exp(-x/2)
        FormulaTestCase.value(
            params={"kappa": 1.25, "mu": 0.25, "a": 0.25, "b": 8.0},
            x=1.0,
            c=0.0,
            expected=0.5 * math.exp(-0.5),
            rtol=1e-14,
        ),
        FormulaTestCase.invalid(params={"kappa": 2.0, "mu": -0.25, "a": 0.25, "b": 8.0}),
        FormulaTestCase.invalid(params={"kappa": 7.0, "mu": 5.5, "a": 0.25, "b": 64.0}),
        FormulaTestCase.invalid(params={"kappa": 25.5, "mu": 0.5, "a": 0.25, "b": 256.0}),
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
class WhittakerFunctionWPresentation(FormulaPresentation, formula=WhittakerFunctionW):
    """This class declares what a reader sees of `WhittakerFunctionW`."""

    param_presentations = (
        ParamPresentation(
            "kappa",
            latex_symbol=r"\kappa",
            meaning=r"The further $\param{kappa}$ lies above $\param{mu} + \frac{1}{2}$, the more roots there are.",
        ),
        ParamPresentation(
            "mu",
            latex_symbol=r"\mu",
            meaning=r"Next to 0, the function in general behaves as a constant times $\tmp{u}^{1/2 - \param{mu}}$, so "
            r"a $\param{mu}$ above $\frac{1}{2}$ gives a pole at 0.",
        ),
        ParamPresentation(
            "a",
            latex_symbol="a",
            meaning="The lower bound of the interval, which is also its distance from 0.",
        ),
        ParamPresentation("b", latex_symbol="b", meaning="The upper bound of the interval."),
    )
    definitions = ((r"\tmp{u}", r"\x e^{-\c}"),)
    expression = r"W_{\param{kappa},\param{mu}}(\tmp{u})"
    interval = r"[\param{a}, \param{b}]"
    summary = (
        "The Whittaker function W of 2 real parameters. Its domain starts at 0, where the function in general has a "
        "pole or an infinite slope. The function then has 1 to many roots on its waves, and falls to 0 like an "
        "exponential."
    )
    notes = (
        r"$W_{\param{kappa},\param{mu}}(\x)$ is the Whittaker function W: the solution of "
        r"$y'' = \left(\frac{1}{4} - \frac{\param{kappa}}{\x} + \frac{\param{mu}^2 - 1/4}{\x^2}\right) y$ that behaves "
        r"as $\x^{\param{kappa}} e^{-\x/2}$ for a large $\x$. In physics, it describes an electron in the field of an "
        "atom's nucleus.",
        r"The function has $\param{kappa} - \param{mu} - \frac{1}{2}$ roots above 0, rounded up to an integer. The "
        "interval can leave out some of them.",
        r"Next to 0, the function in general has a pole if $\param{mu} > \frac{1}{2}$, and stays finite otherwise. If "
        r"$\param{kappa} - \param{mu} - \frac{1}{2}$ is an integer, the function has no pole, and starts as a "
        r"constant times $\x^{\param{mu} + 1/2}$.",
        r"$\c$ stretches the curve along the x-axis, so every root is multiplied by $e^{\c}$. Each root stays the same "
        r"point of the curve for every $\c$. A shift could move 0, where the function's domain starts, into the "
        "interval.",
        r"$\tmp{u}$ and the function are computed with more digits than a float holds, because the function is "
        "computed as a sum whose terms nearly cancel next to a root.",
    )
    effect_of_c = ScalesX()
