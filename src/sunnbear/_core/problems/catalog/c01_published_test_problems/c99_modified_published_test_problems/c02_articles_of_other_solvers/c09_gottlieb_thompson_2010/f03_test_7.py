"""This module holds formula f1.99.2.9.3, the modified version of the published formula f1.2.9.3.

A change of formula f1.2.9.3 may need a matching change of this module.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class ModifiedGottliebThompson2010Test7(Formula):
    """This formula is the modified version of formula f1.2.9.3, from Gottlieb, Thompson (2010).

    The source's function is ``1/x - 1``; the published interval is ``[0.5, 2]``.

    The formula evaluates the published function at ``x + 1``, on the published interval shifted by -1, ``[-0.5, 1]``,
    so that the root, 1, becomes 0; ``c`` shifts x by the rule of category 1, with ``c_scale`` the rounded width of the
    interval.

    The published test problem does not satisfy the benchmark suite inclusion conditions, because the conditions
    require bisection to spend a fixed number of evaluations, and bisection stops early where a midpoint lands on an
    exact 0 of f.

    The published function is exactly 0 only at a few floats next to the root, 1. An equivalent form on the published
    interval is still exactly 0 there, so bisection could still stop early.

    Floats lie closer together next to 0 than next to 1, so after the shift a midpoint rarely lands on a float at which
    f is exactly 0.

    The formula computes the shifted function as ``-x/(1 + x)``, because adding 1 to x would round x, which makes f
    exactly 0 at many x-values next to the root.
    """

    number = (1, 99, 2, 9, 3)
    name = "Test 7"
    stable_id = "rn1jhmqg"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``u + 1`` with ``u = x - c_scale*c``, as ``-u/(1 + u)``.

        Category 1 states the rule for ``c_scale``.
        """
        x = x - 1.0 * c
        return -x / (1 + x)

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (-0.5, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the modified function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.interval_bounds(params={}, expected=(-0.5, 1.0)),
        FormulaTestCase.value(params={}, x=0.25, c=0.375, expected=0.14285714285714285),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class ModifiedGottliebThompson2010Test7Presentation(FormulaPresentation, formula=ModifiedGottliebThompson2010Test7):
    """This class declares what a reader sees of `ModifiedGottliebThompson2010Test7`."""

    param_presentations = ()
    location_in_publication = "Table 1, test 7"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"-\frac{\tmp{u}}{1 + \tmp{u}}"
    interval = "[-0.5, 1]"
    summary = (
        "A hyperbola, steepest at the lower bound, with a pole below that bound and a root at a distance "
        "of 1 above the pole."
    )
    notes = (
        (
            r"The expression is the published function, $\frac{1}{\x} - 1$, evaluated at $\x + 1$, on the "
            "published interval $[0.5, 2]$ shifted by $-1$. The shift moves the root to 0, where floats lie "
            "closer together, so that bisection rarely lands on an x-value at which the function is exactly "
            "0."
        ),
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
