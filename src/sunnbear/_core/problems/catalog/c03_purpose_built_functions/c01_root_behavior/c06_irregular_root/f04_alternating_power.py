"""This formula is a signed power of ``u = x - c`` whose power switches between ``p`` and ``1/p`` toward the root."""

import math

from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamConditionsEnum,
    ParamNotation,
    ParamProductGrid,
    ParamRecipe,
    ParamTupleValidity,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY
from sunnbear._core.utils.math_functions import TINY_LINEAR_TERM_SLOPE, signed_power, tiny_linear_term


class AlternatingPowerParamConditions(ParamConditionsEnum):
    """`AlternatingPowerParamConditions` holds the conditions on the parameters of `AlternatingPower`."""

    P_IS_ABOVE_1 = r"$\param{p} > 1$"
    Q_IS_ABOVE_1 = r"$\param{q} > 1$"


class AlternatingPower(Formula):
    """`AlternatingPower` is the `signed_power` of ``u = x - c`` with 2 powers in turn, plus a tiny linear term.

    The interval is ``[-1, 1]``. The distances to the root are divided into layers: layer ``k`` holds the distances from
    ``q^k`` up to ``q^(k+1)``, so the layers shrink toward the root by the factor ``q``.

    - In the layers with an even ``k``, the power is ``1/p``, so f looks like a function with a steep root.
    - In the layers with an odd ``k``, the power is ``p``, so f looks like a function with a flat root.

    f jumps at each border between 2 layers, and never changes sign there, so its only root is ``x = c``.

    Neither power is 1. If the powers were ``p`` and 1, f would be a line in every other layer, and a solver that draws
    a line through 2 x-values in such layers would find the root at once.

    ``c`` shifts x, so the root and the layers move with it.

    ``p`` needs no upper limit, because the c-range gets narrower as ``p`` grows. So ``abs(f)`` stays far below
    `HIGHEST_ABS_FUNCTION_VALUE`, also in a layer inside the interval, where the search for the c-range does not check
    it.

    The linear term keeps the function from being exactly 0 next to its root, where a large power of ``abs(u)``
    underflows, as `SignedPower1` explains for the same term.
    """

    number = (3, 1, 6, 4)
    name = "Alternating power"
    stable_id = "bqgck3do"
    param_names = ("p", "q")
    param_conditions = (AlternatingPowerParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, p: float, q: float) -> float:
        """Evaluate the signed power of the layer that holds ``x - c`` plus the linear term, or 0 at the root.

        `math.log2` is exact at a power of 2, so the borders between the layers are exact if ``q`` is a power of 2 with
        a whole exponent.
        """
        u = x - c
        if u == 0.0:
            return 0.0
        elif math.floor(math.log2(abs(u)) / math.log2(q)) % 2 == 0:
            return signed_power(u, 1.0 / p) + tiny_linear_term(u)
        else:
            return signed_power(u, p) + tiny_linear_term(u)

    def interval_bounds(self, p: float, q: float) -> tuple[float, float]:
        """Return the interval ``[-1, 1]``."""
        return (-1.0, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 5 recipes: 4 by how far the 2 powers lie from 1, and 1 with wide layers.

        - ``p`` stops at 2^2 in the recipe of powers moderately far from 1 and in the one with wide layers, because
          larger powers make the size of f vary by many orders of magnitude over much of the interval. The recipe of
          the powers furthest from 1 covers the larger powers.
        - ``p`` stops at 2^5 in that last recipe, because the test problems get easier again at a larger ``p``.
        """
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("p", 0.01, 0.5, 0.01, ParamNotation.POW2),
                    ParamAxis("q", 0.1, 4.0, 0.1, ParamNotation.POW2),
                ),
                n_tuples=130,
                summary=(
                    "The root is slightly flat and slightly steep in turn. The more the flat and the steep parts "
                    "differ, the harder the test problems."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("p", 0.5, 2.0, 0.05, ParamNotation.POW2),
                    ParamAxis("q", 0.1, 4.0, 0.1, ParamNotation.POW2),
                ),
                n_tuples=80,
                summary="The root is clearly flat and clearly steep in turn, with large jumps at the changes.",
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("p", 0.05, 2.0, 0.05, ParamNotation.POW2),
                    ParamAxis("q", 4.0, 16.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=50,
                summary=(
                    "The function switches between flat and steep less often, down to only a few times between a bound "
                    "and the root."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("p", 0.0001, 0.01, 0.0001, ParamNotation.POW2),
                    ParamAxis("q", 0.1, 4.0, 0.1, ParamNotation.POW2),
                ),
                n_tuples=30,
                summary=(
                    "Almost a straight line, with tiny jumps, which gives the easiest test problems of this formula."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("p", 2.0, 5.0, 0.1, ParamNotation.POW2),
                    ParamAxis("q", 0.1, 16.0, 0.1, ParamNotation.POW2),
                ),
                n_tuples=40,
                summary=(
                    "The root is very to extremely flat and very to extremely steep in turn, which gives the hardest "
                    "test problems of this formula."
                ),
            ),
        )

    def check_param_tuple_validity(self, p: float, q: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = AlternatingPowerParamConditions
        if not p > 1.0:
            return ParamTupleValidity.new_invalid(conditions.P_IS_ABOVE_1)
        elif not q > 1.0:
            return ParamTupleValidity.new_invalid(conditions.Q_IS_ABOVE_1)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        # at q = 2, the power is p = 2 at distances from 1/2 up to 1, and 1/p from 1/4 up to 1/2 and from 1 up to 2
        FormulaTestCase.value(params={"p": 2.0, "q": 2.0}, x=0.75, c=0.0, expected=0.5625, rtol=1e-14),
        FormulaTestCase.value(params={"p": 2.0, "q": 2.0}, x=-0.5, c=0.0, expected=-0.25, rtol=1e-14),
        FormulaTestCase.value(params={"p": 2.0, "q": 2.0}, x=-0.25, c=0.0, expected=-0.5, rtol=1e-14),
        FormulaTestCase.value(params={"p": 2.0, "q": 2.0}, x=1.0, c=-0.44, expected=1.2, rtol=1e-14),
        FormulaTestCase.value(params={"p": 2.0, "q": 2.0}, x=0.75, c=0.5, expected=0.5, rtol=1e-14),  # c moves the root
        FormulaTestCase.value(params={"p": 2.0, "q": 2.0}, x=0.25, c=0.25, expected=0.0),  # x is the root
        # the power of abs(u) underflows to 0, so only the linear term is left
        FormulaTestCase.value(
            params={"p": 400.0, "q": 2.0},
            x=0.125,
            c=0.0,
            expected=0.125 * TINY_LINEAR_TERM_SLOPE,
            rtol=1e-12,
            atol=0.0,
        ),
        FormulaTestCase.invalid(params={"p": 1.0, "q": 2.0}),  # f is a straight line
        FormulaTestCase.invalid(params={"p": 2.0, "q": 1.0}),
        FormulaTestCase.interval_bounds(params={"p": 2.0, "q": 2.0}, expected=(-1.0, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class AlternatingPowerPresentation(FormulaPresentation, formula=AlternatingPower):
    """This class declares what a reader sees of `AlternatingPower`."""

    param_presentations = (
        ParamPresentation(
            "p",
            latex_symbol="p",
            meaning=(
                r"The distances to the root are divided into layers. The power is $\param{p}$ in every other layer, "
                r"and $\frac{1}{\param{p}}$ in the layers between them."
            ),
        ),
        ParamPresentation(
            "q",
            latex_symbol="q",
            meaning="The ratio between the largest and the smallest distance to the root in a layer.",
        ),
    )
    definitions = (
        (r"\tmp{u}", r"\x - \c"),
        (r"\tmp{k}", r"\left\lfloor \log_{\param{q}}(|\tmp{u}|) \right\rfloor"),
    )
    expression = (
        r"\begin{cases} "
        r"0 & \text{if } \tmp{u} = 0 \\ "
        r"\signedpower{\tmp{u}}{1/\param{p}} + \tinylinearterm{\tmp{u}} & \text{if } \tmp{k} \text{ is even} \\ "
        r"\signedpower{\tmp{u}}{\param{p}} + \tinylinearterm{\tmp{u}} & \text{if } \tmp{k} \text{ is odd} "
        r"\end{cases}"
    )
    interval = "[-1, 1]"
    summary = (
        "A signed power of the distance to the root, whose exponent switches between 2 values as x approaches the "
        "root. The root looks flat at some distances and steep at others, and the function jumps at each change."
    )
    notes = (
        r"The layers shrink toward the root by the factor $\param{q}$. "
        r"$\tmp{k}$ is the number of the layer that holds $|\tmp{u}|$.",
        r"The function never changes sign at a jump, so its only root is $\x = \c$.",
        r"Next to the root, a large power of $|\tmp{u}|$ underflows to 0, so the function is "
        r"$\tinylinearterm{\tmp{u}}$ alone there.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
