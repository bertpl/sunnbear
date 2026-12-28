"""This formula is the hyperbolic cosecant minus its value at the root, ``csch(u) - csch(r)``."""

import math

from sunnbear._core.problems.catalog.c02_standard_function_families.shift_or_stretch_helpers import (
    HALF_LINE_POSITION_LATEX,
    shifted_or_stretched_position_and_offsets,
    shifted_or_stretched_position_and_offsets_note,
    shifts_or_stretches_x_note,
)
from sunnbear._core.problems.catalog.presentation_notes import c_range_too_narrow_reason, root_moves_by_c_note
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
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsOrStretchesX
from sunnbear._core.utils.math_functions import HIGHEST_N_DECADES_OF_FUNCTION_VALUES, csch

# For a lower bound closer to the pole than this, the range of c is too narrow.
_LOWEST_A = 2.0**-30
# For a large ``r``, ``abs(f)`` right of the root is at most about ``2*exp(g)`` with ``g = -r``.
# `HIGHEST_N_DECADES_OF_FUNCTION_VALUES` also serves as the largest ``abs(g)`` allowed for a factor ``exp(g)``, so ``r``
# is at most that value.
_HIGHEST_R = HIGHEST_N_DECADES_OF_FUNCTION_VALUES

# Up to this distance from the root, f is computed as a product, which keeps full precision next to the root. Further
# out, f is computed as the difference of the 2 values of ``csch``, because the product's factors ``cosh`` and ``sinh``
# overflow far from the root.
#
# Further out than this distance, the 2 values differ by more than a factor 2, so their difference loses at most 1 bit.
_HIGHEST_ABS_OFFSET_OF_PRODUCT_FORM = 1.0


class HyperbolicCosecantParamConditions(ParamConditionsEnum):
    """`HyperbolicCosecantParamConditions` holds the conditions on the parameters of `HyperbolicCosecant`."""

    ROOT_IS_INSIDE_AND_POLE_OUTSIDE_INTERVAL = (
        r"$0 < \param{a} < \param{r} < \param{b}$, so that the root lies inside the interval, and the pole outside it"
    )
    LOWER_BOUND_IS_AWAY_FROM_POLE = (
        r"$\param{a} \ge 2^{-30}$, so that the interval lies away from the pole at 0, "
        rf"{c_range_too_narrow_reason()}"
    )
    FUNCTION_VALUES_ARE_SQUARABLE = (
        r"$\param{r} \le 300$, because for a large $\param{r}$, $f$ is at most about $2 e^{-\param{r}}$ in size right "
        "of the root, and some solvers square the function's values"
    )


