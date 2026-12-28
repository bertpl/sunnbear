"""This formula is the Lambert W function minus a level, ``W(x) - (d - 1) + c``, on 1 of its 2 real branches."""

import math

from sunnbear._core.problems.catalog.presentation_notes import c_range_too_narrow_reason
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
from sunnbear._core.utils.math_functions import LOWEST_X_OF_LAMBERT_W, lambert_w_minus_level

# For a root closer to the start of the branches than this, candidate validation finds no usable range of ``c``.
_LOWEST_ABS_D = 2.0**-29


class LambertWFunctionParamConditions(ParamConditionsEnum):
    """`LambertWFunctionParamConditions` holds the conditions on the parameters of `LambertWFunction`."""

    ROOT_IS_AWAY_FROM_START = (
        r"$|\param{d}| \ge 2^{-29}$, so that the root lies away from the start of the branches, at the lower bound, "
        f"{c_range_too_narrow_reason()}"
    )
    B_IS_NEGATIVE_ON_2ND_BRANCH = (
        r"$\param{b} < 0$ for $\param{d} < 0$, because the 2nd branch goes to minus infinity at 0"
    )
    ROOT_IS_INSIDE_INTERVAL = (
        r"$(\param{d} - 1) e^{\param{d} - 1} < \param{b}$, so that the root lies inside the interval"
    )


