"""This formula is the line ``u = x - c`` that jumps up where it crosses 0, by a step on each side of ``u = 0``."""

from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamNotation,
    ParamProductGrid,
    ParamRecipe,
    ParamSubsetGrid,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY


class LineWithDiscontinuousRoot(Formula):
    """`LineWithDiscontinuousRoot` is the line ``u = x - c`` on ``[-1, 1]``, with a jump at ``u = 0``.

    - for ``u > 0``, f is ``u + d``;
    - for ``u < 0``, f is ``u - alpha*d``;
    - at ``u = 0``, f is ``beta*d``.

    ``d`` is the height of the upper step, by which f lies above the line right of the jump, and ``alpha*d`` that of the
    lower step, by which f lies below the line left of the jump.

    An ``alpha`` above 1 would give nearly the mirror image, with x, f and ``c`` negated, of the test problem with
    ``1/alpha`` in place of ``alpha`` and ``alpha*d`` in place of ``d``, so the formula allows only ``alpha <= 1``.

    ``beta`` sets the value at the jump itself. At ``beta = 0`` f has a root there; otherwise f only changes sign there,
    and takes no value 0.

    A solver sees the effect of ``beta`` only when it evaluates f at exactly ``x = c``. That happens mostly where
    ``alpha*d`` is 0 or lost in rounding and ``d`` is tiny: f is then an exact line left of the jump and nearly the same
    line right of it, so a secant step returns exactly ``x = c``.

    ``c`` shifts x, so the jump lies at ``x = c``.
    """

    number = (3, 1, 3, 1)
    name = "Line with discontinuous root"
    stable_id = "jlnvv4ob"
    param_names = ("alpha", "beta", "d")

    @staticmethod
    def parametrized_fun(x: float, c: float, alpha: float, beta: float, d: float) -> float:
        """Evaluate the line plus the step of the side on which ``u = x - c`` lies, or ``beta*d`` at ``u = 0``."""
        u = x - c
        if u > 0.0:
            return u + d
        elif u < 0.0:
            return u - alpha * d
        else:
            return beta * d

    def interval_bounds(self, alpha: float, beta: float, d: float) -> tuple[float, float]:
        """Return the interval ``[-1, 1]``."""
        return (-1.0, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 4 recipes: 2 with a step on 1 side only, 1 with equal steps, and 1 with unequal steps.

        - Every recipe except that of unequal steps sweeps ``d`` from 10^-10, because validation rejects the function
          as linear at a much smaller ``d``.
        - Only 1 of the 2 recipes with a step on 1 side sweeps ``beta``, with ``d`` up to 10^-7.5, because ``beta`` has
          little effect on the solvers at a larger ``d``.
        - The recipe of unequal steps starts at ``d = 10^-6``, because at a smaller ``d`` the smallest values of
          ``alpha*d`` are lost in rounding, which gives the same test problems as ``alpha = 0``.
        """
        zero_alpha_axis = ParamAxis("alpha", 0.0, 0.0, 1.0)
        zero_beta_axis = ParamAxis("beta", 0.0, 0.0, 1.0)
        d_up_to_10_axis = ParamAxis("d", -10.0, 1.0, 0.1, ParamNotation.POW10)
        return (
            ParamProductGrid(
                axes=(zero_alpha_axis, zero_beta_axis, d_up_to_10_axis),
                summary=(
                    r"Step on 1 side: $\param{alpha} = 0$, $\param{beta} = 0$, and $\param{d}$ from $10^{-10}$ to "
                    r"10, 5 times the line's rise over the interval. At a much smaller $\param{d}$, the function is "
                    r"too close to a straight line to be a valid test problem."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    zero_alpha_axis,
                    ParamAxis("beta", -12.0, 0.0, 0.5, ParamNotation.POW10),
                    ParamAxis("d", -10.0, -7.5, 0.1, ParamNotation.POW10),
                ),
                n_tuples=100,
                summary=(
                    r"Tiny step on 1 side, with a value other than 0 at the jump: $\param{alpha} = 0$, $\param{beta}$ "
                    r"from $10^{-12}$ to 1, and $\param{d}$ from $10^{-10}$ to $10^{-7.5}$, where solvers often "
                    r"evaluate the function at exactly $\x = \c$."
                ),
            ),
            ParamProductGrid(
                axes=(ParamAxis("alpha", 1.0, 1.0, 1.0), zero_beta_axis, d_up_to_10_axis),
                summary=(
                    r"Equal steps: $\param{alpha} = 1$, $\param{beta} = 0$, and $\param{d}$ from $10^{-10}$ to 10."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("alpha", -10.0, 0.0, 0.25, ParamNotation.POW10),
                    zero_beta_axis,
                    ParamAxis("d", -6.0, 2.0, 0.25, ParamNotation.POW10),
                ),
                n_tuples=200,
                summary=(
                    r"Unequal steps, the hardest test problems: $\param{alpha}$ from $10^{-10}$ to 1, "
                    r"$\param{beta} = 0$, and $\param{d}$ from $10^{-6}$ to $10^2$."
                ),
            ),
        )

    def is_param_tuple_valid(self, alpha: float, beta: float, d: float) -> bool:
        """Check the parameter conditions listed in the presentation's `param_conditions`."""
        return 0.0 <= alpha <= 1.0 and 0.0 <= beta <= 1.0 and d > 0.0

    test_cases = (
        FormulaTestCase.value(params={"alpha": 0.5, "beta": 0.25, "d": 0.5}, x=0.5, c=0.0, expected=1.0),
        FormulaTestCase.value(params={"alpha": 0.5, "beta": 0.25, "d": 0.5}, x=-0.5, c=0.0, expected=-0.75),
        # at x = c, f is beta*d
        FormulaTestCase.value(params={"alpha": 0.5, "beta": 0.25, "d": 0.5}, x=0.3, c=0.3, expected=0.125),
        # at beta = 0, f has a root at x = c
        FormulaTestCase.value(params={"alpha": 0.5, "beta": 0.0, "d": 0.5}, x=0.3, c=0.3, expected=0.0),
        # c moves the jump
        FormulaTestCase.value(params={"alpha": 0.0, "beta": 0.0, "d": 0.5}, x=0.2, c=0.3, expected=-0.1, rtol=1e-12),
        FormulaTestCase.invalid(params={"alpha": -0.5, "beta": 0.0, "d": 0.5}),
        FormulaTestCase.invalid(params={"alpha": 2.0, "beta": 0.0, "d": 0.5}),
        FormulaTestCase.invalid(params={"alpha": 0.5, "beta": -0.5, "d": 0.5}),
        FormulaTestCase.invalid(params={"alpha": 0.5, "beta": 2.0, "d": 0.5}),
        FormulaTestCase.invalid(params={"alpha": 0.5, "beta": 0.0, "d": 0.0}),
        FormulaTestCase.interval_bounds(params={"alpha": 0.5, "beta": 0.0, "d": 0.5}, expected=(-1.0, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class LineWithDiscontinuousRootPresentation(FormulaPresentation, formula=LineWithDiscontinuousRoot):
    """This class declares what a reader sees of `LineWithDiscontinuousRoot`."""

    param_presentations = (
        ParamPresentation(
            "alpha", latex_symbol=r"\alpha", meaning=r"The height of the lower step, as a share of $\param{d}$."
        ),
        ParamPresentation(
            "beta", latex_symbol=r"\beta", meaning=r"The function's value at the jump, as a share of $\param{d}$."
        ),
        ParamPresentation("d", latex_symbol="d", meaning="The height of the upper step."),
    )
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = (
        r"\begin{cases} "
        r"\tmp{u} + \param{d} & \text{if } \tmp{u} > 0 \\ "
        r"\param{beta} \param{d} & \text{if } \tmp{u} = 0 \\ "
        r"\tmp{u} - \param{alpha} \param{d} & \text{if } \tmp{u} < 0 "
        r"\end{cases}"
    )
    interval = "[-1, 1]"
    summary = (
        "A line that jumps up where it crosses 0, by 2 steps that can differ in height: one left of the jump and one "
        "right of it."
    )
    notes = (
        r"At $\param{beta} = 0$ the function has a root at the jump. At $\param{beta} > 0$ it changes sign there, but "
        r"has no root.",
        r"$\param{beta}$ matters only to a solver that evaluates the function at exactly $\x = \c$. That happens often "
        r"where $\param{alpha} = 0$ and $\param{d}$ is tiny, because the function is then an exact line left of the "
        r"jump and nearly the same line right of it. At $\param{beta} = 0$, that evaluation finds the root, and the "
        r"solver stops.",
        r"A value of $\param{alpha}$ above 1 would give nearly the mirror image, with $\x$, $f$ and $\c$ negated, "
        r"of the test problem with $1 / \param{alpha}$ in place of $\param{alpha}$ and $\param{alpha} \param{d}$ in "
        r"place of $\param{d}$.",
    )
    param_conditions = (
        r"$0 \le \param{alpha} \le 1$",
        r"$0 \le \param{beta} \le 1$",
        r"$\param{d} > 0$",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
