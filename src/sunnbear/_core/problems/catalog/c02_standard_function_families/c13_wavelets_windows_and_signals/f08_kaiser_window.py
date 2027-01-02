"""This formula is the Kaiser window minus a level, ``I0(beta*sqrt(1 - u^2))/I0(beta) - d`` with ``u = x - c``."""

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
from sunnbear._core.utils.math_functions import bessel_i0_scaled


class KaiserWindowParamConditions(ParamConditionsEnum):
    """`KaiserWindowParamConditions` holds the conditions on the parameters of `KaiserWindow`."""

    BETA_IS_POSITIVE = r"$\param{beta} > 0$, because the window is a plain rectangle at $\param{beta} = 0$"
    D_IS_BETWEEN_0_AND_1 = r"$0 < \param{d} < 1$, because the window falls from 1 at its center to 0 beyond its ends"
    INTERVAL_REACHES_END_OF_WINDOW = r"$\param{b} \ge 1$, so that the interval reaches the end of the window"
    LEVEL_LIES_ABOVE_WINDOW_AT_UPPER_BOUND = (
        r"at $\param{b} = 1$, $\param{d} > \frac{1}{I_0(\param{beta})}$, so that $f$ has opposite signs at both bounds"
    )


class KaiserWindow(Formula):
    """`KaiserWindow` is ``W(x - c) - d`` on ``[0, b]``, with the Kaiser window ``W`` of width 2.

    With ``u = x - c``, the window is ``I0(beta*sqrt(1 - u^2))/I0(beta)`` for ``abs(u) <= 1``, and exactly 0 beyond.
    ``I0`` is the modified Bessel function of the 1st kind of order 0.

    The window is even, and falls from 1 at ``u = 0`` to ``1/I0(beta)`` at its end, where it jumps to 0. It is also
    called the I0-sinh window.

    - ``beta`` is the shape, above 0. For a ``beta`` close to 0, the window is nearly a rectangle. The larger ``beta``
      is, the narrower the hump and the lower the jump: for a large ``beta``, the window is close to the bell curve
      ``exp(-beta*u^2/2)``.
    - ``d`` is the level, between 0 and 1. If it lies below ``1/I0(beta)``, f changes sign in the jump and is never
      exactly 0 there.
    - ``b`` is the upper bound of the interval. It is at least 1, so that the interval reaches the end of the window.
      The interval starts at 0, so it leaves out the mirror image of the root.

    At ``b = 1``, a tuple is valid only when ``d`` lies above ``1/I0(beta)``, because f must have opposite signs at the
    bounds.

    ``c`` shifts x, so the root at ``c = 0`` moves by ``c``.

    References:
        - Kaiser, J. F. and Schafer, R. W. (1980). On the use of the I0-sinh window for spectrum analysis. IEEE
          Transactions on Acoustics, Speech, and Signal Processing 28(1), 105-107.
          https://doi.org/10.1109/TASSP.1980.1163349
    """

    number = (2, 13, 8)
    name = "Kaiser window"
    stable_id = "no9tuw5e"
    param_names = ("beta", "d", "b")
    param_conditions = (KaiserWindowParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, beta: float, d: float, b: float) -> float:
        """Evaluate ``W(x - c) - d``."""
        abs_u = abs(x - c)
        if abs_u > 1.0:
            return -d
        else:
            # I0 itself overflows for a beta above about 714, so W is computed from exp(-z)*I0(z), which stays finite.
            # W is then the ratio of 2 such values times exp(-beta*(1 - s)), with s = sqrt(1 - u^2).
            #
            # The code computes 1 - s as u^2/(1 + s), which does not cancel next to the center of the window.
            s = math.sqrt((1.0 - abs_u) * (1.0 + abs_u))
            exponential_factor = math.exp(-beta * abs_u * abs_u / (1.0 + s))
            return exponential_factor * bessel_i0_scaled(beta * s) / bessel_i0_scaled(beta) - d

    def interval_bounds(self, beta: float, d: float, b: float) -> tuple[float, float]:
        """Return the interval ``[0, b]``."""
        return (0.0, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 3 recipes: the flank of the hump, a low level on a narrow hump, and the jump.

        - The flank: ``beta`` from 4 to 2^20, ``d`` from 0 to 1 and ``b`` from 1 to 2^30. Both ends of ``d`` are
          invalid.
        - A low level: ``beta`` from 16 to 2^20, ``d`` from 2^-40 to 2^-5 and ``b`` from 1 to 2^30.
        - The jump: ``beta`` from 2^-5 to 8, ``d`` from 2^-40 to 1/2 and ``b`` from 2 to 2^30. ``b`` starts at 2,
          because at ``b = 1`` no level inside the jump is valid.

        In every recipe, ``b`` stops at 2^30, because the test problems get easier in a wider interval.
        """
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("beta", 2.0, 20.0, 0.5, ParamNotation.POW2),
                    ParamAxis("d", 0.0, 1.0, 0.05),
                    ParamAxis("b", 0.0, 30.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=140,
                summary=(
                    "The root nearly always lies on the flank of the hump, from a wide hump to an extremely narrow "
                    "one. The lower the level and the wider the interval, the harder the test problems. An even wider "
                    "interval would make them easier again."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("beta", 4.0, 20.0, 0.5, ParamNotation.POW2),
                    ParamAxis("d", -40.0, -5.0, 0.5, ParamNotation.POW2),
                    ParamAxis("b", 0.0, 30.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=130,
                summary=(
                    "The hump is narrow and the level is low, so the function changes sign where the window has nearly "
                    "reached 0. An even wider interval would give easier test problems."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("beta", -5.0, 3.0, 0.25, ParamNotation.POW2),
                    ParamAxis("d", -40.0, -1.0, 0.5, ParamNotation.POW2),
                    ParamAxis("b", 1.0, 30.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=120,
                summary=(
                    "The window ends with a clear jump, and the level nearly always lies below the height of that "
                    "jump. The lower the level, the harder the test problems. An even wider interval would make them "
                    "easier."
                ),
            ),
        )

    def check_param_tuple_validity(self, beta: float, d: float, b: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = KaiserWindowParamConditions
        if not beta > 0.0:
            return ParamTupleValidity.new_invalid(conditions.BETA_IS_POSITIVE)
        elif not 0.0 < d < 1.0:
            return ParamTupleValidity.new_invalid(conditions.D_IS_BETWEEN_0_AND_1)
        elif not b >= 1.0:
            return ParamTupleValidity.new_invalid(conditions.INTERVAL_REACHES_END_OF_WINDOW)
        elif not self._has_opposite_signs_at_bounds(beta, d, b):
            return ParamTupleValidity.new_invalid(conditions.LEVEL_LIES_ABOVE_WINDOW_AT_UPPER_BOUND)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"beta": 4.0, "d": 0.25, "b": 4.0}, x=0.0, c=0.0, expected=0.75),  # the center
        # at u = 3/5, sqrt(1 - u^2) is 4/5, so W = I0(4*beta/5)/I0(beta), on both sides of the center
        FormulaTestCase.value(
            params={"beta": 1.0, "d": 0.5, "b": 4.0},
            x=0.6,
            c=0.0,
            expected=1.1665149228698027 / 1.2660658777520083 - 0.5,
        ),
        FormulaTestCase.value(
            params={"beta": 1.0, "d": 0.5, "b": 4.0},
            x=0.0,
            c=0.6,
            expected=1.1665149228698027 / 1.2660658777520083 - 0.5,
        ),
        FormulaTestCase.value(
            params={"beta": 1.0, "d": 0.5, "b": 4.0}, x=1.0, c=0.0, expected=1.0 / 1.2660658777520083 - 0.5
        ),  # the end of the window
        FormulaTestCase.value(params={"beta": 1.0, "d": 0.5, "b": 4.0}, x=1.5, c=0.0, expected=-0.5),  # beyond it
        FormulaTestCase.invalid(params={"beta": 0.0, "d": 0.5, "b": 4.0}),
        FormulaTestCase.invalid(params={"beta": 1.0, "d": 0.0, "b": 4.0}),
        FormulaTestCase.invalid(params={"beta": 1.0, "d": 1.0, "b": 4.0}),
        FormulaTestCase.invalid(params={"beta": 1.0, "d": 0.5, "b": 0.75}),
        FormulaTestCase.invalid(params={"beta": 1.0, "d": 0.5, "b": 1.0}),  # f is positive at both bounds
        FormulaTestCase.interval_bounds(params={"beta": 1.0, "d": 0.5, "b": 4.0}, expected=(0.0, 4.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class KaiserWindowPresentation(FormulaPresentation, formula=KaiserWindow):
    """This class declares what a reader sees of `KaiserWindow`."""

    param_presentations = (
        ParamPresentation(
            "beta",
            latex_symbol=r"\beta",
            meaning=(
                "The shape. For a value close to 0, the window is nearly a rectangle. The larger the value, the "
                "narrower the hump and the lower the jump at its ends."
            ),
        ),
        ParamPresentation("d", latex_symbol="d", meaning="The level."),
        ParamPresentation("b", latex_symbol="b", meaning="The upper bound of the interval."),
    )
    definitions = (
        (
            r"\fn{W}(\x)",
            r"\begin{cases} "
            r"\frac{I_0\left(\param{beta} \sqrt{1 - \x^2}\right)}{I_0(\param{beta})} & \text{if } |\x| \le 1 \\ "
            r"0 & \text{otherwise} "
            r"\end{cases}",
        ),
    )
    expression = r"\fn{W}(\x - \c) - \param{d}"
    interval = r"[0, \param{b}]"
    summary = (
        "The Kaiser window of signal processing, minus a level. The window is a hump that ends with a jump, and is "
        "exactly 0 beyond the ends of the hump. The function changes sign once, on the flank of the hump or in the "
        "jump."
    )
    notes = (
        (
            r"$I_0$ is the modified Bessel function of the 1st kind of order 0. For a large $\param{beta}$, the window "
            r"is close to the bell curve $e^{-\param{beta} \x^2/2}$."
        ),
        r"$\c$ shifts the curve along the x-axis, so the root moves by $\c$ and stays at the same point of the curve.",
        (
            r"The window ends with a jump, from the height $\frac{1}{I_0(\param{beta})}$ to 0. If the level lies below "
            r"that height, the function changes sign in the jump and is never exactly 0 there."
        ),
        (
            r"With $s = \sqrt{1 - \x^2}$, the window is computed as "
            r"$$e^{-\param{beta} (1 - s)} \cdot \frac{e^{-\param{beta} s} I_0(\param{beta} s)}"
            r"{e^{-\param{beta}} I_0(\param{beta})},$$ because $I_0(\param{beta})$ itself overflows for a "
            r"$\param{beta}$ above about 714. The factor $1 - s$ is computed as $\frac{\x^2}{1 + s}$, which keeps full "
            r"precision next to the center of the window."
        ),
        r"The window is even, so the interval starts at 0 and leaves out the mirror image of the root.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
