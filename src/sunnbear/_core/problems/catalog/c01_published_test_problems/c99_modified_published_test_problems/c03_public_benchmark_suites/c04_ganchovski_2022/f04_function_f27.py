"""This module holds formula f1.99.3.4.4, the modified version of the published formula f1.3.4.4.

A change of formula f1.3.4.4 may need a matching change of this module.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class ModifiedGanchovski2022FunctionF27(Formula):
    """This formula is the modified version of formula f1.3.4.4, from Ganchovski (2022).

    The source's function is ``(81 - p(x)*(108 - p(x)*(54 - p(x)*(12 - p(x)))))*sign(p(x) - 3)``, where ``p(x) = x +
    1.11111``; the published interval is ``[1, 3]``.

    The source prints ``p(x) = x + 1.11``, a misprint: the function values shown in its plot at ``x = 1`` and ``x = 3``
    follow from ``1.11111``, not from ``1.11``.

    The formula computes the published function, which equals ``(p - 3)**4 * sign(p - 3)``, in the equivalent form
    ``(x - 1.88889)**3 * abs(x - 1.88889)``, on the published interval, and ``c`` shifts x by the rule of category 1,
    with ``c_scale`` the rounded width of the published interval.

    The equivalent form writes the root ``3 - 1.11111`` as the decimal ``1.88889``; float64 rounds ``3 - 1.11111`` and
    ``1.88889`` to the same value, so both forms are 0 at ``x = 1.88889``.

    The published test problem does not satisfy the benchmark suite inclusion conditions, because the conditions require
    bisection to spend a fixed number of evaluations, and bisection stops early where a midpoint lands on an exact 0 of
    f.

    Near the root, the terms of the published form cancel, so that f is exactly 0 at many x-values within about 5e-4 of
    the root; ``(x - 1.88889)**3 * abs(x - 1.88889)`` has no terms that cancel.
    """

    number = (1, 99, 3, 4, 4)
    name = "Function f27"
    stable_id = "wvivu2hw"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``y = x - c_scale*c``, as ``(y - 1.88889)**3 * abs(y - 1.88889)``.

        Category 1 states the rule for ``c_scale``.
        """
        x = x - 1.0 * c
        return (x - 1.88889) ** 3 * abs(x - 1.88889)

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (1.0, 3.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the modified function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.interval_bounds(params={}, expected=(1.0, 3.0)),
        FormulaTestCase.value(params={}, x=1.6, c=0.5, expected=-0.38731632624146395),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class ModifiedGanchovski2022FunctionF27Presentation(FormulaPresentation, formula=ModifiedGanchovski2022FunctionF27):
    """This class declares what a reader sees of `ModifiedGanchovski2022FunctionF27`."""

    param_presentations = ()
    location_in_publication = "f27"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"\left(\tmp{u} - 1.88889\right)^{3} \left|\tmp{u} - 1.88889\right|"
    interval = "[1, 3]"
    summary = (
        "A function that changes sign at a root of multiplicity 4 and is still only about $10^{-4}$ in magnitude at"
        " 0.1 from that root."
    )
    notes = (
        (
            "The expression equals the published function, $$(81 - p(108 - p(54 - p(12 - p)))) "
            r"\operatorname{sgn}(p - 3), \quad p = \tmp{u} + 1.11111,$$ without the cancellation that "
            "makes the published function exactly 0 at many x-values next to the root."
        ),
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
