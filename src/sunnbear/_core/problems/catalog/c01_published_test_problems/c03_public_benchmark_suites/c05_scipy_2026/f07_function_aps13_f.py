"""This module holds a formula of SciPy (2026)."""

import math
import sys

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY

# MAX_EXP_ARGUMENT is the largest argument for which float64 exp does not overflow.
MAX_EXP_ARGUMENT = math.log(sys.float_info.max)


class Scipy2026FunctionAps13F(Formula):
    """This formula comes from SciPy (2026).

    The source's function is ``x/exp(1/x^2)``, and ``0`` where ``x = 0`` or ``1/x^2 > _MAX_EXPABLE``, with
    ``_MAX_EXPABLE = log(np.finfo(float).max)``, about 709.78; the formula's interval is ``[-1, 4]``.
    """

    number = (1, 3, 5, 7)
    name = "Function aps13_f"
    stable_id = "rezblwn2"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 10.0 * c
        # the condition below is the source's ``1/x^2 > _MAX_EXPABLE`` without the division, so that the condition is
        # also true at x = 0 and where x*x underflows to 0
        if x * x * MAX_EXP_ARGUMENT < 1.0:
            return 0.0
        else:
            return x / math.exp(1.0 / (x * x))

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (-1.0, 4.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    # a case with `atol=0.0` has an expected value so small that the default `atol`
    # would accept any value near 0, 0 among them
    test_cases = (
        FormulaTestCase.value(params={}, x=0.5, c=0.0, expected=0.00915781944436709),
        FormulaTestCase.value(params={}, x=0.5, c=0.125, expected=-0.12675998655454956),
        FormulaTestCase.value(params={}, x=0.0, c=0.0, expected=0.0),
        FormulaTestCase.value(params={}, x=1e-200, c=0.0, expected=0.0),
        FormulaTestCase.value(params={}, x=0.01, c=0.0, expected=0.0, atol=0.0),
        FormulaTestCase.value(params={}, x=0.04, c=0.0, expected=1.4723423419207585e-273, atol=0.0),
        FormulaTestCase.interval_bounds(params={}, expected=(-1.0, 4.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Scipy2026FunctionAps13FPresentation(FormulaPresentation, formula=Scipy2026FunctionAps13F):
    """This class declares what a reader sees of `Scipy2026FunctionAps13F`."""

    param_presentations = ()
    location_in_publication = "Collection “aps”, aps13_f"
    definitions = ((r"\tmp{u}", r"\x - 10 \c"),)
    expression = (
        r"\begin{cases} "
        r"0 & \text{if } 709.78 \, \tmp{u}^2 < 1 \\ "
        r"\frac{\tmp{u}}{e^{1/\tmp{u}^2}} & \text{otherwise} "
        r"\end{cases}"
    )
    interval = "[-1, 4]"
    summary = (
        "A function odd about its root, with all derivatives 0 at that root and exactly 0 on a band 0.075 wide "
        "around that root."
    )
    notes = (
        r"The expression is 0 where $e^{1/\tmp{u}^2}$ exceeds the largest float64 value, which is about "
        r"$e^{709.78}$.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=10.0)
