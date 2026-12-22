"""This formula is the line ``x - c``, with a power term beyond -1 and 1 that bends both ends away from the line."""

from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamNotation,
    ParamRecipe,
    ParamSubsetGrid,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY


class LineWithCurvedEnds(Formula):
    """`LineWithCurvedEnds` is the line ``x - c`` on ``[-1-d, 1+d]``, with ends that curve away from the line.

    - on ``[-1, 1]``, f is ``x - c``;
    - for ``x > 1``, f is ``x - c + w*((x - 1)/d)^p``;
    - for ``x < -1``, f is ``x - c - alpha*w*((-x - 1)/d)^p``.

    ``w`` is how far f deviates from the line at the upper bound, and ``alpha*w`` how far at the lower bound. These 2
    deviations set how difficult the test problem is.

    ``d`` is the width of each curved end, and ``p`` is the power, which sets the shape of both ends. At ``p = 1`` the
    ends are straight lines with a steeper slope, so f has a kink at -1 and at 1.

    An ``alpha`` above 1 gives the mirror image, with x, f and ``c`` negated, of the test problem with ``1/alpha`` in
    place of ``alpha`` and ``alpha*w`` in place of ``w``, so the formula allows only ``alpha <= 1``.

    ``c`` shifts f along y, so the root lies at ``x = c`` when ``c`` is on ``[-1, 1]``, and on a curved end otherwise.
    """

    number = (3, 2, 3, 1)
    name = "Line with curved ends"
    stable_id = "ao046di8"
    param_names = ("p", "alpha", "w", "d")

    @staticmethod
    def parametrized_fun(x: float, c: float, p: float, alpha: float, w: float, d: float) -> float:
        """Evaluate the line ``x - c`` plus the deviation of the end on which x lies."""
        if x > 1.0:
            return x - c + w * ((x - 1.0) / d) ** p
        elif x < -1.0:
            return x - c - alpha * w * ((-x - 1.0) / d) ** p
        else:
            return x - c

    def interval_bounds(self, p: float, alpha: float, w: float, d: float) -> tuple[float, float]:
        """Return the interval ``[-1-d, 1+d]``."""
        return (-1.0 - d, 1.0 + d)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 3 recipes: 2 for a tiny ``w``, with equal and with unequal deviations, and 1 for a larger ``w``.

        ``p`` and ``d`` change the shape of the ends, with little effect on the difficulty at a tiny ``w``, so all 3
        recipes sweep them over the same values.
        """
        p_axis = ParamAxis("p", 0.0, 3.0, 0.25, ParamNotation.POW2)
        alpha_axis = ParamAxis("alpha", -3.0, 0.0, 0.25, ParamNotation.POW10)
        tiny_w_axis = ParamAxis("w", -10.0, -8.0, 0.05, ParamNotation.POW10)
        d_axis = ParamAxis("d", -2.0, 1.0, 0.25, ParamNotation.POW10)
        return (
            ParamSubsetGrid(
                axes=(p_axis, ParamAxis("alpha", 1.0, 1.0, 1.0), tiny_w_axis, d_axis),
                n_tuples=120,
                summary=(
                    r"Almost a straight line, equal deviations: $\param{alpha} = 1$, $\param{w}$ from $10^{-10}$ to "
                    r"$10^{-8}$, $\param{p}$ from 1 to $2^3$, and $\param{d}$ from $10^{-2}$ to 10. Below "
                    r"$\param{w} = 10^{-10}$, the function is too close to a straight line to be a "
                    r"valid test problem."
                ),
            ),
            ParamSubsetGrid(
                axes=(p_axis, alpha_axis, tiny_w_axis, d_axis),
                n_tuples=120,
                summary=(
                    r"Almost a straight line, unequal deviations: $\param{alpha}$ from $10^{-3}$ to 1, $\param{w}$ "
                    r"from $10^{-10}$ to $10^{-8}$, $\param{p}$ from 1 to $2^3$, and $\param{d}$ from $10^{-2}$ to 10."
                ),
            ),
            ParamSubsetGrid(
                axes=(p_axis, alpha_axis, ParamAxis("w", -8.0, 0.0, 0.1, ParamNotation.POW10), d_axis),
                n_tuples=200,
                summary=(
                    r"Slightly to moderately curved ends: $\param{alpha}$ from $10^{-3}$ to 1, $\param{w}$ from "
                    r"$10^{-8}$ to 1, $\param{p}$ from 1 to $2^3$, and $\param{d}$ from $10^{-2}$ to 10."
                ),
            ),
        )

    def is_param_tuple_valid(self, p: float, alpha: float, w: float, d: float) -> bool:
        """Check the parameter conditions listed in the presentation's `param_conditions`."""
        return p >= 1.0 and 0.0 <= alpha <= 1.0 and w > 0.0 and d > 0.0

    test_cases = (
        FormulaTestCase.value(params={"p": 2.0, "alpha": 0.5, "w": 1.0, "d": 1.0}, x=0.25, c=0.25, expected=0.0),
        # the curved ends start at -1 and 1
        FormulaTestCase.value(params={"p": 2.0, "alpha": 0.5, "w": 1.0, "d": 1.0}, x=1.0, c=0.0, expected=1.0),
        FormulaTestCase.value(params={"p": 2.0, "alpha": 0.5, "w": 1.0, "d": 1.0}, x=-1.0, c=0.0, expected=-1.0),
        # halfway along each end, the power term is (1/2)^2 = 1/4
        FormulaTestCase.value(params={"p": 2.0, "alpha": 0.5, "w": 1.0, "d": 1.0}, x=1.5, c=0.0, expected=1.75),
        FormulaTestCase.value(params={"p": 2.0, "alpha": 0.5, "w": 1.0, "d": 1.0}, x=-1.5, c=0.0, expected=-1.625),
        # c shifts f along y, also on a curved end
        FormulaTestCase.value(params={"p": 2.0, "alpha": 0.5, "w": 1.0, "d": 1.0}, x=1.5, c=1.75, expected=0.0),
        FormulaTestCase.invalid(params={"p": 0.5, "alpha": 0.5, "w": 1.0, "d": 1.0}),
        FormulaTestCase.invalid(params={"p": 2.0, "alpha": -0.5, "w": 1.0, "d": 1.0}),
        FormulaTestCase.invalid(params={"p": 2.0, "alpha": 2.0, "w": 1.0, "d": 1.0}),
        FormulaTestCase.invalid(params={"p": 2.0, "alpha": 0.5, "w": 0.0, "d": 1.0}),
        FormulaTestCase.invalid(params={"p": 2.0, "alpha": 0.5, "w": 1.0, "d": 0.0}),
        FormulaTestCase.interval_bounds(params={"p": 2.0, "alpha": 0.5, "w": 1.0, "d": 0.5}, expected=(-1.5, 1.5)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class LineWithCurvedEndsPresentation(FormulaPresentation, formula=LineWithCurvedEnds):
    """This class declares what a reader sees of `LineWithCurvedEnds`."""

    param_presentations = (
        ParamPresentation("p", latex_symbol="p"),
        ParamPresentation(
            "alpha",
            latex_symbol=r"\alpha",
            meaning=r"The deviation from the line at the lower bound, as a share of $\param{w}$.",
        ),
        ParamPresentation("w", latex_symbol="w", meaning="The deviation from the line at the upper bound."),
        ParamPresentation("d", latex_symbol="d", meaning="The width of each curved end."),
    )
    expression = (
        r"\x - \c + \begin{cases} "
        r"\param{w} \left(\frac{\x - 1}{\param{d}}\right)^{\param{p}} & \text{if } \x > 1 \\ "
        r"-\param{alpha} \param{w} \left(\frac{-\x - 1}{\param{d}}\right)^{\param{p}} & \text{if } \x < -1 \\ "
        r"0 & \text{otherwise} "
        r"\end{cases}"
    )
    interval = r"[-1 - \param{d}, 1 + \param{d}]"
    summary = (
        "A straight line whose ends curve away from it, each by a power term that is 0 where the end starts. For tiny "
        "deviations at the bounds, the function is almost a straight line over the whole interval."
    )
    notes = (
        r"$\param{w}$ and $\param{alpha}$ set how difficult the test problem is, because they set how far the function "
        r"deviates from a straight line. $\param{d}$ and $\param{p}$ change the shape of the ends, with little effect "
        r"on the difficulty where $\param{w}$ is tiny.",
        r"At $\param{p} = 1$ the ends are straight too, with a steeper slope, so $f$ has a kink at $\x = -1$ and at "
        r"$\x = 1$.",
        r"A value of $\param{alpha}$ above 1 would give the mirror image, with $\x$, $f$ and $\c$ negated, of the "
        r"test problem with $1 / \param{alpha}$ in place of $\param{alpha}$ and $\param{alpha} \param{w}$ in place "
        r"of $\param{w}$.",
    )
    param_conditions = (
        r"$\param{p} \ge 1$",
        r"$0 \le \param{alpha} \le 1$",
        r"$\param{w} > 0$",
        r"$\param{d} > 0$",
    )
    effect_of_c = ShiftsXOrY(y_shift_per_unit_of_c=-1.0)