class HyperbolicCosecant(Formula):
    """`HyperbolicCosecant` is ``csch(u) - csch(r)`` on ``[a, b]``, with ``u`` equal to x, shifted or stretched.

    For a positive ``u``, ``csch(u) = 1/sinh(u)`` falls from infinity at its pole ``u = 0``, and approaches the value 0
    as ``2*exp(-u)`` for a large ``u``. It has no root of its own.

    - ``r`` is the root at ``c = 0``, at most 300. For a larger ``r``, ``abs(f)`` right of the root would be too
      small for a solver that squares f, because it is at most about ``2*exp(-r)``.
    - ``a`` is the lower bound of the interval, which is also the distance from the pole at 0 to the interval. It is at
      least 2^-30, and lies below ``r``.
    - ``b`` is the upper bound of the interval, above ``r``.

    ``c`` moves the root to ``x = r + c``. ``u`` is x, shifted for ``c <= 0`` and stretched about 0 for ``c > 0``, so
    that the pole never moves into the interval; `shifted_or_stretched_position_and_offsets` computes ``u``.

    References:
        - NIST Digital Library of Mathematical Functions, §4.28, for the definition. https://dlmf.nist.gov/4.28
    """

    number = (2, 6, 6)
    name = "Hyperbolic cosecant"
    stable_id = "ns2qsi7d"
    param_names = ("r", "a", "b")
    param_conditions = (HyperbolicCosecantParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, r: float, a: float, b: float) -> float:
        """Evaluate ``csch(u) - csch(r)``.

        Next to the root, where the 2 values of ``csch`` nearly cancel, the method computes f as a product that
        equals this difference:
        ``-2*cosh((u + r)/2)*sinh((u - r)/2)*csch(u)*csch(r)``.
        """
        u, _, offset = shifted_or_stretched_position_and_offsets(x, c, r, math.inf)
        if abs(offset) > _HIGHEST_ABS_OFFSET_OF_PRODUCT_FORM:
            return csch(u) - csch(r)
        else:
            return -2.0 * math.cosh(r + 0.5 * offset) * math.sinh(0.5 * offset) * csch(u) * csch(r)

    def interval_bounds(self, r: float, a: float, b: float) -> tuple[float, float]:
        """Return the interval ``[a, b]``."""
        return (a, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 3 recipes: a root next to the pole, a root on the tail, and narrow intervals.

        - Next to the pole: ``r`` from 2^-20 to 1, ``a`` from 2^-30 to 1/4 and ``b`` from 2 to 2^40.
        - On the tail: ``r`` from 2 to 2^8, ``a`` from 2^-30 to 1 and ``b`` from 2^9 to 2^40. The next power of 2 for
          ``r`` would exceed its limit, `_HIGHEST_R`.
        - Narrow intervals: ``r`` from 1/4 to 4, ``a`` from 1/16 to 2 and ``b`` from 2 to 8.

        `check_param_tuple_validity` drops the tuples whose root does not lie between ``a`` and ``b``. ``b`` ends at
        2^40 next to the pole and on the tail, because the difficulty levels off there.
        """
        return (
            ParamSubsetGrid(
                axes=(
                    ParamAxis("r", -20.0, 0.0, 0.5, ParamNotation.POW2),
                    ParamAxis("a", -30.0, -2.0, 0.5, ParamNotation.POW2),
                    ParamAxis("b", 1.0, 40.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=170,
                summary=(
                    "The root lies close to the pole at 0, and the interval reaches up to extremely far into the "
                    "nearly flat tail. Wider intervals are harder, until the difficulty levels off."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("r", 1.0, 8.0, 0.25, ParamNotation.POW2),
                    ParamAxis("a", -30.0, 0.0, 0.5, ParamNotation.POW2),
                    ParamAxis("b", 9.0, 40.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=130,
                summary=(
                    "The root lies on the tail, up to where the function is extremely small. The further out the root "
                    "and the wider the interval, the harder the test problems."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("r", -2.0, 2.0, 0.25, ParamNotation.POW2),
                    ParamAxis("a", -4.0, 1.0, 0.5, ParamNotation.POW2),
                    ParamAxis("b", 1.0, 3.0, 0.25, ParamNotation.POW2),
                ),
                n_tuples=40,
                summary=(
                    "The interval is narrow. It stays clear of the pole, and ends before the function gets extremely "
                    "flat, so these test problems are easy."
                ),
            ),
        )

    def check_param_tuple_validity(self, r: float, a: float, b: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = HyperbolicCosecantParamConditions
        if not 0.0 < a < r < b:
            return ParamTupleValidity.new_invalid(conditions.ROOT_IS_INSIDE_AND_POLE_OUTSIDE_INTERVAL)
        elif not a >= _LOWEST_A:
            return ParamTupleValidity.new_invalid(conditions.LOWER_BOUND_IS_AWAY_FROM_POLE)
        elif not r <= _HIGHEST_R:
            return ParamTupleValidity.new_invalid(conditions.FUNCTION_VALUES_ARE_SQUARABLE)
        else:
            return ParamTupleValidity.new_valid()

    # csch(log(t)) is 2*t/(t^2 - 1): 12/5 at t = 3/2, 4/3 at t = 2, 3/4 at t = 3, and 12/35 at t = 6
    test_cases = (
        FormulaTestCase.value(params={"r": math.log(2.0), "a": 0.125, "b": 8.0}, x=math.log(2.0), c=0.0, expected=0.0),
        FormulaTestCase.value(
            params={"r": math.log(2.0), "a": 0.125, "b": 8.0}, x=math.log(1.5), c=0.0, expected=12.0 / 5.0 - 4.0 / 3.0
        ),
        FormulaTestCase.value(
            params={"r": math.log(2.0), "a": 0.125, "b": 8.0}, x=math.log(3.0), c=0.0, expected=3.0 / 4.0 - 4.0 / 3.0
        ),
        # far enough from the root that f is computed as the difference, on both sides
        FormulaTestCase.value(
            params={"r": math.log(6.0), "a": 0.125, "b": 8.0}, x=math.log(2.0), c=0.0, expected=4.0 / 3.0 - 12.0 / 35.0
        ),
        FormulaTestCase.value(
            params={"r": math.log(2.0), "a": 0.125, "b": 8.0}, x=math.log(6.0), c=0.0, expected=12.0 / 35.0 - 4.0 / 3.0
        ),
        # c = log(2) stretches x about 0 by the factor 1/2
        FormulaTestCase.value(
            params={"r": math.log(2.0), "a": 0.125, "b": 8.0},
            x=2.0 * math.log(3.0),
            c=math.log(2.0),
            expected=3.0 / 4.0 - 4.0 / 3.0,
        ),
        # a negative c shifts x
        FormulaTestCase.value(
            params={"r": math.log(2.0), "a": 0.125, "b": 8.0},
            x=math.log(3.0) - 0.25,
            c=-0.25,
            expected=3.0 / 4.0 - 4.0 / 3.0,
        ),
        FormulaTestCase.invalid(params={"r": 0.5, "a": 0.0, "b": 8.0}),  # the pole on a bound
        FormulaTestCase.invalid(params={"r": 0.5, "a": 2.0**-31, "b": 8.0}),  # a bound too close to the pole
        FormulaTestCase.invalid(params={"r": 0.5, "a": 0.5, "b": 8.0}),  # the root on a bound
        FormulaTestCase.invalid(params={"r": 8.0, "a": 0.5, "b": 8.0}),
        FormulaTestCase.invalid(params={"r": 301.0, "a": 0.5, "b": 512.0}),  # f is too small right of the root
        FormulaTestCase.interval_bounds(params={"r": 0.5, "a": 0.125, "b": 8.0}, expected=(0.125, 8.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class HyperbolicCosecantPresentation(FormulaPresentation, formula=HyperbolicCosecant):
    """This class declares what a reader sees of `HyperbolicCosecant`."""

    param_presentations = (
        ParamPresentation("r", latex_symbol="r", meaning=r"The location of the root at $\c = 0$."),
        ParamPresentation(
            "a",
            latex_symbol="a",
            meaning="The lower bound of the interval, which is also the distance from the pole at 0 to the interval.",
        ),
        ParamPresentation("b", latex_symbol="b", meaning="The upper bound of the interval."),
    )
    definitions = ((r"\tmp{u}", HALF_LINE_POSITION_LATEX),)
    expression = r"\operatorname{csch}(\tmp{u}) - \operatorname{csch}(\param{r})"
    interval = r"[\param{a}, \param{b}]"
    summary = (
        "The hyperbolic cosecant minus its value at the root. The hyperbolic cosecant falls steeply next to its pole, "
        "and then goes to 0 like an exponential, so its tail is nearly flat."
    )
    notes = (
        r"$\operatorname{csch}(\x) = \frac{1}{\sinh(\x)}$ is about $\frac{1}{\x}$ next to its pole at 0, and about "
        r"$2 e^{-\x}$ for a large $\x$.",
        root_moves_by_c_note(r"\param{r}"),
        shifts_or_stretches_x_note(),
        shifted_or_stretched_position_and_offsets_note(),
        r"For $|\Delta| \le 1$, $f$ is computed as $$-2 \cosh\left(\param{r} + \frac{\Delta}{2}\right) "
        r"\sinh\left(\frac{\Delta}{2}\right) \operatorname{csch}(\tmp{u}) \operatorname{csch}(\param{r}),$$ which "
        r"equals the difference of the 2 hyperbolic cosecants and keeps full precision next to the root, where that "
        r"difference cancels. Further from the root, $f$ is computed as the difference, because $\cosh$ and $\sinh$ "
        r"overflow far from the root.",
    )
    effect_of_c = ShiftsOrStretchesX()
