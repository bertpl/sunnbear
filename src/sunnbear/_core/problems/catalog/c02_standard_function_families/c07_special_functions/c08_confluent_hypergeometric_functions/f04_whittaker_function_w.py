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
from sunnbear._core.utils.math_functions import HIGHEST_ABS_FUNCTION_VALUE, LOWEST_ABS_FUNCTION_VALUE, dd_whittaker_w

# `_HIGHEST_KAPPA` and `_HIGHEST_MU` are the highest parameters for which `dd_whittaker_w` is verified.
_HIGHEST_KAPPA = 30.0
_HIGHEST_MU = 10.0


class WhittakerFunctionWParamConditions(ParamConditionsEnum):
    """`WhittakerFunctionWParamConditions` holds the conditions on the parameters of `WhittakerFunctionW`."""

    MU_IS_IN_VERIFIED_RANGE = (
        r"$0 \le \param{mu} \le 10$, the range on which the computation of $W_{\param{kappa},\param{mu}}$ is verified; "
        r"from $\param{mu}$ of about 25 on, it loses digits"
    )
    KAPPA_IS_IN_RANGE = (
        r"$\param{mu} + \frac{1}{2} < \param{kappa} \le 30$; below this range, the function has no root, and above it, "
        r"the computation is not verified, and loses digits from $\param{kappa}$ of about 40 on"
    )
    BOUNDS_ARE_POSITIVE_AND_ORDERED = r"$0 < \param{a} < \param{b}$"
    VALUES_AT_BOUNDS_ARE_SQUARABLE = (
        r"$10^{-150} \le |f| \le 10^{150}$ at both bounds, for $\c = 0$, because some solvers square the function's "
        "values"
    )
    BOUNDS_HAVE_OPPOSITE_SIGNS = r"$f$ has opposite signs at both bounds, for $\c = 0$"


class WhittakerFunctionW(Formula):
    """`WhittakerFunctionW` is ``W_(kappa,mu)(u)``, with ``u = x*exp(-c)``, on ``[a, b]``.

    ``W_(kappa,mu)`` is the solution of ``y'' = (1/4 - kappa/u + (mu^2 - 1/4)/u^2)*y`` that behaves as
    ``u^kappa*exp(-u/2)`` for a large ``u``. It has ``kappa - mu - 1/2`` roots above 0, rounded up to an integer.

    Next to 0, the function in general behaves as a constant times ``u^(1/2 - mu)``, with a further factor ``ln(u)`` at
    ``mu = 0``. If ``kappa - mu - 1/2`` is an integer, the function starts as a constant times ``u^(mu + 1/2)``
    instead.

    - ``kappa`` is the 1st parameter, above ``mu + 1/2`` and at most 30. The further it lies above ``mu + 1/2``, the
      more roots there are.
    - ``mu`` is the 2nd parameter, from 0 to 10. Above 1/2, the function in general has a pole at 0, which is steeper
      for a higher ``mu``.
    - ``a`` is the lower bound of the interval, and so its distance from 0, where the function's domain starts.
    - ``b`` is the upper bound of the interval.

    A tuple is valid only when the function has opposite signs at both bounds, and its size there lies between
    `LOWEST_ABS_FUNCTION_VALUE` and `HIGHEST_ABS_FUNCTION_VALUE`. That limits ``b`` to about 700 for a low
    ``kappa``, and to more for a higher one.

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

        - No pole at 0: ``mu`` from 0 to 0.5, with ``kappa`` from 0.5 to 30.
        - Next to a pole at 0: ``mu`` from 0.75 to 10, with ``kappa`` from 1 to 30.

        In both, ``a`` runs from 2^-40 to 1, and ``b`` from 10 to 800.
        """
        return (
            ParamSubsetGrid(
                axes=(
                    ParamAxis("kappa", 0.5, 30.0, 0.1),
                    ParamAxis("mu", 0.0, 0.5, 0.05),
                    ParamAxis("a", -40.0, 0.0, 0.5, ParamNotation.POW2),
                    ParamAxis("b", 10.0, 800.0, 10.0),
                ),
                n_tuples=310,
                summary=(
                    "The function has 1 to many roots on its waves, and then falls to 0 like an exponential. Next to "
                    "0 it stays finite. The difficulty levels off as the interval gets wider, and more roots hardly "
                    "change it."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("kappa", 1.0, 30.0, 0.1),
                    ParamAxis("mu", 0.75, 10.0, 0.25),
                    ParamAxis("a", -40.0, 0.0, 0.5, ParamNotation.POW2),
                    ParamAxis("b", 10.0, 800.0, 10.0),
                ),
                n_tuples=310,
                summary=(
                    "The function has a pole at 0 in most test problems, then 1 to many roots on its waves, and then "
                    "a tail that falls to 0 like an exponential. The steeper the pole, the harder the test problems, "
                    "until the difficulty levels off."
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

        for bound in (a, b):
            # where the computation of W overflows, the value is NaN, and the comparison is False
            abs_value = abs(self.parametrized_fun(bound, 0.0, kappa, mu, a, b))
            if not LOWEST_ABS_FUNCTION_VALUE <= abs_value <= HIGHEST_ABS_FUNCTION_VALUE:
                return ParamTupleValidity.new_invalid(conditions.VALUES_AT_BOUNDS_ARE_SQUARABLE)
        if not self._has_opposite_signs_at_bounds(kappa, mu, a, b):
            return ParamTupleValidity.new_invalid(conditions.BOUNDS_HAVE_OPPOSITE_SIGNS)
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
        FormulaTestCase.invalid(params={"kappa": 12.0, "mu": 10.5, "a": 0.25, "b": 64.0}),
        FormulaTestCase.invalid(params={"kappa": 30.5, "mu": 0.5, "a": 0.25, "b": 256.0}),
        FormulaTestCase.invalid(params={"kappa": 1.0, "mu": 0.5, "a": 0.25, "b": 8.0}),  # no root
        FormulaTestCase.invalid(params={"kappa": 2.0, "mu": 0.5, "a": 0.0, "b": 8.0}),
        FormulaTestCase.invalid(params={"kappa": 2.0, "mu": 0.5, "a": 8.0, "b": 0.25}),
        FormulaTestCase.invalid(params={"kappa": 3.0, "mu": 0.5, "a": 0.25, "b": 8.0}),  # 2 roots, so the same sign
        FormulaTestCase.invalid(params={"kappa": 2.0, "mu": 0.5, "a": 2.0**-510, "b": 8.0}),  # f too small at a
        FormulaTestCase.invalid(params={"kappa": 2.0, "mu": 0.5, "a": 0.25, "b": 800.0}),  # f too small at b
        FormulaTestCase.invalid(params={"kappa": 29.8, "mu": 10.0, "a": 2.0**-45, "b": 64.0}),  # f too large at a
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
