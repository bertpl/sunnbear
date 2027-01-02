"""This formula is a cosine-sum window minus a level, ``W(x - c) - d``, for several windows of signal processing."""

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

# `_COEFFICIENTS_PER_WINDOW` holds 1 row per window, in the order of the parameter `window`: the coefficients w0 to w4
# of the window's cosines, as the references of `CosineSumWindow` print them.
_COEFFICIENTS_PER_WINDOW = (
    (0.5, 0.5, 0.0, 0.0, 0.0),  # 1: Hann
    (0.42, 0.5, 0.08, 0.0, 0.0),  # 2: Blackman
    (0.355768, 0.487396, 0.144232, 0.012604, 0.0),  # 3: Nuttall (with a continuous 1st derivative)
    (0.35875, 0.48829, 0.14128, 0.01168, 0.0),  # 4: Blackman-Harris (4 terms)
    (0.3635819, 0.4891775, 0.1365995, 0.0106411, 0.0),  # 5: Blackman-Nuttall
    (7938.0 / 18608.0, 9240.0 / 18608.0, 1430.0 / 18608.0, 0.0, 0.0),  # 6: exact Blackman
    (0.54, 0.46, 0.0, 0.0, 0.0),  # 7: Hamming
    (0.21557895, 0.41663158, 0.277263158, 0.083578947, 0.006947368),  # 8: flat top
)
# `_VALUE_AT_ENDS_PER_WINDOW` holds each window's value at its ends, x = -1/2 and x = 1/2, which is
# w0 - w1 + w2 - w3 + w4. The values come from exact decimal arithmetic: in float64, the sum is about -2e-17 for windows
# 2 and 3, which end at exactly 0.
_VALUE_AT_ENDS_PER_WINDOW = (0.0, 0.0, 0.0, 6e-5, 3.628e-4, 128.0 / 18608.0, 0.08, -4.21051e-4)


class CosineSumWindowParamConditions(ParamConditionsEnum):
    """`CosineSumWindowParamConditions` holds the conditions on the parameters of `CosineSumWindow`."""

    WINDOW_IS_INTEGER_IN_RANGE = (
        r"$\param{window}$ is an integer from 1 to 8, because each of these values stands for 1 window"
    )
    D_IS_BETWEEN_0_AND_1 = r"$0 < \param{d} < 1$, because the window falls from 1 at its center to 0 beyond its ends"
    INTERVAL_REACHES_END_OF_WINDOW = r"$\param{b} \ge \frac{1}{2}$, so that the interval reaches the end of the window"
    LEVEL_LIES_ABOVE_WINDOW_AT_UPPER_BOUND = (
        r"at $\param{b} = \frac{1}{2}$, $\param{d} > \fn{W}\left(\frac{1}{2}\right)$, so that $f$ has opposite signs "
        r"at both bounds"
    )


