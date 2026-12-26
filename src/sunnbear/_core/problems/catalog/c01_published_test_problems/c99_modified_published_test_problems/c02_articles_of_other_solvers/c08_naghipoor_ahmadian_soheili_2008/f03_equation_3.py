"""This module holds formula f1.99.2.8.3, the modified version of the published formula f1.2.8.3.

A change of formula f1.2.8.3 may need a matching change of this module.
"""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class ModifiedNaghipoorAhmadianSoheili2008Equation3(Formula):
    """This formula is the modified version of formula f1.2.8.3, from Naghipoor, Ahmadian, Soheili (2008).

    The source's function is ``exp(x^2 + 7*x - 30) - 1``; the published interval is ``[2.8, 3.1]``.

    The formula evaluates the published function at ``x + 3``, on the published interval shifted by -3, ``[-0.2,
    0.1]``, so that the root, 3, becomes 0; ``c`` shifts x by the rule of category 1, with ``c_scale`` the rounded
    width of the interval.

    The published test problem does not satisfy the benchmark suite inclusion conditions, because the conditions
    require bisection to spend a fixed number of evaluations, and bisection stops early where a midpoint lands on an
    exact 0 of f.

    The published function is exactly 0 only at a few floats next to the root, 3. An equivalent form on the published
    interval is still exactly 0 there, so bisection could still stop early.

    Floats lie closer together next to 0 than next to 3, so after the shift a midpoint rarely lands on a float at which
    f is exactly 0.

    The formula computes the shifted function as ``expm1(x*(x + 13))``, because adding 3 to x would round x, which
    makes f exactly 0 at many x-values next to the root.
    """

    number = (1, 99, 2, 8, 3)
    name = "Equation 3"
    stable_id = "zkjdi6oi"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``u + 3`` with ``u = x - c_scale*c``, as ``expm1(u*(u + 13))``.

        Category 1 states the rule for ``c_scale``.
        """
        x = x - 0.1 * c
        return math.expm1(x * (x + 13))

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (-0.2, 0.1)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the modified function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.interval_bounds(params={}, expected=(-0.2, 0.1)),
        FormulaTestCase.value(params={}, x=-0.0625, c=0.375, expected=-0.7247292169102477),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class ModifiedNaghipoorAhmadianSoheili2008Equation3Presentation(
    FormulaPresentation, formula=ModifiedNaghipoorAhmadianSoheili2008Equation3
):
    """This class declares what a reader sees of `ModifiedNaghipoorAhmadianSoheili2008Equation3`."""

    param_presentations = ()
    location_in_publication = "Table 1, equation 3"
    definitions = ((r"\tmp{u}", r"\x - 0.1 \c"),)
    expression = r"\operatorname{expm1}\left(\tmp{u} (\tmp{u} + 13)\right)"
    interval = "[-0.2, 0.1]"
    summary = (
        "An exponential minus 1, with 1 root and a slope that grows 50-fold between the x-value 0.2 below "
        "that root and the x-value 0.1 above it."
    )
    notes = (
        (
            r"The expression is the published function, $e^{\x^{2} + 7 \x - 30} - 1$, evaluated at $\x + 3$, "
            "on the published interval $[2.8, 3.1]$ shifted by $-3$. The shift moves the root to 0, where "
            "floats lie closer together, so that bisection rarely lands on an x-value at which the function "
            r"is exactly 0. $\operatorname{expm1}(z)$ is $e^z - 1$, computed without cancellation."
        ),
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=0.1)
