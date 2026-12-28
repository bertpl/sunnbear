"""This formula is the defining equation of the Lambert W function, ``u*exp(u) - r*exp(r)``, whose root is ``u = r``."""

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
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY
from sunnbear._core.utils.math_functions import HIGHEST_ABS_FUNCTION_VALUE


class LambertWEquationParamConditions(ParamConditionsEnum):
    """`LambertWEquationParamConditions` holds the conditions on the parameters of `LambertWEquation`."""

    D_IS_POSITIVE = r"$\param{d} > 0$"
    ROOT_IS_INSIDE_INTERVAL = r"$\param{d} - 1 < \param{b}$, so that the root lies inside the interval"
    VALUE_AT_UPPER_BOUND_IS_SQUARABLE = (
        r"$|f| \le 10^{150}$ at the upper bound, for $\c = 0$, because some solvers square the function's values; this "
        r"holds up to about $\param{b} = 340$"
    )


class LambertWEquation(Formula):
    """`LambertWEquation` is ``u*exp(u) - r*exp(r)`` with ``u = x - d*c`` and ``r = d - 1``, on ``[-1, b]``.

    The Lambert W function ``W(y)`` is the solution ``u`` of ``u*exp(u) = y``. The formula is that equation at the level
    ``y = r*exp(r)``, so its root is ``u = W(r*exp(r)) = r``.

    The formula's parameter ``d`` sets the root ``r = d - 1``, not the level, because computing ``r`` from a level
    would need an implementation of ``W``.

    ``u*exp(u)`` has its minimum ``-1/e`` at ``u = -1``, where the main branch of ``W`` starts, so on ``[-1, b]``
    the function increases and has 1 root.

    - ``d`` is the distance from the minimum of ``u*exp(u)`` to the root when ``c = 0``, any value above 0. For a small
      ``d``, the root lies next to the minimum, where the slope of ``u*exp(u)`` is small.
    - ``b`` is the upper bound of the interval, above the root ``d - 1``. The function has to stay at or below 10^150
      there.

    ``c`` shifts x by ``d*c``, so the root lies at ``x = d - 1 + d*c``. With a shift by ``c`` alone, calibration would
    find no range of ``c`` for a small ``d``, because the root ``d - 1 + c`` would leave the
    interval for any ``c`` below ``-d``.

    The function is computed as ``(u - r)*exp(u) + r*exp(r)*expm1(u - r)``, which equals ``u*exp(u) - r*exp(r)``.
    Subtracting the 2 products would cancel their leading digits next to the root, and round the function to 0 on an
    interval of x around the root when the root lies next to the minimum.

    References:
        - NIST Digital Library of Mathematical Functions, §4.13, for the Lambert W function. https://dlmf.nist.gov/4.13
    """

    number = (2, 4, 3)
    name = "Lambert W equation"
    stable_id = "p7h5lziv"
    param_names = ("d", "b")
    param_conditions = (LambertWEquationParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, d: float, b: float) -> float:
        """Evaluate ``u*exp(u) - r*exp(r)`` as ``(u - r)*exp(u) + r*exp(r)*expm1(u - r)``."""
        u = x - d * c
        r = d - 1.0
        return (u - r) * math.exp(u) + r * math.exp(r) * math.expm1(u - r)

    def interval_bounds(self, d: float, b: float) -> tuple[float, float]:
        """Return the interval ``[-1, b]``."""
        return (-1.0, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 2 recipes: a root near the minimum or partway up the exponential growth, and a root further up.

        - Near the minimum or partway up: ``d`` from 10^-8 to 10, and ``b`` from 10^-1 to 10^3.
        - Further up: ``d`` from 2 to 100, and ``b`` from 10 to 10^3.

        No value of a parameter stands out as the one to hold fixed, so each recipe is a spread subset of the pairs of
        ``d`` and ``b``.

        `check_param_tuple_validity` drops the pairs with ``d - 1 >= b``, which put the root outside the interval, and
        those with a ``b`` at which the function is too large.
        """
        return (
            ParamSubsetGrid(
                axes=(
                    ParamAxis("d", -8.0, 1.0, 0.05, ParamNotation.POW10),
                    ParamAxis("b", -1.0, 3.0, 0.05, ParamNotation.POW10),
                ),
                n_tuples=330,
                summary=(
                    "The root lies anywhere from almost at the function's minimum, where the function is nearly flat, "
                    "to partway up its exponential growth. Roots close to the minimum and wide intervals are the "
                    "hardest. A root still closer to the minimum is easier to find."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("d", 2.0, 100.0, 1.0),
                    ParamAxis("b", 1.0, 3.0, 0.05, ParamNotation.POW10),
                ),
                n_tuples=180,
                summary=(
                    "The root lies further up the exponential growth, which goes on far beyond the root in the wider "
                    "intervals. Wider intervals are harder. The difficulty levels off for a root still further up."
                ),
            ),
        )

    def check_param_tuple_validity(self, d: float, b: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = LambertWEquationParamConditions
        if not d > 0.0:
            return ParamTupleValidity.new_invalid(conditions.D_IS_POSITIVE)
        elif not d - 1.0 < b:
            return ParamTupleValidity.new_invalid(conditions.ROOT_IS_INSIDE_INTERVAL)

        try:
            abs_value_at_b = abs(self.parametrized_fun(b, 0.0, d, b))
        except OverflowError:
            abs_value_at_b = math.inf
        if not abs_value_at_b <= HIGHEST_ABS_FUNCTION_VALUE:
            return ParamTupleValidity.new_invalid(conditions.VALUE_AT_UPPER_BOUND_IS_SQUARABLE)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"d": 1.0, "b": 1.0}, x=0.0, c=0.0, expected=0.0),  # the root, at x = d - 1
        FormulaTestCase.value(params={"d": 1.0, "b": 1.0}, x=1.0, c=0.0, expected=math.e),  # 1*e^1 - 0
        FormulaTestCase.value(params={"d": 2.0, "b": 2.0}, x=1.5, c=0.25, expected=0.0),  # the root, at d - 1 + d*c
        FormulaTestCase.value(
            params={"d": 0.5, "b": 1.0}, x=-1.0, c=0.0, expected=-math.exp(-1.0) + 0.5 * math.exp(-0.5), rtol=1e-14
        ),
        FormulaTestCase.invalid(params={"d": 0.0, "b": 1.0}),
        FormulaTestCase.invalid(params={"d": 3.0, "b": 2.0}),  # the root, at 2, lies beyond b
        FormulaTestCase.invalid(params={"d": 1.0, "b": 341.0}),  # f too large at the upper bound
        FormulaTestCase.invalid(params={"d": 1.0, "b": 1000.0}),  # exp(b) overflows
        FormulaTestCase.interval_bounds(params={"d": 1.0, "b": 10.0}, expected=(-1.0, 10.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class LambertWEquationPresentation(FormulaPresentation, formula=LambertWEquation):
    """This class declares what a reader sees of `LambertWEquation`."""

    param_presentations = (
        ParamPresentation(
            "d", latex_symbol="d", meaning=r"The distance from the minimum of $\tmp{u} e^{\tmp{u}}$ to the root."
        ),
        ParamPresentation("b", latex_symbol="b"),
    )
    definitions = (
        (r"\tmp{u}", r"\x - \param{d} \c"),
        (r"\tmp{r}", r"\param{d} - 1"),
    )
    expression = r"\tmp{u} e^{\tmp{u}} - \tmp{r} e^{\tmp{r}}"
    interval = r"[-1, \param{b}]"
    summary = (
        r"The defining equation of the Lambert W function, $\tmp{u} e^{\tmp{u}} = \tmp{r} e^{\tmp{r}}$, with the "
        r"root next to the minimum of $\tmp{u} e^{\tmp{u}}$ for a small $\param{d}$."
    )
    notes = (
        r"$f$ is computed as $$(\tmp{u} - \tmp{r}) e^{\tmp{u}} + \tmp{r} e^{\tmp{r}} (e^{\tmp{u} - \tmp{r}} - 1),$$ "
        r"which keeps full precision next to the root.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=lambda d: d)
