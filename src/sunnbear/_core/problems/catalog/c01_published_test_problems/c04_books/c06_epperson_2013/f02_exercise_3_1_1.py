"""This module holds a formula of Epperson (2013).

The formula comes from the rows with the keys ``3.1-1, 3.1-3(a), 3.1-10; 3.2-2, 3.2-5(h); 3.3-3(h); 3.8-1, 3.8-2`` and
``3.1-2(c)`` in the survey of published test problems.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe, ParamTable
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY


class Epperson2013Exercise311(Formula):
    """This formula comes from Epperson (2013).

    The source prints 2 functions that differ only in the values of some constants; with those constants replaced by
    parameters, the 2 functions become 1 function, ``x^3 - k``:

    - 3.1-1, 3.1-3(a), 3.1-10; 3.2-2, 3.2-5(h); 3.3-3(h); 3.8-1, 3.8-2, with ``k = 2``: ``x^3 - 2``; the formula's
      interval is ``[0, 2]``
    - 3.1-2(c), with ``k = 3``: ``x^3 - 3``; the formula's interval is ``[0, 3]``

    3.1-1, 3.1-3(a), 3.1-10; 3.2-2, 3.2-5(h); 3.3-3(h); 3.8-1, 3.8-2: Bisection (3.1-1, 3.1-3) and regula falsi (3.1-10)
    on `[0, 2]`; Newton from `x0 = 1` (3.2-5, 3.3-3); secant from `x0 = 0, x1 = 1` and from `x0 = 1, x1 = 0` (3.8-1,
    3.8-2). 3.2-2 asks what its root computes.

    3.1-2(c): 3.1-2 asks for the root to an accuracy of 0.1 by bisection, by hand.
    """

    number = (1, 4, 6, 2)
    name = "Exercise 3.1-1"
    stable_id = "zr3atvyq"
    param_names = ("k", "a", "b", "c_scale")

    @staticmethod
    def parametrized_fun(x: float, c: float, k: float, a: float, b: float, c_scale: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - c_scale * c
        return x**3 - k

    def interval_bounds(self, k: float, a: float, b: float, c_scale: float) -> tuple[float, float]:
        """Return the interval of the tuple, its parameters ``a`` and ``b``."""
        return (a, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the published parameter values."""
        return (
            ParamTable(
                names=("k", "a", "b", "c_scale"),
                rows=((2.0, 0.0, 2.0, 1.0), (3.0, 0.0, 3.0, 1.0)),
                summary="The published parameter values and intervals.",
            ),
        )

    test_cases = (
        FormulaTestCase.value(params={"k": 2.0, "a": 0.0, "b": 2.0, "c_scale": 1.0}, x=0.6, c=0.0, expected=-1.784),
        FormulaTestCase.value(params={"k": 2.0, "a": 0.0, "b": 2.0, "c_scale": 1.0}, x=0.6, c=0.5, expected=-1.999),
        FormulaTestCase.value(params={"k": 3.0, "a": 0.0, "b": 3.0, "c_scale": 1.0}, x=0.9, c=0.0, expected=-2.271),
        FormulaTestCase.interval_bounds(params={"k": 2.0, "a": 0.0, "b": 2.0, "c_scale": 1.0}, expected=(0.0, 2.0)),
        FormulaTestCase.interval_bounds(params={"k": 3.0, "a": 0.0, "b": 3.0, "c_scale": 1.0}, expected=(0.0, 3.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Epperson2013Exercise311Presentation(FormulaPresentation, formula=Epperson2013Exercise311):
    """This class declares what a reader sees of `Epperson2013Exercise311`."""

    param_presentations = (
        ParamPresentation("k", latex_symbol="k"),
        ParamPresentation("a", latex_symbol="a"),
        ParamPresentation("b", latex_symbol="b"),
        ParamPresentation("c_scale", latex_symbol="s"),
    )
    location_in_publication = "Exercises 3.1-1, 3.1-3(a), 3.1-10, 3.2-2, 3.2-5(h), 3.3-3(h), 3.8-1, 3.8-2, 3.1-2(c)"
    definitions = ((r"\tmp{u}", r"\x - \param{c_scale} \c"),)
    expression = r"\tmp{u}^{3} - \param{k}"
    interval = r"[\param{a}, \param{b}]"
    summary = r"A cubic with 1 simple root and an inflection point at $\x = \param{c_scale} \c$, where the slope is 0."
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=lambda c_scale: c_scale)
