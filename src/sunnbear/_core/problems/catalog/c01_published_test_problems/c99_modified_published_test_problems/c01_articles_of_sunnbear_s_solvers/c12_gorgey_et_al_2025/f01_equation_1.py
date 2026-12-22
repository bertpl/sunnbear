"""This module holds formula f1.99.1.12.1, the modified version of the published formula f1.1.12.1.

A change of formula f1.1.12.1 may need a matching change of this module.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class ModifiedGorgeyEtAl2025Equation1(Formula):
    """This formula is the modified version of formula f1.1.12.1, from Gorgey et al. (2025).

    The survey writes the source's function as ``(x + 2)*(x + 1)*(x - 3)^3``; the published intervals are `[-2.5, 3]`;
    `[2, 3.5]` (Figure 1's caption and the text below Table 2).

    Roots `-2`, `-1` and `3`; the text names `3` as the root found.

    The formula holds only the test problem on ``[-2.5, 3]``. The interval ``[-2.5, 3]`` becomes ``[-2.5, 3.06]``: its
    upper bound moves right of the triple root at 3 by 1% of the published interval's width, rounded half up to 1
    significant digit, so that ``b`` is not a root and the interval holds all 3 roots, -2, -1 and 3.

    ``c`` shifts x by the rule of category 1, with ``c_scale`` the rounded width of the new interval.

    The published test problem on ``[-2.5, 3]`` does not satisfy the benchmark suite inclusion conditions, because
    ``f(b)`` is 0 at the triple root ``b = 3``.
    """

    number = (1, 99, 1, 12, 1)
    name = "Equation 1"
    stable_id = "q6gbsgeb"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 10.0 * c
        return (x + 2) * (x + 1) * (x - 3) ** 3

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (-2.5, 3.06)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the modified function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=-0.832, c=0.139, expected=-38.63089614110562),
        FormulaTestCase.interval_bounds(params={}, expected=(-2.5, 3.06)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class ModifiedGorgeyEtAl2025Equation1Presentation(FormulaPresentation, formula=ModifiedGorgeyEtAl2025Equation1):
    """This class declares what a reader sees of `ModifiedGorgeyEtAl2025Equation1`."""

    param_presentations = ()
    location_in_publication = "Equation 1"
    definitions = ((r"\tmp{u}", r"\x - 10 \c"),)
    expression = r"\left(\tmp{u} + 2\right) \left(\tmp{u} + 1\right) \left(\tmp{u} - 3\right)^{3}"
    interval = "[-2.5, 3.06]"
    summary = "A quintic with 2 simple roots and, above them, a triple root, around which the quintic is flat."
    notes = (
        (
            "The interval ends at 3.06, not at the published 3, which is the triple root, so that the "
            "function is not 0 there; the interval still holds all 3 roots, $-2$, $-1$ and 3."
        ),
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=10.0)
