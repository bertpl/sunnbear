"""This formula is the Forrester function minus a level, with x measured from the function's triple root at 1/3."""

import math

from sunnbear._core.problems.catalog.presentation_notes import offset_from_root_note
from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamConditionsEnum,
    ParamNotation,
    ParamProductGrid,
    ParamRecipe,
    ParamSubsetGrid,
    ParamTupleValidity,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY
from sunnbear._core.utils.math_functions import offset_from_root


class ForresterFunctionParamConditions(ParamConditionsEnum):
    """`ForresterFunctionParamConditions` holds the conditions on the parameters of `ForresterFunction`."""

    BOUNDS_LIE_BETWEEN_0_AND_1_AND_ARE_ORDERED = r"$0 \le \param{a} < \param{b} \le 1$"
    BOUNDS_HAVE_OPPOSITE_SIGNS = r"$f(\param{a}, 0)$ and $f(\param{b}, 0)$ have opposite signs"


class ForresterFunction(Formula):
    """`ForresterFunction` is ``F(x - c) - d`` on ``[a, b]``, with the Forrester function ``F``.

    ``F(x) = (6*x - 2)^2*sin(12*x - 4)`` is usually taken on ``[0, 1]``. Around its triple root at 1/3, it is about
    ``432*(x - 1/3)^3``.

    Right of the triple root, the function rises to a hump of height 0.99, falls to a dip of -6.02 at ``x = 0.757``, and
    rises steeply to 15.8 at ``x = 1``.

    Left of the triple root, the function falls to a dip of -0.99 at ``x = 0.143``, and rises again to 3.03 at
    ``x = 0``, through a simple root at ``x = 0.072``.

    - ``d`` is the level. At ``d = 0``, 1/3 is a triple root. For ``d`` close to 0, the function has a simple root next
      to 1/3, and looks like a triple root from further away.
    - ``a`` and ``b`` are the bounds of the interval, inside ``[0, 1]``. A tuple is valid only when f has opposite signs
      at the 2 bounds, at ``c = 0``.

    ``c`` shifts x, so at ``d = 0`` the triple root lies at ``x = 1/3 + c``.

    References:
        - Forrester, A. I. J., Sóbester, A., & Keane, A. J. (2008). Engineering Design via Surrogate Modelling: A
          Practical Guide. Wiley. https://doi.org/10.1002/9780470770801
    """

    number = (2, 15, 6)
    name = "Forrester function"
    stable_id = "tw9p81mz"
    param_names = ("d", "a", "b")
    param_conditions = (ForresterFunctionParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, d: float, a: float, b: float) -> float:
        """Evaluate ``36*t^2*sin(12*t) - d``, with ``t`` the offset of x from the triple root of ``F``, at ``1/3 + c``.

        Computing ``6*x - 2`` and ``12*x - 4`` would lose precision next to 1/3, where a level close to 0 has its root.
        """
        offset_from_triple_root = offset_from_root(x, c, 1.0 / 3.0)
        return 36.0 * offset_from_triple_root * offset_from_triple_root * math.sin(12.0 * offset_from_triple_root) - d

    def interval_bounds(self, d: float, a: float, b: float) -> tuple[float, float]:
        """Return the interval ``[a, b]``."""
        return (a, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 3 recipes: the triple root, a root next to it, and 3 roots.

        - The triple root: ``d = 0``, with few tuples, because their test problems are nearly the same.
        - Next to the triple root: ``d`` from 10^-24 to 0.1, which fills the range of difficulty between a simple and a
          triple root.

          - The root lies about ``(d/432)^(1/3)`` right of 1/3. From much further away than that, f looks like a triple
            root, which solvers approach slowly. At ``d = 10^-24``, ``(d/432)^(1/3)`` is only 1.3e-9.

        - 3 roots: ``d`` from -0.6 to 0.9. The lowest level lies above the function's values at the 2 lower bounds, 0.1
          and 0.2, which are both about -0.65. The highest level lies below the top of the hump, at 0.99.

        No recipe has a simple root alone on the interval, far from 1/3, because the function is then an ordinary smooth
        curve.
        """
        return (
            ParamProductGrid(
                axes=(ParamAxis("d", 0.0, 0.0, 1.0), ParamAxis("a", 0.1, 0.3, 0.05), ParamAxis("b", 0.4, 0.55, 0.05)),
                summary="The root is a triple root, where the function is very flat.",
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("d", -24.0, -1.0, 0.5, ParamNotation.POW10),
                    ParamAxis("a", 0.1, 0.3, 0.05),
                    ParamAxis("b", 0.4, 0.55, 0.05),
                ),
                n_tuples=150,
                summary=(
                    "The root lies right of the function's flattest part, anywhere between extremely close to that "
                    "part and partway up the hump. The closer to the flattest part, the harder the test problems."
                ),
            ),
            ParamProductGrid(
                axes=(ParamAxis("d", -0.6, 0.9, 0.1), ParamAxis("a", 0.1, 0.2, 0.1), ParamAxis("b", 0.9, 1.0, 0.05)),
                summary=(
                    "The interval holds 3 roots: on the rise with the flat stretch, on the fall into the dip, and on "
                    "the steep rise."
                ),
            ),
        )

    def check_param_tuple_validity(self, d: float, a: float, b: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = ForresterFunctionParamConditions
        if not 0.0 <= a < b <= 1.0:
            return ParamTupleValidity.new_invalid(conditions.BOUNDS_LIE_BETWEEN_0_AND_1_AND_ARE_ORDERED)
        elif not self._has_opposite_signs_at_bounds(d, a, b):
            return ParamTupleValidity.new_invalid(conditions.BOUNDS_HAVE_OPPOSITE_SIGNS)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"d": 0.0, "a": 0.1, "b": 0.5}, x=1.0 / 3.0, c=0.0, expected=0.0, atol=0.0),
        FormulaTestCase.value(params={"d": 0.5, "a": 0.1, "b": 1.0}, x=1.0 / 3.0, c=0.0, expected=-0.5),
        FormulaTestCase.value(params={"d": 0.5, "a": 0.1, "b": 1.0}, x=1.0, c=0.0, expected=16.0 * math.sin(8.0) - 0.5),
        FormulaTestCase.value(params={"d": 0.5, "a": 0.1, "b": 1.0}, x=0.0, c=0.0, expected=-4.0 * math.sin(4.0) - 0.5),
        # c moves the function, so f is F(0.75) - d
        FormulaTestCase.value(
            params={"d": 0.5, "a": 0.1, "b": 1.0}, x=1.0, c=0.25, expected=6.25 * math.sin(5.0) - 0.5
        ),
        FormulaTestCase.invalid(params={"d": 0.0, "a": -0.1, "b": 0.5}),
        FormulaTestCase.invalid(params={"d": 0.0, "a": 0.5, "b": 0.1}),
        FormulaTestCase.invalid(params={"d": 0.0, "a": 0.1, "b": 1.5}),
        FormulaTestCase.invalid(params={"d": 0.0, "a": 0.4, "b": 0.5}),  # both bounds on the hump
        FormulaTestCase.interval_bounds(params={"d": 0.0, "a": 0.1, "b": 0.5}, expected=(0.1, 0.5)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class ForresterFunctionPresentation(FormulaPresentation, formula=ForresterFunction):
    """This class declares what a reader sees of `ForresterFunction`."""

    param_presentations = (
        ParamPresentation(
            "d",
            latex_symbol="d",
            meaning=r"The level. At $\param{d} = 0$, the root at $\x = \frac{1}{3} + \c$ is a triple root.",
        ),
        ParamPresentation("a", latex_symbol="a", meaning="The lower bound of the interval."),
        ParamPresentation("b", latex_symbol="b", meaning="The upper bound of the interval."),
    )
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"(6 \tmp{u} - 2)^2 \, \sin(12 \tmp{u} - 4) - \param{d}"
    interval = r"[\param{a}, \param{b}]"
    summary = (
        "The Forrester function minus a level: the function rises through a flat stretch around its triple root to a "
        "hump, then falls into a dip and rises steeply."
    )
    notes = (
        r"Without the level, the function has a triple root at $\x = \frac{1}{3} + \c$. $f$ is computed as $$36 "
        r"\Delta^2 \sin(12 \Delta) - \param{d},$$ with $\Delta$ the offset from that triple root, so that $f$ keeps "
        r"full precision next to the triple root.",
        offset_from_root_note(r"\frac{1}{3}", root_name="the triple root"),
        r"Next to $\Delta = 0$, $f$ is about $432 \Delta^3 - \param{d}$, so the root lies at a distance of about "
        r"$\left(\frac{|\param{d}|}{432}\right)^{1/3}$ from $\Delta = 0$. At distances much larger than this one, $f$ "
        r"looks like a function with a triple root, which solvers approach slowly. So the test problems get harder as "
        r"$\param{d}$ gets closer to 0.",
        r"The function was published to test minimizers on $[0, 1]$.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
