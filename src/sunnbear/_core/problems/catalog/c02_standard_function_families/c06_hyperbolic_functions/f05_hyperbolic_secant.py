"""This formula is the hyperbolic secant minus its value at the root, ``sech(x - c) - sech(r)``."""

import math

from sunnbear._core.problems.catalog.presentation_notes import (
    c_range_too_narrow_reason,
    offset_from_root_note,
    root_moves_by_c_note,
)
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
from sunnbear._core.utils.math_functions import LOWEST_ABS_VALUE_AWAY_FROM_ROOTS, offset_from_root, sech

# For a root closer to the crest than this, the range of c is too narrow.
_LOWEST_R = 2.0**-20

# Up to this distance from the root, f is computed as a product, which keeps full precision next to the root. Further
# out, f is computed as the difference of the 2 values of ``sech``, because the product's factors ``sinh`` overflow far
# from the root.
#
# That difference loses more than a few bits only next to the 2nd root of f, at ``-r``, which lies outside the interval.
_HIGHEST_ABS_OFFSET_OF_PRODUCT_FORM = 1.0


class HyperbolicSecantParamConditions(ParamConditionsEnum):
    """`HyperbolicSecantParamConditions` holds the conditions on the parameters of `HyperbolicSecant`."""

    INTERVAL_HOLDS_ONLY_ROOT_AT_R = (
        r"$0 < \param{r} < \param{b}$ and $-1 < \param{d1} < 1$, so that the interval holds the root at $\x = "
        r"\param{r}$, but not the 2nd root, at $\x = -\param{r}$"
    )
    ROOT_IS_AWAY_FROM_CREST = (
        rf"$\param{{r}} \ge 2^{{-20}}$, so that the root lies away from the crest, {c_range_too_narrow_reason()}"
    )
    FUNCTION_IS_NONZERO_ON_BOTH_SIDES_OF_ROOT = (
        r"$\operatorname{sech}(\param{r}) \ge 2^{-1000}$, so that $f$ stays nonzero on both sides of the root"
    )