class LambertWFunction(Formula):
    """`LambertWFunction` is ``W(x) - (d - 1) + c`` on ``[-1/e, b]``, with ``W`` the Lambert W function.

    The Lambert W function gives the solutions ``w`` of ``w*exp(w) = x``. It has 2 real branches, which both start at
    ``x = -1/e``, where they are -1 and have an infinite slope:

    - the main branch increases from there, passes through 0 at ``x = 0``, and then grows ever more slowly;
    - the 2nd branch decreases from there, to -infinity at ``x = 0``.

    The interval starts where the branches start, and holds 1 root.

    - ``d`` is the distance from -1, the value at which both branches start, to the level ``d - 1``:

      - its sign picks the branch: the main one for ``d > 0``, and the 2nd one for ``d < 0``;
      - for a small ``|d|``, the root lies next to the start. ``|d|`` is at least 2^-29;
      - at ``d = 1``, the level is 0, so the root is that of ``W`` itself.

    - ``b`` is the upper bound of the interval. On the 2nd branch it is negative, because the branch ends at 0.

    ``c`` adds to the function value, so the root lies at ``x = v*exp(v)`` with ``v = d - 1 - c``. A shift of x would
    move the start of the branches, or the singularity of the 2nd branch at 0, into the interval.

    `lambert_w_minus_level` computes the difference of ``W(x)`` and the level ``d - 1 - c`` with full precision next to
    the root. `lambert_w_minus_level` takes the lower bound, the float nearest to -1/e, as the start of the branches.

    References:
        - NIST Digital Library of Mathematical Functions, §4.13. https://dlmf.nist.gov/4.13
        - Corless, R. M., Gonnet, G. H., Hare, D. E. G., Jeffrey, D. J., & Knuth, D. E. (1996). On the Lambert W
          function. Advances in Computational Mathematics, 5, 329-359. https://doi.org/10.1007/BF02124750
    """

    number = (2, 4, 6)
    name = "Lambert W function"
    stable_id = "xlj4d0tj"
    param_names = ("d", "b")
    param_conditions = (LambertWFunctionParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, d: float, b: float) -> float:
        """Evaluate ``W(x) - (d - 1) + c`` on the main branch for ``d > 0``, and on the 2nd branch otherwise."""
        return lambert_w_minus_level(x, d - c, is_main_branch=d > 0.0)

    def interval_bounds(self, d: float, b: float) -> tuple[float, float]:
        """Return the interval ``[-1/e, b]``, whose lower bound is the float nearest to -1/e."""
        return (LOWEST_X_OF_LAMBERT_W, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 5 recipes: 3 on the main branch, and 2 on the 2nd branch.

        - The main branch, next to its start: ``d`` from 2^-20 to 1/4, and ``b`` from 1/2 to 2^30.
        - The main branch, further from its start: ``d`` from 1/4 to 40, and ``b`` from 1 to 2^60.
        - The root of ``W`` itself: ``d = 1``, and ``b`` from 2^-10 to 2^60.
        - The 2nd branch, next to its start: ``d`` from -2^-20 to -2^-7, and ``b`` from -2^-1000 to -2^-50. The largest
          ``b`` is close to -2^-1022, the negative normal float64 nearest to 0.
        - The 2nd branch, further from its start: ``d`` from -2^-7 to -32, and ``b`` from -2^-500 to -2^-10.

        A pair whose root lies at or above ``b`` is invalid.
        """
        return (
            ParamSubsetGrid(
                axes=(
                    ParamAxis("d", -20.0, -2.0, 0.5, ParamNotation.POW2),
                    ParamAxis("b", -1.0, 30.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=110,
                summary=(
                    "The root lies next to the start of the main branch, where the slope is infinite. A root still "
                    "closer to the start is easier to find."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("d", 0.25, 40.0, 0.25),
                    ParamAxis("b", 0.0, 60.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=170,
                summary=(
                    "The root lies further along the main branch, up to where the branch grows extremely slowly. Wide "
                    "intervals are harder, but the difficulty levels off toward the widest ones."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("d", 1.0, 1.0, 1.0),
                    ParamAxis("b", -10.0, 60.0, 1.0, ParamNotation.POW2),
                ),
                summary=(
                    "The root is that of the function itself, at 0. Wide intervals are harder, but the difficulty "
                    "levels off toward the widest ones."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("d", -20.0, -7.0, 0.5, ParamNotation.NEG_POW2),
                    ParamAxis("b", -1000.0, -50.0, 50.0, ParamNotation.NEG_POW2),
                ),
                n_tuples=50,
                summary=(
                    "The root lies next to the start of the 2nd branch, where the slope is infinite, and the interval "
                    "ends extremely close to the singularity at 0. A root still closer to the start is easier to find. "
                    "The difficulty stays the same for an upper bound still closer to 0, up to $-2^{-1074}$, the float "
                    "next to 0."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("d", -7.0, 5.0, 0.25, ParamNotation.NEG_POW2),
                    ParamAxis("b", -500.0, -10.0, 10.0, ParamNotation.NEG_POW2),
                ),
                n_tuples=120,
                summary=(
                    "The root lies further along the 2nd branch, which falls to minus infinity at 0. Test problems get "
                    "harder as the interval ends closer to 0. The difficulty levels off for a root still further "
                    "along the branch, and for an upper bound still closer to 0, up to $-2^{-1074}$, the float next "
                    "to 0."
                ),
            ),
        )

    def check_param_tuple_validity(self, d: float, b: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = LambertWFunctionParamConditions
        if not abs(d) >= _LOWEST_ABS_D:
            return ParamTupleValidity.new_invalid(conditions.ROOT_IS_AWAY_FROM_START)
        elif d < 0.0 and b >= 0.0:
            return ParamTupleValidity.new_invalid(conditions.B_IS_NEGATIVE_ON_2ND_BRANCH)

        # The root lies inside the interval exactly when the function has opposite signs at both bounds. Comparing the
        # signs is safe for a large d, for which the root (d - 1)*exp(d - 1) overflows.
        if not self._has_opposite_signs_at_bounds(d, b):
            return ParamTupleValidity.new_invalid(conditions.ROOT_IS_INSIDE_INTERVAL)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"d": 1.0, "b": 4.0}, x=0.0, c=0.0, expected=0.0),  # the root of W itself
        FormulaTestCase.value(params={"d": 1.0, "b": 4.0}, x=math.e, c=0.0, expected=1.0),  # W(e) = 1
        FormulaTestCase.value(params={"d": 1.0, "b": 4.0}, x=math.e, c=0.25, expected=1.25),  # c adds to the value
        FormulaTestCase.value(params={"d": 1.0, "b": 4.0}, x=LOWEST_X_OF_LAMBERT_W, c=0.0, expected=-1.0),  # the start
        # the root for c = 1/2, at v*exp(v) with v = d - 1 - c = 2
        FormulaTestCase.value(params={"d": 3.5, "b": 64.0}, x=2.0 * math.exp(2.0), c=0.5, expected=0.0),
        # the 2nd branch, with the level -3
        FormulaTestCase.value(params={"d": -2.0, "b": -0.0625}, x=-3.0 * math.exp(-3.0), c=0.0, expected=0.0),
        FormulaTestCase.value(params={"d": -2.0, "b": -0.0625}, x=-2.0 * math.exp(-2.0), c=0.0, expected=1.0),
        FormulaTestCase.value(params={"d": -2.0, "b": -0.0625}, x=LOWEST_X_OF_LAMBERT_W, c=0.0, expected=2.0),
        FormulaTestCase.invalid(params={"d": 0.0, "b": 1.0}),  # the root at the lower bound
        FormulaTestCase.invalid(params={"d": 2.0**-30, "b": 1.0}),  # the root too close to the start of the main branch
        FormulaTestCase.invalid(params={"d": -(2.0**-30), "b": -(2.0**-60)}),  # the same on the 2nd branch
        FormulaTestCase.invalid(params={"d": 3.0, "b": 14.0}),  # the root, at 14.8, lies beyond b
        FormulaTestCase.invalid(params={"d": 1000.0, "b": 1.0}),  # exp(d - 1) would overflow
        FormulaTestCase.invalid(params={"d": -2.0, "b": 0.0}),  # the 2nd branch is -infinity at 0
        FormulaTestCase.invalid(params={"d": -2.0, "b": -0.25}),  # the root, at -0.149, lies beyond b
        FormulaTestCase.interval_bounds(params={"d": 1.0, "b": 4.0}, expected=(-math.exp(-1.0), 4.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class LambertWFunctionPresentation(FormulaPresentation, formula=LambertWFunction):
    """This class declares what a reader sees of `LambertWFunction`."""

    param_presentations = (
        ParamPresentation(
            "d",
            latex_symbol="d",
            meaning=(
                r"The distance from $-1$, the value at which both branches start, to the level $\param{d} - 1$. Its "
                r"sign picks the branch. At $\param{d} = 1$, the level is 0, so the root is that of $\fn{W}$ itself."
            ),
        ),
        ParamPresentation(
            "b",
            latex_symbol="b",
            meaning=(
                "The upper bound of the interval. For the 2nd branch it is negative, and its absolute value is the "
                "distance to the singularity at 0."
            ),
        ),
    )
    definitions = (
        (
            r"\fn{W}(\x)",
            r"\begin{cases} W_0(\x) & \text{if } \param{d} > 0 \\ W_{-1}(\x) & \text{if } \param{d} < 0 \end{cases}",
        ),
    )
    expression = r"\fn{W}(\x) - (\param{d} - 1) + \c"
    interval = r"\left[-\frac{1}{e}, \param{b}\right]"
    summary = (
        "The Lambert W function minus a level, with 1 root, on an interval that begins where the function starts with "
        "an infinite slope. The function's main branch then grows ever more slowly, and its 2nd branch falls to minus "
        "infinity at 0."
    )
    notes = (
        r"The Lambert W function gives the solutions $w$ of $w e^w = \x$. The main branch, $W_0$, holds the solutions "
        r"from $-1$ up, and the 2nd branch, $W_{-1}$, those from $-1$ down. Both branches start at $\x = -1/e$ with "
        r"the value $-1$.",
        r"$\c$ adds to the value, because a shift of $\x$ would move the start of the branches into the interval. So "
        r"for each $\c$, the root is another point of the curve of $\fn{W}$, at $\x = v e^v$ with "
        r"$v = \param{d} - 1 - \c$.",
        r"The lower bound is the float nearest to $-1/e$. It lies about $1.2 \cdot 10^{-17}$ below $-1/e$, where the "
        r"Lambert W function has no real value.",
        r"The formula takes the float nearest to $-1/e$ as the start of both branches, so next to that float, $f$ has "
        r"the value that its expression takes at an $\x$ about $1.2 \cdot 10^{-17}$ further right. This shift is less "
        r"than the distance to the next float.",
        r"Next to the root, the formula solves an equation for the difference between $\fn{W}(\x)$ and the level, so "
        r"that $f$ keeps full precision there.",
    )
    effect_of_c = ShiftsXOrY(y_shift_per_unit_of_c=1.0)
