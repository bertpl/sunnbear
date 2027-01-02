"""This formula is the Tukey window minus a level, ``W(x - c) - d``, with the root on the window's cosine taper."""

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


class TukeyWindowParamConditions(ParamConditionsEnum):
    """`TukeyWindowParamConditions` holds the conditions on the parameters of `TukeyWindow`."""

    ALPHA_IS_IN_RANGE = r"$0 < \param{alpha} \le 1$"
    D_IS_BETWEEN_0_AND_1 = r"$0 < \param{d} < 1$"
    INTERVAL_REACHES_END_OF_WINDOW = r"$\param{b} \ge \frac{1}{2}$, so that the interval reaches the end of the window"


class TukeyWindow(Formula):
    """`TukeyWindow` is ``W(x - c) - d`` on ``[0, b]``, with the Tukey window ``W`` of width 1.

    With ``u = x - c``, the window ``W(u)`` is even. It is exactly 1 on its flat top, up to
    ``abs(u) = (1 - alpha)/2``, and exactly 0 from ``abs(u) = 1/2`` on. In between lies the taper, half a period of a
    cosine, which joins both flat parts with a slope of 0.

    The window is also called the tapered cosine window; at ``alpha = 1``, it is the Hann window.

    - ``alpha`` is the combined width of the 2 tapers as a share of the window's width, above 0 and at most 1. Each
      taper is ``alpha/2`` wide, so a small ``alpha`` gives nearly a step.
    - ``d`` is the level, between 0 and 1. For a tiny ``d``, the root lies at the foot of the taper, where the window's
      slope is about ``2*pi*sqrt(d)/alpha``.
    - ``b`` is the upper bound of the interval, at least 1/2, where the window ends. The interval starts at 0, so it
      leaves out the mirror image of the root.

    ``c`` shifts x, so the root at ``c = 0`` moves by ``c``.

    References:
        - Harris, F. J. (1978). On the use of windows for harmonic analysis with the discrete Fourier transform.
          Proceedings of the IEEE 66(1), 51-83. https://doi.org/10.1109/PROC.1978.10837
    """

    number = (2, 13, 1)
    name = "Tukey window"
    stable_id = "oot3cuhp"
    param_names = ("alpha", "d", "b")
    param_conditions = (TukeyWindowParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, alpha: float, d: float, b: float) -> float:
        """Evaluate ``W(x - c) - d``."""
        abs_u = abs(x - c)
        if abs_u <= 0.5 * (1.0 - alpha):
            return 1.0 - d
        elif abs_u >= 0.5:
            return -d
        else:
            # The distance 0.5 - abs_u to the window's end is exact in float64 next to the end, so a tiny W keeps its
            # relative accuracy. The usual form, (1 + cos(.))/2, loses it, because the 2 terms cancel there.
            return math.sin(math.pi * (0.5 - abs_u) / alpha) ** 2 - d

    def interval_bounds(self, alpha: float, d: float, b: float) -> tuple[float, float]:
        """Return the interval ``[0, b]``."""
        return (0.0, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 2 recipes: the root at the foot of a taper, and the root on a taper.

        - The foot: 120 triples of ``alpha`` from 2^-4 to 1, ``d`` from 2^-40 to 2^-4 and ``b`` from 1/2 to 2^20. The
          window reaches 0 with a slope of 0, so the closer the root lies to the window's end, the flatter f is there.
          Beyond ``b = 2^20``, the test problems hardly become harder.
        - The taper: 280 triples of ``alpha`` from 2^-18 to 1, ``d`` from 0.1 to 0.9 and ``b`` from 1/2 to 2^30.
        """
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("alpha", -4.0, 0.0, 1.0, ParamNotation.POW2),
                    ParamAxis("d", -40.0, -4.0, 1.0, ParamNotation.POW2),
                    ParamAxis("b", -1.0, 20.0, 1.0, ParamNotation.POW2),
                ),
                n_tuples=120,
                summary=(
                    "The root lies at the foot of a taper, in some test problems extremely close to the window's end. "
                    "The closer the root lies to that end, the harder the test problems."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("alpha", -18.0, 0.0, 1.0, ParamNotation.POW2),
                    ParamAxis("d", 0.1, 0.9, 0.1),
                    ParamAxis("b", -1.0, 30.0, 1.0, ParamNotation.POW2),
                ),
                n_tuples=280,
                summary=(
                    "The root lies on a taper, from a smooth one to nearly a step. The steeper the taper and the wider "
                    "the interval, the harder the test problems."
                ),
            ),
        )

    def check_param_tuple_validity(self, alpha: float, d: float, b: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = TukeyWindowParamConditions
        if not 0.0 < alpha <= 1.0:
            return ParamTupleValidity.new_invalid(conditions.ALPHA_IS_IN_RANGE)
        elif not 0.0 < d < 1.0:
            return ParamTupleValidity.new_invalid(conditions.D_IS_BETWEEN_0_AND_1)
        elif not b >= 0.5:
            return ParamTupleValidity.new_invalid(conditions.INTERVAL_REACHES_END_OF_WINDOW)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"alpha": 0.5, "d": 0.25, "b": 4.0}, x=0.0, c=0.0, expected=0.75),  # the flat top
        FormulaTestCase.value(
            params={"alpha": 0.5, "d": 0.25, "b": 4.0}, x=0.25, c=0.0, expected=0.75
        ),  # the end of the flat top
        FormulaTestCase.value(
            params={"alpha": 0.5, "d": 0.25, "b": 4.0}, x=0.375, c=0.0, expected=0.25
        ),  # halfway down the taper
        FormulaTestCase.value(
            params={"alpha": 0.5, "d": 0.25, "b": 4.0}, x=0.5, c=0.0, expected=-0.25
        ),  # the end of the window
        FormulaTestCase.value(
            params={"alpha": 0.5, "d": 0.25, "b": 4.0}, x=3.0, c=0.0, expected=-0.25
        ),  # beyond the window
        # at alpha = 1, W(1/3) = sin(pi/6)^2 = 1/4, on both sides of the window
        FormulaTestCase.value(params={"alpha": 1.0, "d": 0.5, "b": 4.0}, x=1.0 / 3.0, c=0.0, expected=-0.25),
        FormulaTestCase.value(params={"alpha": 1.0, "d": 0.5, "b": 4.0}, x=0.0, c=1.0 / 3.0, expected=-0.25),
        FormulaTestCase.invalid(params={"alpha": 0.0, "d": 0.25, "b": 4.0}),
        FormulaTestCase.invalid(params={"alpha": 1.5, "d": 0.25, "b": 4.0}),
        FormulaTestCase.invalid(params={"alpha": 0.5, "d": 0.0, "b": 4.0}),
        FormulaTestCase.invalid(params={"alpha": 0.5, "d": 1.0, "b": 4.0}),
        FormulaTestCase.invalid(params={"alpha": 0.5, "d": 0.25, "b": 0.375}),
        FormulaTestCase.interval_bounds(params={"alpha": 0.5, "d": 0.25, "b": 4.0}, expected=(0.0, 4.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class TukeyWindowPresentation(FormulaPresentation, formula=TukeyWindow):
    """This class declares what a reader sees of `TukeyWindow`."""

    param_presentations = (
        ParamPresentation(
            "alpha",
            latex_symbol=r"\alpha",
            meaning="The combined width of the 2 tapers as a share of the window's width.",
        ),
        ParamPresentation("d", latex_symbol="d", meaning="The level, between the window's values 0 and 1."),
        ParamPresentation("b", latex_symbol="b"),
    )
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = (
        r"\begin{cases} "
        r"1 - \param{d} & \text{if } |\tmp{u}| \le \frac{1 - \param{alpha}}{2} \\ "
        r"-\param{d} & \text{if } |\tmp{u}| \ge \frac{1}{2} \\ "
        r"\sin^2\left(\frac{\pi}{\param{alpha}} \left(\frac{1}{2} - |\tmp{u}|\right)\right) - \param{d} "
        r"& \text{otherwise} "
        r"\end{cases}"
    )
    interval = r"[0, \param{b}]"
    summary = (
        "The Tukey window, exactly flat on top and exactly 0 outside, with a cosine taper in between, minus a level. "
        "It has 1 root, which lies on the taper."
    )
    notes = (
        (
            r"The taper is usually written as $$\frac{1}{2} \left(1 + \cos\left(\frac{2 \pi}{\param{alpha}} "
            r"\left(|\tmp{u}| - \frac{1 - \param{alpha}}{2}\right)\right)\right).$$ The squared sine equals it, and "
            r"keeps full precision next to the end of the window, where the 1 and the cosine cancel."
        ),
        (
            r"The window is even, so the interval starts at 0 and leaves out the mirror image of the root. At "
            r"$\param{alpha} = 1$, the window has no flat top, and is the Hann window."
        ),
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
