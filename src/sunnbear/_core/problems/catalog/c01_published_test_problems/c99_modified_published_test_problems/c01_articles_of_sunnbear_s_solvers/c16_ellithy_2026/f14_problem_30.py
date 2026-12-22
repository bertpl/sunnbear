"""This module holds formula f1.99.1.16.14, the modified version of the published formula f1.1.16.14.

A change of formula f1.1.16.14 may need a matching change of this module.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class ModifiedEllithy2026Problem30(Formula):
    """This formula is the modified version of formula f1.1.16.14, from Ellithy (2026).

    The source prints 1 function in 2 rows, each on its own interval:

    - 30: the survey writes the source's function as ``(x - 1)*(x - 2)*...*(x - 20)``; the published interval is ``[0,
      1.5]``
    - 31: the survey writes the source's function as ``(x - 1)*(x - 2)*...*(x - 20)``; the published interval is ``[19,
      21]``

    The function is Wilkinson's polynomial, which the author's file writes out as the product of all 20 factors ``(x -
    1)`` to ``(x - 20)``.

    The formula holds only the test problem of row 31. The formula changes the published interval ``[19, 21]`` to
    ``[19.02, 21]``: its lower bound moves right of the root at 19 by 1% of the published interval's width, rounded half
    up to 1 significant digit.

    ``c`` shifts x by the rule of category 1, with ``c_scale`` the rounded width of the new interval.

    The published test problem on ``[19, 21]`` does not satisfy the benchmark suite inclusion conditions, because
    ``f(a)`` is 0 at the root ``a = 19``.
    """

    number = (1, 99, 1, 16, 14)
    name = "Problem 30"
    stable_id = "e63swkm3"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        # the loop multiplies the 20 factors (x - 1) to (x - 20) from the left, in the order of the author's file
        product = x - 1
        for i in range(2, 21):
            product *= x - i
        return product

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (19.02, 21.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the modified function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=19.6, c=0.495, expected=-861217411598204.5),
        FormulaTestCase.interval_bounds(params={}, expected=(19.02, 21.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class ModifiedEllithy2026Problem30Presentation(FormulaPresentation, formula=ModifiedEllithy2026Problem30):
    """This class declares what a reader sees of `ModifiedEllithy2026Problem30`."""

    param_presentations = ()
    location_in_publication = "dataset.json, problems 30 and 31"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"\prod_{i=1}^{20} (\tmp{u} - i)"
    interval = "[19.02, 21]"
    summary = (
        "Wilkinson's polynomial, above $10^{15}$ in magnitude over most of the interval, with 1 of its 20 roots on "
        "the interval."
    )
    notes = (
        (
            "The interval starts at 19.02, not at the published 19, which is a root, so that the "
            "function is not 0 there."
        ),
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
