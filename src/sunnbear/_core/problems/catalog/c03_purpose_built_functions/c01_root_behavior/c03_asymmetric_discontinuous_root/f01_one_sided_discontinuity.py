"""This formula is the line ``u = x - c`` that jumps up by ``d`` where it crosses 0, and changes sign there."""

from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamNotation,
    ParamProductGrid,
    ParamRecipe,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY


class OneSidedDiscontinuity(Formula):
    """`OneSidedDiscontinuity` is ``u + d`` for ``u >= 0`` and ``u`` otherwise, with ``u = x - c``, on ``[-1, 1]``.

    The function is the line ``u`` up to ``x = c``, and continues ``d`` higher from there on. It is negative left of
    ``x = c`` and at least ``d`` from there on, so it takes no value 0: its sign changes at the jump, where it has no
    root, and bisection converges to the jump.

    ``d`` is the height of the jump: the distance along y between the 2 limits of f at ``x = c``, any value above 0.
    At a small ``d`` the function is nearly a straight line; at a large ``d`` the jump dominates, and the line beside it
    is nearly flat by comparison.

    A jump down gives the mirror image, with x, f and ``c`` negated, so the formula leaves it out.

    ``c`` shifts x, so the jump lies at ``x = c``.
    """

    number = (3, 1, 3, 1)
    name = "One-sided discontinuity"
    param_names = ("d",)

    @staticmethod
    def parametrized_fun(x: float, c: float, d: float) -> float:
        """Evaluate ``u + d`` for ``u >= 0`` and ``u`` otherwise, at ``u = x - c``."""
        u = x - c
        if u >= 0.0:
            return u + d
        else:
            return u

    def interval_bounds(self, d: float) -> tuple[float, float]:
        """Return the interval ``[-1, 1]``."""
        return (-1.0, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the recipe of ``d`` from 10^-10 to 10.

        Below 10^-10, the function is linear, within float64's precision, at more than
        `MAX_SHARE_OF_C_VALUES_WITH_LINEAR_F` of the values of ``c`` that candidate validation tests, so validation
        rejects it. At 10, the jump is 5 times the line's rise of 2 over the interval.
        """
        return (
            ParamProductGrid(
                axes=(ParamAxis("d", -10.0, 1.0, 0.1, ParamNotation.POW10),),
                summary=(
                    r"The sweep of $\param{d}$ from $10^{-10}$, the smallest jump at which the function is not too "
                    r"close to a straight line, to 10, 5 times the line's rise over the interval."
                ),
            ),
        )

    def is_param_tuple_valid(self, d: float) -> bool:
        """Check the parameter conditions listed in the presentation's `param_conditions`."""
        return d > 0.0

    test_cases = (
        FormulaTestCase.value(params={"d": 0.5}, x=0.5, c=0.0, expected=1.0),  # right of the jump
        FormulaTestCase.value(params={"d": 0.5}, x=-0.5, c=0.0, expected=-0.5),  # left of the jump
        FormulaTestCase.value(params={"d": 0.5}, x=0.3, c=0.3, expected=0.5),  # at the jump, the upper value
        FormulaTestCase.value(params={"d": 0.5}, x=0.2, c=0.3, expected=-0.1, rtol=1e-12),  # c moves the jump
        FormulaTestCase.invalid(params={"d": 0.0}),
        FormulaTestCase.invalid(params={"d": -1.0}),
        FormulaTestCase.interval_bounds(params={"d": 0.5}, expected=(-1.0, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class OneSidedDiscontinuityPresentation(FormulaPresentation, formula=OneSidedDiscontinuity):
    """This class declares what a reader sees of `OneSidedDiscontinuity`."""

    param_presentations = (
        ParamPresentation("d", latex_symbol="d", meaning="The height of the jump where the line crosses 0."),
    )
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = (
        r"\begin{cases} "
        r"\tmp{u} + \param{d} & \text{if } \tmp{u} \ge 0 \\ "
        r"\tmp{u} & \text{otherwise} "
        r"\end{cases}"
    )
    interval = "[-1, 1]"
    summary = "A line that jumps up where it crosses 0, so that it changes sign at the jump, where it has no root."
    notes = (r"A jump down gives the mirror image, with $\x$, $f$ and $\c$ negated, so $\param{d}$ is positive.",)
    param_conditions = (r"$\param{d} > 0$",)
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