class HyperbolicSecant(Formula):
    """`HyperbolicSecant` is ``sech(x - c) - sech(r)`` on ``[-d1*r, b]``.

    ``sech(x) = 1/cosh(x)`` is even. It has a crest of height 1 at 0, and falls to 0 on both sides, as
    ``2*exp(-abs(x))``. It has no root of its own.

    - ``r`` is the root at ``c = 0``, and so its distance from the crest. It is at least 2^-20.

      Right of the root, ``abs(f)`` is at most ``sech(r)``. A tuple is valid only when that value is at least
      `LOWEST_ABS_VALUE_AWAY_FROM_ROOTS`, so that f does not underflow to 0 there.
    - ``d1`` is the distance from the crest to the lower bound, as a multiple of ``r``. A negative ``d1`` puts the lower
      bound right of the crest. ``d1`` lies between -1 and 1, so that the interval holds the root ``r``, but not the 2nd
      root, at ``-r``.
    - ``b`` is the upper bound of the interval, above ``r``.

    ``c`` shifts x, so the root lies at ``x = r + c``.

    References:
        - NIST Digital Library of Mathematical Functions, §4.28, for the definition. https://dlmf.nist.gov/4.28
    """

    number = (2, 6, 5)
    name = "Hyperbolic secant"
    stable_id = "elf9j13l"
    param_names = ("r", "d1", "b")
    param_conditions = (HyperbolicSecantParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, r: float, d1: float, b: float) -> float:
        """Evaluate ``sech(u) - sech(r)``, with ``u = r + offset`` and ``offset = x - c - r``.

        Next to the root, where the 2 values of ``sech`` nearly cancel, the method computes f as a product that
        equals this difference:
        ``-2*sinh((u + r)/2)*sinh((u - r)/2)*sech(u)*sech(r)``.
        """
        offset = offset_from_root(x, c, r)
        u = r + offset
        if abs(offset) > _HIGHEST_ABS_OFFSET_OF_PRODUCT_FORM:
            return sech(u) - sech(r)
        else:
            return -2.0 * math.sinh(r + 0.5 * offset) * math.sinh(0.5 * offset) * sech(u) * sech(r)

    def interval_bounds(self, r: float, d1: float, b: float) -> tuple[float, float]:
        """Return the interval ``[-d1*r, b]``."""
        return (-d1 * r, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 3 recipes: a root next to the crest, a root on its flank, and a root on the tail.

        - Next to the crest: ``r`` from 2^-20 to 1/4, ``d1`` from 0 to 1 and ``b`` from 1 to 2^20.
        - On the flank: ``r`` from 1/2 to 2^3, ``d1`` from -1 to 1 and ``b`` from 2^3 to 2^40.
        - On the tail: ``r`` from 2^3 to 2^8, ``d1`` from -1 to 1 and ``b`` from 2^9 to 2^40. ``r`` stops at 2^8,
          because a larger ``r`` hardly changes the difficulty.

        `check_param_tuple_validity` drops the tuples with a ``d1`` of -1 or 1, at which a root lies on the lower bound,
        and on the flank also those whose root does not lie below ``b``.

        ``b`` ends at 2^20 next to the crest, where still wider intervals give easier test problems, and at 2^40
        elsewhere, because the difficulty levels off there.
        """
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("r", -20.0, -2.0, 0.5, ParamNotation.POW2),
                    ParamAxis("d1", 0.0, 1.0, 0.1),
                    ParamAxis("b", 0.0, 20.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=140,
                summary=(
                    "The root lies close to the crest, where the function is nearly flat. The closer the root is to "
                    "the crest, the harder the test problems, until the interval is so wide that they get easier again."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("r", -1.0, 3.0, 0.25, ParamNotation.POW2),
                    ParamAxis("d1", -1.0, 1.0, 0.1),
                    ParamAxis("b", 3.0, 40.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=130,
                summary=(
                    "The root lies on the flank of the crest, down to where the tail starts, and most of the interval "
                    "right of the root is a nearly flat tail."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("r", 3.0, 8.0, 0.25, ParamNotation.POW2),
                    ParamAxis("d1", -1.0, 1.0, 0.1),
                    ParamAxis("b", 9.0, 40.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=150,
                summary=(
                    "The root lies on the tail, up to where the function is extremely small. The further out the root "
                    "and the wider the interval, the harder the test problems, until the difficulty levels off."
                ),
            ),
        )

    def check_param_tuple_validity(self, r: float, d1: float, b: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = HyperbolicSecantParamConditions
        if not (0.0 < r < b and -1.0 < d1 < 1.0):
            return ParamTupleValidity.new_invalid(conditions.INTERVAL_HOLDS_ONLY_ROOT_AT_R)
        elif not r >= _LOWEST_R:
            return ParamTupleValidity.new_invalid(conditions.ROOT_IS_AWAY_FROM_CREST)
        elif not sech(r) >= LOWEST_ABS_VALUE_AWAY_FROM_ROOTS:
            return ParamTupleValidity.new_invalid(conditions.FUNCTION_IS_NONZERO_ON_BOTH_SIDES_OF_ROOT)
        else:
            return ParamTupleValidity.new_valid()

    # sech(log(t)) is 2*t/(t^2 + 1): 12/13 at t = 2/3, 1 at t = 1, 4/5 at t = 2, 3/5 at t = 3, and 12/37 at t = 6
    test_cases = (
        FormulaTestCase.value(params={"r": math.log(2.0), "d1": 0.75, "b": 8.0}, x=math.log(2.0), c=0.0, expected=0.0),
        FormulaTestCase.value(
            params={"r": math.log(2.0), "d1": 0.75, "b": 8.0}, x=0.0, c=0.0, expected=1.0 - 4.0 / 5.0
        ),
        FormulaTestCase.value(
            params={"r": math.log(2.0), "d1": 0.75, "b": 8.0}, x=math.log(3.0), c=0.0, expected=3.0 / 5.0 - 4.0 / 5.0
        ),
        # far enough from the root that f is computed as the difference, on both sides
        FormulaTestCase.value(
            params={"r": math.log(2.0), "d1": 0.75, "b": 8.0},
            x=-math.log(1.5),
            c=0.0,
            expected=12.0 / 13.0 - 4.0 / 5.0,
        ),
        FormulaTestCase.value(
            params={"r": math.log(2.0), "d1": 0.75, "b": 8.0}, x=math.log(6.0), c=0.0, expected=12.0 / 37.0 - 4.0 / 5.0
        ),
        # c shifts x
        FormulaTestCase.value(
            params={"r": math.log(2.0), "d1": 0.75, "b": 8.0},
            x=math.log(3.0) + 0.125,
            c=0.125,
            expected=3.0 / 5.0 - 4.0 / 5.0,
        ),
        FormulaTestCase.invalid(params={"r": 0.0, "d1": 0.5, "b": 8.0}),  # the root on the crest
        FormulaTestCase.invalid(params={"r": 2.0**-21, "d1": 0.5, "b": 8.0}),  # the root too close to the crest
        FormulaTestCase.invalid(params={"r": 8.0, "d1": 0.5, "b": 8.0}),  # the root on the upper bound
        FormulaTestCase.invalid(params={"r": 0.5, "d1": -1.0, "b": 8.0}),  # the root on the lower bound
        FormulaTestCase.invalid(params={"r": 0.5, "d1": 1.0, "b": 8.0}),  # the 2nd root on the lower bound
        FormulaTestCase.invalid(params={"r": 700.0, "d1": 0.5, "b": 1024.0}),  # f is too small right of the root
        FormulaTestCase.interval_bounds(params={"r": 0.5, "d1": 0.25, "b": 8.0}, expected=(-0.125, 8.0)),
        FormulaTestCase.interval_bounds(params={"r": 0.5, "d1": -0.25, "b": 8.0}, expected=(0.125, 8.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class HyperbolicSecantPresentation(FormulaPresentation, formula=HyperbolicSecant):
    """This class declares what a reader sees of `HyperbolicSecant`."""

    param_presentations = (
        ParamPresentation(
            "r",
            latex_symbol="r",
            meaning=r"The location of the root at $\c = 0$, which is also its distance from the crest.",
        ),
        ParamPresentation(
            "d1",
            latex_symbol="d_1",
            meaning=(
                r"The distance from the crest to the lower bound at $\c = 0$, as a multiple of $\param{r}$. A negative "
                "value puts the lower bound right of the crest."
            ),
        ),
        ParamPresentation("b", latex_symbol="b", meaning="The upper bound of the interval."),
    )
    expression = r"\operatorname{sech}(\x - \c) - \operatorname{sech}(\param{r})"
    interval = r"[-\param{d1} \param{r}, \param{b}]"
    summary = (
        "The hyperbolic secant minus its value at the root. It has the form of a solitary wave: a single crest, whose "
        "flanks fall like an exponential into nearly flat tails."
    )
    notes = (
        r"$\operatorname{sech}(\x) = \frac{1}{\cosh(\x)}$ is even, with its crest of height 1 at $\x = 0$, and is "
        r"about $2 e^{-|\x|}$ far from the crest.",
        root_moves_by_c_note(r"\param{r}"),
        offset_from_root_note(r"\param{r}"),
        r"For $|\Delta| \le 1$, $f$ is computed as $$-2 \sinh\left(\param{r} + \frac{\Delta}{2}\right) "
        r"\sinh\left(\frac{\Delta}{2}\right) \operatorname{sech}(\param{r} + \Delta) \operatorname{sech}(\param{r}),$$ "
        r"which equals the difference of the 2 hyperbolic secants and keeps full precision next to the root, where "
        r"that difference cancels. Further from the root, $f$ is computed as the difference, because $\sinh$ overflows "
        r"far from the root.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
