"""This module holds formula f1.99.3.3.2, the modified version of the published formula f1.3.3.2.

A change of formula f1.3.3.2 may need a matching change of this module.
"""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class ModifiedRootsJl2026FunctionFunc9(Formula):
    """This formula is the modified version of formula f1.3.3.2, from Roots.jl (2026).

    The source prints 1 function more than once, on different intervals:

    - func9: ``tanh(x) - tan(x)``; the published interval is `[5, 12]` (`find_zeros`)
    - f7: ``tanh(x) - tan(x)``; the published interval is ``[4.0, 8.0]``

    func9: The source's 8 starting points are evenly spaced from `5.0` to `10.0`.

    f7: The source's starting point is `x0 = 7.6`.

    The formula holds only the test problem on ``[5, 12]``. The formula changes that interval to ``[5, 7.7]``: its upper
    bound moves left of the pole of ``tan(x)`` at ``5*pi/2``, near 7.85, so that the interval holds 1 root and no pole.

    ``c`` shifts x by the rule of category 1, with ``c_scale`` the rounded width of the new interval.

    The published test problem on ``[5, 12]`` does not satisfy the benchmark suite inclusion conditions, because the
    function's 2 roots and the 2 poles of ``tan(x)`` give 4 sign changes in the published interval, so that ``f(a)`` and
    ``f(b)`` have the same sign.

    The modification changes what the test problem tests: the source gives ``[5, 12]`` to ``find_zeros``, which finds
    every zero in an interval, and a solver on ``[5, 7.7]`` finds 1 of the 2 roots in ``[5, 12]``.
    """

    number = (1, 99, 3, 3, 2)
    name = "Function func9"
    stable_id = "isgoeuo2"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return math.tanh(x) - math.tan(x)

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (5.0, 7.7)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the modified function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=5.81, c=0.675, expected=3.22359613381936),
        FormulaTestCase.interval_bounds(params={}, expected=(5.0, 7.7)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class ModifiedRootsJl2026FunctionFunc9Presentation(FormulaPresentation, formula=ModifiedRootsJl2026FunctionFunc9):
    """This class declares what a reader sees of `ModifiedRootsJl2026FunctionFunc9`."""

    param_presentations = ()
    location_in_publication = "test_derivative_free.jl, func9; runbenchmarks.jl, f7"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"\tanh{\left(\tmp{u} \right)} - \tan{\left(\tmp{u} \right)}"
    interval = "[5, 7.7]"
    summary = (
        "A hyperbolic tangent minus a tangent, decreasing through 1 root, and steep toward the tangent's 2 poles, "
        "which lie on either side of the interval."
    )
    notes = (
        (
            "The interval ends at 7.7, not at the published 12, so that it holds 1 root and no pole: "
            r"7.7 lies left of the pole of $\tan(\tmp{u})$ at $5\pi/2$, and the published interval "
            "holds 2 roots and 2 poles, so that the function has the same sign at both published "
            "bounds."
        ),
        (
            "This changes what the test problem tests: the source finds every root in $[5, 12]$, and "
            "a solver on the modified interval finds only 1."
        ),
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
