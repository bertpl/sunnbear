"""This module holds formula f1.99.2.12.8, the modified version of the published formula f1.2.12.8.

A change of formula f1.2.12.8 may need a matching change of this module.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class ModifiedSabharwal2019Function6(Formula):
    """This formula is the modified version of formula f1.2.12.8, from Sabharwal (2019).

    The survey writes the source's function as ``x^2 + 5*x + 2``; the published interval is ``[-6, 0]``.

    No sign change on `[-6, 0]`, which holds both roots, `(-5 - sqrt(17))/2` and `(-5 + sqrt(17))/2`.

    The formula changes the published interval ``[-6, 0]`` to ``[-6, -0.9]``: its upper bound moves left of the second
    root, near -0.44, so that the interval holds 1 of the 2 roots. ``c`` shifts x by the rule of category 1, with
    ``c_scale`` the rounded width of the new interval.

    The published test problem does not satisfy the benchmark suite inclusion conditions, because the published
    interval holds 2 roots, an even number, so that ``f(a)`` and ``f(b)`` have the same sign.
    """

    number = (1, 99, 2, 12, 8)
    name = "Function 6"
    stable_id = "ka3vi3g7"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 10.0 * c
        return x**2 + 5 * x + 2

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (-6.0, -0.9)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the modified function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=-4.47, c=0.1275, expected=6.280024999999995),
        FormulaTestCase.interval_bounds(params={}, expected=(-6.0, -0.9)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class ModifiedSabharwal2019Function6Presentation(FormulaPresentation, formula=ModifiedSabharwal2019Function6):
    """This class declares what a reader sees of `ModifiedSabharwal2019Function6`."""

    param_presentations = ()
    location_in_publication = "Table 2, function 6"
    definitions = ((r"\tmp{u}", r"\x - 10 \c"),)
    expression = r"\tmp{u}^{2} + 5 \tmp{u} + 2"
    interval = "[-6, -0.9]"
    summary = "A parabola with only the lower of its 2 simple roots on the interval."
    notes = (
        (
            "The interval ends at $-0.9$, not at the published 0, so that it holds 1 of the published "
            "interval's 2 roots: with an even number of roots, the function has the same sign at both "
            "published bounds."
        ),
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=10.0)
