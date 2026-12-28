"""This formula is the hyperbolic cotangent minus its value at the root, ``coth(u) - coth(r)``."""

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
from sunnbear._core.utils.math_functions import HIGHEST_N_DECADES_OF_FUNCTION_VALUES

# For a lower bound closer to the pole than this, the range of c is too narrow.
_LOWEST_A = 2.0**-30
# Right of the root, ``abs(f)`` is at most about ``2*exp(g)`` with ``g = -2*r``. `HIGHEST_N_DECADES_OF_FUNCTION_VALUES`
# also serves as the largest ``abs(g)`` allowed for a factor ``exp(g)``, so ``r`` is at most half of it.
_HIGHEST_R = 0.5 * HIGHEST_N_DECADES_OF_FUNCTION_VALUES


class HyperbolicCotangentParamConditions(ParamConditionsEnum):
    """`HyperbolicCotangentParamConditions` holds the conditions on the parameters of `HyperbolicCotangent`."""

    ROOT_IS_INSIDE_AND_POLE_OUTSIDE_INTERVAL = (
        r"$0 < \param{a} < \param{r} < \param{b}$, so that the root lies inside the interval"
    )
    LOWER_BOUND_IS_AWAY_FROM_POLE = (
        r"$\param{a} \ge 2^{-30}$, so that the interval lies away from the pole at 0, "
        rf"{c_range_too_narrow_reason()}"
    )
    FUNCTION_VALUES_ARE_SQUARABLE = (
        r"$\param{r} \le 150$, because $f$ is at most about $2 e^{-2 \param{r}}$ in size right of the root, and some "
        "solvers square the function's values"
    )


