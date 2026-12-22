"""This module holds formula f1.99.3.4.7, the modified version of the published formula f1.3.4.7.

A change of formula f1.3.4.7 may need a matching change of this module.
"""

import math
import sys

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY
from sunnbear._core.utils.math_functions import tiny_linear_term

# MAX_EXP_ARGUMENT is the largest argument for which float64 exp does not overflow.
MAX_EXP_ARGUMENT = math.log(sys.float_info.max)


class ModifiedScipy2026FunctionAps13F(Formula):
    """This formula is the modified version of formula f1.3.4.7, from SciPy (2026).

    The source's function is ``x/exp(1/x^2)``, and ``0`` where ``x = 0`` or ``1/x^2 > _MAX_EXPABLE``, with
    ``_MAX_EXPABLE`` about 709.78; the published interval is ``[-1, 4]``.

    The formula adds ``TINY_LINEAR_TERM_SLOPE*x`` to the published function, on the published interval; ``c`` shifts x
    by the rule of category 1, before the formula adds the term. `TINY_LINEAR_TERM_SLOPE` is about 4.5e-277.

    The published test problem does not satisfy the benchmark suite inclusion conditions, because the conditions require
    bisection to spend a fixed number of evaluations, and bisection stops early where a midpoint lands on an exact 0 of
    f.

    In float64, the published function is exactly 0 within about 0.04 of the root, because its true values there lie
    below float64's range; no way of writing the function avoids these exact zeros.

    With the term, f is exactly 0 only within about 5e-48 of the root, where the term underflows too; beyond about 0.04
    from the root, the term changes f by less than the rounding error of f.

    The modification changes what the test problem tests: with the published function, a solver may stop at any
    x-value within about 0.04 of the root, while with the term a solver must locate the root, near which f is the
    linear term.
    """

    number = (1, 99, 3, 4, 7)
    name = "Function aps13_f"
    stable_id = "e2i6q1cs"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``y = x - c_scale*c``, and add ``TINY_LINEAR_TERM_SLOPE*y``.

        Category 1 states the rule for ``c_scale``.
        """
        x = x - 10.0 * c
        # the condition below is the source's ``1/x^2 > _MAX_EXPABLE`` without the division, so that the condition is
        # also true at x = 0 and where x*x underflows to 0
        if x * x * MAX_EXP_ARGUMENT < 1.0:
            published_value = 0.0
        else:
            published_value = x / math.exp(1.0 / (x * x))
        return published_value + tiny_linear_term(x)

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (-1.0, 4.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    # a case with `atol=0.0` has an expected value so small that the default `atol`
    # would accept any value near 0, 0 among them
    test_cases = (
        FormulaTestCase.interval_bounds(params={}, expected=(-1.0, 4.0)),
        FormulaTestCase.value(params={}, x=0.5, c=0.125, expected=-0.12675998655454956),
        FormulaTestCase.value(params={}, x=0.01, c=0.0, expected=4.512985939662074e-279, atol=0.0),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class ModifiedScipy2026FunctionAps13FPresentation(FormulaPresentation, formula=ModifiedScipy2026FunctionAps13F):
    """This class declares what a reader sees of `ModifiedScipy2026FunctionAps13F`."""

    param_presentations = ()
    location_in_publication = "Collection “aps”, aps13_f"
    definitions = (
        (r"\tmp{u}", r"\x - 10 \c"),
        (
            r"\fn{g}(\x)",
            (
                r"\begin{cases} 0 & \text{if } 709.78 \, \x^2 < 1 \\ \frac{\x}{e^{1/\x^2}} & "
                r"\text{otherwise} \end{cases}"
            ),
        ),
    )
    expression = r"\fn{g}(\tmp{u}) + \tinylinearterm{\tmp{u}}"
    interval = "[-1, 4]"
    summary = (
        "A function so flat at its root that the function stays below $10^{-270}$ in magnitude on a band 0.08 wide "
        "around that root."
    )
    notes = (
        (
            r"$\fn{g}(\x)$ is 0 where $e^{1/\x^2}$ exceeds the largest float64 value, which is about "
            "$e^{709.78}$."
        ),
        (
            r"Within about 0.04 of the root, the published function, $\fn{g}(\tmp{u})$, underflows to 0 in "
            r"float64, so the function is $\tinylinearterm{\tmp{u}}$ alone there. Adding "
            r"$\tinylinearterm{\tmp{u}}$ changes what the test problem tests: with the published function, a "
            "solver may stop at any x-value within about 0.04 of the root."
        ),
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=10.0)
