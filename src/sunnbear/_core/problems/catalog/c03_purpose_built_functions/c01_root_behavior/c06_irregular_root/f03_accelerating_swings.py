"""This formula is the line ``u = x - c`` times a positive factor that swings ever faster toward the root."""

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
from sunnbear._core.utils.math_functions import HIGHEST_ABS_FUNCTION_VALUE

# `AcceleratingSwings` limits the argument of its cosine to this value, because the quotient ``d/abs(u)`` can overflow
# at the floats closest to the root, and the cosine of infinity is undefined.
_HIGHEST_COSINE_ARGUMENT = 1e300


class AcceleratingSwingsParamConditions(ParamConditionsEnum):
    """`AcceleratingSwingsParamConditions` holds the conditions on the parameters of `AcceleratingSwings`."""

    W_IS_POSITIVE = r"$\param{w} > 0$"
    FUNCTION_VALUES_ARE_WITHIN_LIMIT = (
        r"$|f| \le 2 e^{\param{w}} \le 10^{150}$, so that $f$ stays far from overflow for every $\c$ of the benchmark"
    )
    D_IS_IN_RANGE = r"$0 < \param{d} \le 1$, where 1 is the distance from the root to both bounds at $\c = 0$"


class AcceleratingSwings(Formula):
    """`AcceleratingSwings` is ``u*exp(w*cos(d/u))`` with ``u = x - c``, on ``[-1, 1]``, and 0 at ``u = 0``.

    The factor swings between ``exp(-w)`` and ``exp(w)``:

    - much farther from the root than ``d``, ``d/u`` is nearly 0, so the factor is nearly constant and f is nearly a
      line;
    - the outermost minimum of the factor lies at the distance ``d/pi`` from the root;
    - closer to the root, the swings get ever faster. There, 2 successive x-values of a solver lie many swings apart,
      so the size of f varies between them without a visible pattern.

    The factor is always positive, so f changes sign only at its root. `Chirp` also oscillates ever faster toward 0, but
    it has infinitely many roots.

    ``c`` shifts x, so the root lies at ``x = c``.
    """

    number = (3, 1, 6, 3)
    name = "Accelerating swings"
    stable_id = "x5v2fsbk"
    param_names = ("w", "d")
    param_conditions = (AcceleratingSwingsParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, w: float, d: float) -> float:
        """Evaluate the line times its swinging factor, and 0 at the root, where ``d/u`` is undefined."""
        u = x - c
        if u == 0.0:
            return 0.0
        else:
            return u * math.exp(w * math.cos(min(d / abs(u), _HIGHEST_COSINE_ARGUMENT)))

    def interval_bounds(self, w: float, d: float) -> tuple[float, float]:
        """Return the interval ``[-1, 1]``."""
        return (-1.0, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 4 recipes, by the size of the swings: weak, moderate, extremely large, and hardly any.

        - The 3 recipes with clear swings keep ``d`` small, and smaller for larger swings, so that f is nearly a line
          outside a narrow zone around the root. In a wide zone, large swings would make the size of f vary by many
          orders of magnitude over much of the interval.
        - The recipe with hardly any swings starts at a ``w`` of 10^-8, where the difficulty has leveled off, and takes
          a large ``d``, because f would otherwise be too close to a line.
        """
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("w", -2.0, 0.0, 0.05, ParamNotation.POW10),
                    ParamAxis("d", -10.0, -5.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=60,
                summary="Weak swings that get ever faster toward the root, starting from nearly a straight line.",
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("w", 0.0, 1.0, 0.05, ParamNotation.POW10),
                    ParamAxis("d", -15.0, -5.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=110,
                summary=(
                    "Moderate swings that get ever faster toward the root, and stay close to it, so that the rest of "
                    "the function is nearly a line."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("w", 1.0, 2.5, 0.05, ParamNotation.POW10),
                    ParamAxis("d", -20.0, -10.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=70,
                summary=(
                    "Extremely large swings, over many orders of magnitude, in a zone so narrow that most of the "
                    "function is nearly a line."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("w", -8.0, -2.0, 0.25, ParamNotation.POW10),
                    ParamAxis("d", -5.0, 0.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=30,
                summary=(
                    "Swings so weak that the function is almost a straight line, which gives the easiest test problems "
                    "of this formula."
                ),
            ),
        )

    def check_param_tuple_validity(self, w: float, d: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = AcceleratingSwingsParamConditions
        if not w > 0.0:
            return ParamTupleValidity.new_invalid(conditions.W_IS_POSITIVE)
        elif not 0.0 < d <= 1.0:
            return ParamTupleValidity.new_invalid(conditions.D_IS_IN_RANGE)

        # ``abs(f)`` can be largest inside the interval, where the search for the c-range does not check it. The
        # exponent is capped so that the power does not overflow; at the cap, the power already exceeds the limit.
        if not 2.0 * math.exp(min(w, 700.0)) <= HIGHEST_ABS_FUNCTION_VALUE:
            return ParamTupleValidity.new_invalid(conditions.FUNCTION_VALUES_ARE_WITHIN_LIMIT)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        # the cosine is cos(1), -1 and 1 at the distances d, d/pi and d/(2*pi) from the root
        FormulaTestCase.value(
            params={"w": 2.0, "d": 1.0}, x=1.0, c=0.0, expected=math.exp(2.0 * math.cos(1.0)), rtol=1e-14
        ),
        FormulaTestCase.value(
            params={"w": 2.0, "d": 0.25 * math.pi}, x=0.25, c=0.0, expected=0.25 * math.exp(-2.0), rtol=1e-14
        ),
        FormulaTestCase.value(
            params={"w": 2.0, "d": 0.25 * math.pi}, x=-0.125, c=0.0, expected=-0.125 * math.exp(2.0), rtol=1e-14
        ),
        FormulaTestCase.value(  # c moves the root
            params={"w": 2.0, "d": 0.25 * math.pi}, x=0.75, c=0.5, expected=0.25 * math.exp(-2.0), rtol=1e-14
        ),
        FormulaTestCase.value(params={"w": 2.0, "d": 1.0}, x=0.5, c=0.5, expected=0.0),  # x is the root
        FormulaTestCase.invalid(params={"w": 0.0, "d": 1.0}),
        FormulaTestCase.invalid(params={"w": 400.0, "d": 1.0}),
        FormulaTestCase.invalid(params={"w": 1.0, "d": 0.0}),
        FormulaTestCase.invalid(params={"w": 1.0, "d": 2.0}),
        FormulaTestCase.interval_bounds(params={"w": 2.0, "d": 0.5}, expected=(-1.0, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class AcceleratingSwingsPresentation(FormulaPresentation, formula=AcceleratingSwings):
    """This class declares what a reader sees of `AcceleratingSwings`."""

    param_presentations = (
        ParamPresentation(
            "w",
            latex_symbol="w",
            meaning=r"The strength of the swings: the factor lies between $e^{-\param{w}}$ and $e^{\param{w}}$.",
        ),
        ParamPresentation(
            "d",
            latex_symbol="d",
            meaning=(
                "The distance from the root within which the swings lie. The outermost minimum of the factor lies at "
                r"the distance $\frac{\param{d}}{\pi}$."
            ),
        ),
    )
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = (
        r"\begin{cases} "
        r"0 & \text{if } \tmp{u} = 0 \\ "
        r"\tmp{u} \exp\left(\param{w} \cos\left(\frac{\param{d}}{\tmp{u}}\right)\right) & \text{otherwise} "
        r"\end{cases}"
    )
    interval = "[-1, 1]"
    summary = (
        "A line times a factor that swings up and down ever faster as x approaches the root. Far from the root, the "
        "factor is nearly constant, so the function is nearly a line there."
    )
    notes = (
        r"The factor is always positive, so $f$ changes sign only at its root $\x = \c$.",
        "Close to the root, 2 successive x-values of a solver lie many swings apart, so the size of the function "
        "varies between them without a visible pattern.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