class HyperbolicCotangent(Formula):
    """`HyperbolicCotangent` is ``coth(u) - coth(r)`` on ``[a, b]``, with ``u`` equal to x, shifted or stretched.

    For a positive ``u``, ``coth(u) = cosh(u)/sinh(u)`` falls from infinity at its pole at 0 toward its limit 1, which
    it approaches as ``1 + 2*exp(-2*u)``. It has no root of its own.

    - ``r`` is the root at ``c = 0``, at most 150. Right of the root, ``abs(f)`` is at most about ``2*exp(-2*r)``, which
      would be too small for a solver that squares f if the root lay further right.
    - ``a`` is the lower bound of the interval, which is also the distance from the pole at 0 to the interval. It is at
      least 2^-30, and lies below ``r``.
    - ``b`` is the upper bound of the interval, above ``r``.

    ``c`` moves the root to ``x = r + c``. ``u`` is x, shifted for ``c <= 0`` and stretched about 0 for ``c > 0``, so
    that the pole never moves into the interval; `shifted_or_stretched_position_and_offsets` computes ``u``.

    References:
        - NIST Digital Library of Mathematical Functions, §4.28, for the definition. https://dlmf.nist.gov/4.28
    """

    number = (2, 6, 4)
    name = "Hyperbolic cotangent"
    stable_id = "l8ektvbj"
    param_names = ("r", "a", "b")
    param_conditions = (HyperbolicCotangentParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, r: float, a: float, b: float) -> float:
        """Evaluate ``coth(u) - coth(r)`` as ``-sinh(offset)/(sinh(u)*sinh(r))``, with ``offset = u - r``.

        The 2 forms are equal. Subtracting the 2 values of ``coth`` would cancel their leading digits next to the root,
        and everywhere right of a large ``r``.
        """
        u, _, offset = shifted_or_stretched_position_and_offsets(x, c, r, math.inf)
        # Each sinh(t) is written as exp(abs(t))*(1 - exp(-2*abs(t)))/2, up to its sign. The factors exp(abs(t)) of the
        # 3 values of sinh are combined into 1 exponential, because those of offset and u overflow for a large b.
        denominator = math.expm1(-2.0 * u) * math.expm1(-2.0 * r)
        if offset >= 0.0:
            # the combined exponential, exp(abs(offset) - u - r), is exp(-2*r)
            return 2.0 * math.exp(-2.0 * r) * math.expm1(-2.0 * offset) / denominator
        else:
            # the combined exponential, exp(abs(offset) - u - r), is exp(-2*u)
            return -2.0 * math.exp(-2.0 * u) * math.expm1(2.0 * offset) / denominator

    def interval_bounds(self, r: float, a: float, b: float) -> tuple[float, float]:
        """Return the interval ``[a, b]``."""
        return (a, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 2 recipes: a root next to the pole, and a root where the function has nearly leveled off.

        - Next to the pole: ``r`` from 2^-20 to 1, ``a`` from 2^-30 to 1/4 and ``b`` from 2 to 2^40.
          `check_param_tuple_validity` drops the tuples whose root does not lie above ``a``.
        - Nearly level: ``r`` from 2 to 2^7, ``a`` from 2^-30 to 1 and ``b`` from 2^8 to 2^40. The next power of 2
          for ``r`` would exceed its limit, `_HIGHEST_R`.
        """
        return (
            ParamSubsetGrid(
                axes=(
                    ParamAxis("r", -20.0, 0.0, 0.5, ParamNotation.POW2),
                    ParamAxis("a", -30.0, -2.0, 0.5, ParamNotation.POW2),
                    ParamAxis("b", 1.0, 40.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=220,
                summary=(
                    "The root lies close to the pole at 0, and the function is nearly flat right of it. Wider "
                    "intervals are harder, until the difficulty levels off."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("r", 1.0, 7.0, 0.25, ParamNotation.POW2),
                    ParamAxis("a", -30.0, 0.0, 0.5, ParamNotation.POW2),
                    ParamAxis("b", 8.0, 40.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=190,
                summary=(
                    "The root lies where the function has nearly leveled off, up to where only an extremely small "
                    "slope is left. The further out the root and the wider the interval, the harder the test problems."
                ),
            ),
        )

    def check_param_tuple_validity(self, r: float, a: float, b: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = HyperbolicCotangentParamConditions
        if not 0.0 < a < r < b:
            return ParamTupleValidity.new_invalid(conditions.ROOT_IS_INSIDE_AND_POLE_OUTSIDE_INTERVAL)
        elif not a >= _LOWEST_A:
            return ParamTupleValidity.new_invalid(conditions.LOWER_BOUND_IS_AWAY_FROM_POLE)
        elif not r <= _HIGHEST_R:
            return ParamTupleValidity.new_invalid(conditions.FUNCTION_VALUES_ARE_SQUARABLE)
        else:
            return ParamTupleValidity.new_valid()

    # coth(log(t)) is (t^2 + 1)/(t^2 - 1): 13/5 at t = 3/2, 5/3 at t = 2, and 5/4 at t = 3
    test_cases = (
        FormulaTestCase.value(params={"r": math.log(2.0), "a": 0.1, "b": 8.0}, x=math.log(2.0), c=0.0, expected=0.0),
        FormulaTestCase.value(
            params={"r": math.log(2.0), "a": 0.1, "b": 8.0}, x=math.log(1.5), c=0.0, expected=13.0 / 5.0 - 5.0 / 3.0
        ),
        FormulaTestCase.value(
            params={"r": math.log(2.0), "a": 0.1, "b": 8.0}, x=math.log(3.0), c=0.0, expected=5.0 / 4.0 - 5.0 / 3.0
        ),
        # c = log(2) stretches x about 0 by the factor 1/2
        FormulaTestCase.value(
            params={"r": math.log(2.0), "a": 0.1, "b": 8.0},
            x=2.0 * math.log(3.0),
            c=math.log(2.0),
            expected=5.0 / 4.0 - 5.0 / 3.0,
        ),
        # a negative c shifts x
        FormulaTestCase.value(
            params={"r": math.log(2.0), "a": 0.1, "b": 8.0},
            x=math.log(3.0) - 0.25,
            c=-0.25,
            expected=5.0 / 4.0 - 5.0 / 3.0,
        ),
        FormulaTestCase.invalid(params={"r": 0.5, "a": 0.0, "b": 8.0}),  # the pole on a bound
        FormulaTestCase.invalid(params={"r": 0.5, "a": 2.0**-31, "b": 8.0}),  # a bound too close to the pole
        FormulaTestCase.invalid(params={"r": 0.5, "a": 0.5, "b": 8.0}),  # the root on a bound
        FormulaTestCase.invalid(params={"r": 8.0, "a": 0.5, "b": 8.0}),
        FormulaTestCase.invalid(params={"r": 151.0, "a": 0.5, "b": 256.0}),  # f is too small right of the root
        FormulaTestCase.interval_bounds(params={"r": 0.5, "a": 0.125, "b": 8.0}, expected=(0.125, 8.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class HyperbolicCotangentPresentation(FormulaPresentation, formula=HyperbolicCotangent):
    """This class declares what a reader sees of `HyperbolicCotangent`."""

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
    expression = r"\coth(\tmp{u}) - \coth(\param{r})"
    interval = r"[\param{a}, \param{b}]"
    summary = (
        "The hyperbolic cotangent minus its value at the root. It falls steeply next to its pole at 0, and is nearly "
        "flat further right, where the hyperbolic cotangent approaches 1."
    )
    notes = (
        root_moves_by_c_note(r"\param{r}"),
        shifts_or_stretches_x_note(),
        shifted_or_stretched_position_and_offsets_note(),
        r"$f$ is computed as $$-\frac{\sinh(\Delta)}{\sinh(\tmp{u}) \sinh(\param{r})},$$ which equals the difference "
        r"of the 2 hyperbolic cotangents and keeps full precision next to the root, where that difference cancels.",
    )
    effect_of_c = ShiftsOrStretchesX()
