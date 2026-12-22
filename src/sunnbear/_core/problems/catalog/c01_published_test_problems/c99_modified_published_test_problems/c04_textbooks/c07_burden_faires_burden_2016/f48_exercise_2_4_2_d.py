"""This module holds formula f1.99.4.7.48, the modified version of the published formula f1.4.7.48.

A change of formula f1.4.7.48 may need a matching change of this module.
"""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class ModifiedBurdenFairesBurden2016Exercise242D(Formula):
    """This formula is the modified version of formula f1.4.7.48, from Burden, Faires, Burden (2016).

    The survey writes the source's function as ``exp(3*x) - 27*x^6 + 27*x^4*exp(x) - 9*x^2*exp(2*x)``; the published
    interval is ``[3, 5]``.

    As 2.4-2(a). It equals `(exp(x) - 3*x^2)^3`, the cube of 2.3-6(e)'s function.

    The formula computes the published function in the equivalent form ``(exp(x) - 3*x**2)**3``, on the published
    interval; ``c`` shifts x by the rule of category 1, with ``c_scale`` the rounded width of the published interval.

    The published test problem does not satisfy the benchmark suite inclusion conditions, because the conditions require
    bisection to spend a fixed number of evaluations, and bisection stops early where a midpoint lands on an exact 0 of
    f.

    Near the root, the 4 terms of the published form cancel, so that f is exactly 0 at many x-values within about 4e-5
    of the root; in ``(exp(x) - 3*x**2)**3``, only the rounding of ``exp(x) - 3*x**2`` can change the sign of f, and
    ``exp(x) - 3*x**2`` has a simple root, so that the sign of f can be wrong only at x-values at most about 1 float64
    value away from the root.
    """

    number = (1, 99, 4, 7, 48)
    name = "Exercise 2.4-2(d)"
    stable_id = "vr7p2nxo"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``y = x - c_scale*c``, as ``(exp(y) - 3*y**2)**3``.

        Category 1 states the rule for ``c_scale``.
        """
        x = x - 1.0 * c
        return (math.exp(x) - 3 * x**2) ** 3

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (3.0, 5.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the modified function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.interval_bounds(params={}, expected=(3.0, 5.0)),
        FormulaTestCase.value(params={}, x=3.6, c=0.5, expected=-291.7044964422511),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class ModifiedBurdenFairesBurden2016Exercise242DPresentation(
    FormulaPresentation, formula=ModifiedBurdenFairesBurden2016Exercise242D
):
    """This class declares what a reader sees of `ModifiedBurdenFairesBurden2016Exercise242D`."""

    param_presentations = ()
    location_in_publication = "Exercise 2.4-2(d)"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"\left(e^{\tmp{u}} - 3 \tmp{u}^{2}\right)^{3}"
    interval = "[3, 5]"
    summary = (
        "A cube, below 1 in magnitude only on a band 0.1 wide around the triple root, and increasing steeply above "
        "that root."
    )
    notes = (
        (
            r"The expression equals the published function, $$e^{3 \tmp{u}} - 27 \tmp{u}^{6} + 27 "
            r"\tmp{u}^{4} e^{\tmp{u}} - 9 \tmp{u}^{2} e^{2 \tmp{u}},$$ without the cancellation that "
            "makes the published function exactly 0 at many x-values next to the root."
        ),
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