class CosineSumWindow(Formula):
    """`CosineSumWindow` is ``W(x - c) - d`` on ``[0, b]``, with 1 of several named windows ``W`` of width 1.

    With ``u = x - c``, the window is ``w0 + w1*cos(2*pi*u) + w2*cos(4*pi*u) + w3*cos(6*pi*u) + w4*cos(8*pi*u)`` for
    ``abs(u) <= 1/2``, and exactly 0 beyond. It is even, and falls on both sides from its height of 1 at ``u = 0``. The
    more cosines a window has, the narrower its hump is.

    - ``window`` picks the window, and with it ``w0`` to ``w4``. The windows differ most in how they end:

      - 1 (Hann), 2 (Blackman) and 3 (Nuttall, with a continuous 1st derivative) end at exactly 0, with a slope of 0.
      - 4 (Blackman-Harris with 4 terms), 5 (Blackman-Nuttall), 6 (exact Blackman) and 7 (Hamming) end with a jump to 0,
        from a height between 0.00006 and 0.08.
      - 8 (flat top) falls below 0 well before its end, and ends slightly below 0.

    - ``d`` is the level, between 0 and 1. If it lies below the window's height at its end, f changes sign in the jump
      and is never exactly 0 there.
    - ``b`` is the upper bound of the interval. It is at least 1/2, so that the interval reaches the end of the window.
      The interval starts at 0, so it leaves out the mirror image of the root.

    At ``b = 1/2``, a tuple is valid only when ``d`` lies above the window's height at its end, because f must have
    opposite signs at the bounds.

    ``c`` shifts x, so the root at ``c = 0`` moves by ``c``.

    SciPy and MATLAB call window 5, not window 3, the Nuttall window.

    References:
        - Harris, F. J. (1978). On the use of windows for harmonic analysis with the discrete Fourier transform.
          Proceedings of the IEEE 66(1), 51-83. https://doi.org/10.1109/PROC.1978.10837, for windows 1, 2, 4, 6 and 7.
        - Nuttall, A. H. (1981). Some windows with very good sidelobe behavior. IEEE Transactions on Acoustics, Speech,
          and Signal Processing 29(1), 84-91. https://doi.org/10.1109/TASSP.1981.1163506, for windows 3 and 5.
        - D'Antona, G. and Ferrero, A. (2006). Digital Signal Processing for Measurement Systems. Springer.
          https://doi.org/10.1007/0-387-28666-7, for window 8.
    """

    number = (2, 13, 7)
    name = "Cosine-sum window"
    stable_id = "qh0r486a"
    param_names = ("window", "d", "b")
    param_conditions = (CosineSumWindowParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, window: float, d: float, b: float) -> float:
        """Evaluate ``W(x - c) - d``."""
        # the distance to the window's end is exact in float64 next to the end
        distance_to_end = 0.5 - abs(x - c)
        if distance_to_end < 0.0:
            return -d
        else:
            # The identity cos(2*pi*k*(1/2 - v)) = (-1)^k*(1 - 2*sin(pi*k*v)^2), with v the distance to the window's
            # end, turns the sum of the cosines into the window's value at its end plus a sum of squared sines, which is
            # small next to the end. So a tiny W keeps its relative accuracy there, where the cosines would cancel.
            i_window = int(window) - 1
            coefficients = _COEFFICIENTS_PER_WINDOW[i_window]
            window_value = _VALUE_AT_ENDS_PER_WINDOW[i_window]
            sign = 1.0
            for k in range(1, 5):
                window_value += sign * 2.0 * coefficients[k] * math.sin(math.pi * k * distance_to_end) ** 2
                sign = -sign
            return window_value - d

    def interval_bounds(self, window: float, d: float, b: float) -> tuple[float, float]:
        """Return the interval ``[0, b]``."""
        return (0.0, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 4 recipes: the flank of every window, and a low level for each of the 3 ways in which a window ends.

        - The flank: every window, with ``d`` from 0 to 1 and ``b`` from 1/2 to 2^30. Both ends of ``d`` are invalid.
        - The foot of windows 1 to 3, which end at 0: ``d`` from 2^-40 to 2^-5 and ``b`` from 1/2 to 2^30.
        - The jump at the end of windows 4 to 7: ``d`` from 2^-40 to 2^-5 and ``b`` from 1 to 2^30. ``b`` starts at 1,
          because at ``b = 1/2`` no level inside the jump is valid.
        - Window 8, which crosses every level before its end: ``d`` from 2^-40 to 2^-5 and ``b`` from 1/2 to 2^30.

        In every recipe, ``b`` stops at 2^30, because the test problems get easier in a wider interval.
        """
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("window", 1.0, 8.0, 1.0),
                    ParamAxis("d", 0.0, 1.0, 0.05),
                    ParamAxis("b", -1.0, 30.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=170,
                summary=(
                    "The root nearly always lies on the flank of the window. The lower the level and the wider the "
                    "interval, the harder the test problems. An even wider interval would make them easier again."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("window", 1.0, 3.0, 1.0),
                    ParamAxis("d", -40.0, -5.0, 0.5, ParamNotation.POW2),
                    ParamAxis("b", -1.0, 30.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=130,
                summary=(
                    "The window ends at 0 with a slope of 0, and the root lies close to that end. The closer, the "
                    "harder the test problems. An even wider interval would make them easier."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("window", 4.0, 7.0, 1.0),
                    ParamAxis("d", -40.0, -5.0, 0.5, ParamNotation.POW2),
                    ParamAxis("b", 0.0, 30.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=130,
                summary=(
                    "The window ends at a small height above 0, and the level lies below that height or slightly above "
                    "it. Most of these functions change sign in the jump. An even wider interval would give easier "
                    "test problems."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("window", 8.0, 8.0, 1.0),
                    ParamAxis("d", -40.0, -5.0, 0.5, ParamNotation.POW2),
                    ParamAxis("b", -1.0, 30.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=75,
                summary=(
                    "The flat top window falls below 0 before it ends, so even an extremely low level crosses its "
                    "flank. An even wider interval would give easier test problems."
                ),
            ),
        )

    def check_param_tuple_validity(self, window: float, d: float, b: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = CosineSumWindowParamConditions
        if not (1.0 <= window <= len(_COEFFICIENTS_PER_WINDOW) and window == math.floor(window)):
            return ParamTupleValidity.new_invalid(conditions.WINDOW_IS_INTEGER_IN_RANGE)
        elif not 0.0 < d < 1.0:
            return ParamTupleValidity.new_invalid(conditions.D_IS_BETWEEN_0_AND_1)
        elif not b >= 0.5:
            return ParamTupleValidity.new_invalid(conditions.INTERVAL_REACHES_END_OF_WINDOW)
        elif not self._has_opposite_signs_at_bounds(window, d, b):
            return ParamTupleValidity.new_invalid(conditions.LEVEL_LIES_ABOVE_WINDOW_AT_UPPER_BOUND)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"window": 1.0, "d": 0.25, "b": 4.0}, x=0.0, c=0.0, expected=0.75),  # the center
        # the Hann window at 1/3 is (1 + cos(2*pi/3))/2 = 1/4, on both sides of the center
        FormulaTestCase.value(params={"window": 1.0, "d": 0.5, "b": 4.0}, x=1.0 / 3.0, c=0.0, expected=-0.25),
        FormulaTestCase.value(params={"window": 1.0, "d": 0.5, "b": 4.0}, x=0.0, c=1.0 / 3.0, expected=-0.25),
        # at 1/4, the cosines are 0, -1, 0 and 1, so W = w0 - w2 + w4
        FormulaTestCase.value(params={"window": 8.0, "d": 0.25, "b": 4.0}, x=0.25, c=0.0, expected=-0.30473684),
        FormulaTestCase.value(
            params={"window": 2.0, "d": 0.25, "b": 4.0}, x=0.5, c=0.0, expected=-0.25
        ),  # the end of a window that ends at 0
        FormulaTestCase.value(
            params={"window": 7.0, "d": 0.0625, "b": 4.0}, x=0.5, c=0.0, expected=0.0175
        ),  # the end of a window that ends above 0
        FormulaTestCase.value(
            params={"window": 7.0, "d": 0.0625, "b": 4.0}, x=0.75, c=0.0, expected=-0.0625
        ),  # beyond the window
        FormulaTestCase.invalid(params={"window": 0.0, "d": 0.25, "b": 4.0}),
        FormulaTestCase.invalid(params={"window": 1.5, "d": 0.25, "b": 4.0}),
        FormulaTestCase.invalid(params={"window": 9.0, "d": 0.25, "b": 4.0}),
        FormulaTestCase.invalid(params={"window": 1.0, "d": 0.0, "b": 4.0}),
        FormulaTestCase.invalid(params={"window": 1.0, "d": 1.0, "b": 4.0}),
        FormulaTestCase.invalid(params={"window": 1.0, "d": 0.25, "b": 0.375}),
        FormulaTestCase.invalid(params={"window": 7.0, "d": 0.0625, "b": 0.5}),  # f is positive at both bounds
        FormulaTestCase.interval_bounds(params={"window": 1.0, "d": 0.25, "b": 4.0}, expected=(0.0, 4.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class CosineSumWindowPresentation(FormulaPresentation, formula=CosineSumWindow):
    """This class declares what a reader sees of `CosineSumWindow`."""

    param_presentations = (
        ParamPresentation(
            "window",
            latex_symbol="j",
            meaning=(
                r"The window, which sets the coefficients $w_{\param{window},k}$: 1 Hann, 2 Blackman, 3 Nuttall (with "
                r"a continuous 1st derivative), 4 Blackman-Harris (4 terms), 5 Blackman-Nuttall, 6 exact Blackman, 7 "
                r"Hamming, 8 flat top."
            ),
        ),
        ParamPresentation("d", latex_symbol="d", meaning="The level."),
        ParamPresentation("b", latex_symbol="b", meaning="The upper bound of the interval."),
    )
    definitions = (
        (
            r"\fn{W}(\x)",
            r"\begin{cases} "
            r"\sum_{k=0}^{4} w_{\param{window},k} \cos(2 \pi k \x) & \text{if } |\x| \le \frac{1}{2} \\ "
            r"0 & \text{otherwise} "
            r"\end{cases}",
        ),
    )
    expression = r"\fn{W}(\x - \c) - \param{d}"
    interval = r"[0, \param{b}]"
    summary = (
        "A window of signal processing, minus a level. The window is a hump, computed as a sum of cosines, and is "
        "exactly 0 beyond the ends of the hump. The function changes sign once, on the flank of the hump or in the "
        "jump at its end."
    )
    notes = (
        (
            r"These are the 8 windows, with their coefficients and their value at both ends: "
            r"$$\footnotesize \begin{array}{c|l|lllll|l} "
            r"\param{window} & \text{window} & w_{\param{window},0} & w_{\param{window},1} & w_{\param{window},2} "
            r"& w_{\param{window},3} & w_{\param{window},4} & \fn{W}(1/2) \\ \hline "
            r"1 & \text{Hann} & 0.5 & 0.5 & 0 & 0 & 0 & 0 \\ "
            r"2 & \text{Blackman} & 0.42 & 0.5 & 0.08 & 0 & 0 & 0 \\ "
            r"3 & \text{Nuttall (with a continuous 1st derivative)} & 0.355768 & 0.487396 & 0.144232 & 0.012604 & 0 "
            r"& 0 \\ "
            r"4 & \text{Blackman-Harris (4 terms)} & 0.35875 & 0.48829 & 0.14128 & 0.01168 & 0 & 0.00006 \\ "
            r"5 & \text{Blackman-Nuttall} & 0.3635819 & 0.4891775 & 0.1365995 & 0.0106411 & 0 & 0.0003628 \\ "
            r"6 & \text{exact Blackman} & 7938/18608 & 9240/18608 & 1430/18608 & 0 & 0 & 128/18608 \\ "
            r"7 & \text{Hamming} & 0.54 & 0.46 & 0 & 0 & 0 & 0.08 \\ "
            r"8 & \text{flat top} & 0.21557895 & 0.41663158 & 0.277263158 & 0.083578947 & 0.006947368 & -0.000421051 "
            r"\end{array}$$"
        ),
        r"$\c$ shifts the curve along the x-axis, so the root moves by $\c$ and stays at the same point of the curve.",
        (
            r"Windows 4 to 7 end with a jump, from the height in the table to 0. If the level lies below that height, "
            r"the function changes sign in the jump and is never exactly 0 there."
        ),
        (
            r"Windows 1 to 3 end at exactly 0, and window 8 falls below 0 before its end, so these 4 windows cross "
            r"every level before they end."
        ),
        (
            r"The window is computed from the distance $\frac{1}{2} - |\x|$ to its end, as "
            r"$$\fn{W}(\x) = \fn{W}\left(\frac{1}{2}\right) - 2 \sum_{k=1}^{4} (-1)^k w_{\param{window},k} "
            r"\sin^2\left(\pi k \left(\frac{1}{2} - |\x|\right)\right).$$ This sum equals the sum of cosines, and "
            r"keeps full precision next to the end of the window, where the cosines nearly cancel."
        ),
        r"The window is even, so the interval starts at 0 and leaves out the mirror image of the root.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
