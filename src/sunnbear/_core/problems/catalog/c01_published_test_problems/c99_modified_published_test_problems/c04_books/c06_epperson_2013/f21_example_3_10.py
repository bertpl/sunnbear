"""This module holds formula f1.99.4.6.21, the modified version of the published formula f1.4.6.21.

A change of formula f1.4.6.21 may need a matching change of this module.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class ModifiedEpperson2013Example310(Formula):
    """This formula is the modified version of formula f1.4.6.21, from Epperson (2013).

    The survey writes the source's function as ``x^4 - x - 1``; the published interval is `[-2, 2]` (Fig. 3.11).

    Real roots 1.22074408460576 and -0.72449195900052, complex roots `-0.24812606280262 ± 1.03398206097597i`. Newton
    from `x0 = 1.25` and `x0 = -0.75`, then deflation (Ex. 3.10, Table 3.7); Durand–Kerner from complex starts (Ex.
    3.11, Table 3.8), and from the real starts 1, -1, 2, -2, where it fails (Ex. 3.14, Table 3.11).

    The formula changes the published interval ``[-2, 2]`` to ``[-2, 1]``: the upper bound moves left of the second
    root, near 1.22, so that the interval holds 1 of the 2 roots; ``c`` shifts x by the rule of category 1, with
    ``c_scale`` the rounded width of the new interval.

    The published test problem does not satisfy the benchmark suite inclusion conditions, because the published
    interval holds 2 roots, an even number, so that ``f(a)`` and ``f(b)`` have the same sign.
    """

    number = (1, 99, 4, 6, 21)
    name = "Example 3.10"
    stable_id = "gpujpa1o"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``.

        Category 1 states the rule for ``c_scale``.
        """
        x = x - 1.0 * c
        return x**4 - x - 1

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (-2.0, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the modified function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=-1.1, c=0.75, expected=12.563506250000003),
        FormulaTestCase.interval_bounds(params={}, expected=(-2.0, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class ModifiedEpperson2013Example310Presentation(FormulaPresentation, formula=ModifiedEpperson2013Example310):
    """This class declares what a reader sees of `ModifiedEpperson2013Example310`."""

    param_presentations = ()
    location_in_publication = "Examples 3.10, 3.11, 3.14"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"\tmp{u}^{4} - \tmp{u} - 1"
    interval = "[-2, 1]"
    summary = (
        "A convex quartic that falls steeply from the lower bound through 1 simple root, with the quartic's minimum"
        " 1.35 to the right of that root."
    )
    notes = (
        (
            "The interval ends at 1, not at the published 2, so that it holds 1 of the published "
            "interval's 2 roots: with an even number of roots, the function has the same sign at both "
            "published bounds."
        ),
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
