"""This module holds a formula of Ganchovski et al. (2026).

The formula comes from the rows with the keys ``f47`` and ``f48`` in the survey of published test problems.
"""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe, ParamTable
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY


class GanchovskiEtAl2026FunctionF47(Formula):
    """This formula comes from Ganchovski et al. (2026).

    The source prints 2 functions that differ only in the values of some constants; with those constants replaced by
    parameters, the 2 functions become 1 function, ``1/sqrt(x) - 2*log(5*10^k*sqrt(x)) + 0.8``:

    - f47, with ``k = 3``: ``1/sqrt(x) - 2*log(5*10^3*sqrt(x)) + 0.8``; the formula's interval is ``[0.0005, 0.5]``
    - f48, with ``k = 7``: ``1/sqrt(x) - 2*log(5*10^7*sqrt(x)) + 0.8``; the formula's interval is ``[0.0005, 0.5]``
    """

    number = (1, 1, 13, 18)
    name = "Function f47"
    stable_id = "w19cq01b"
    param_names = ("k",)

    @staticmethod
    def parametrized_fun(x: float, c: float, k: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return 1 / math.sqrt(x) - 2 * math.log(5 * 10**k * math.sqrt(x)) + 0.8

    def interval_bounds(self, k: float) -> tuple[float, float]:
        """Return the formula's interval."""
        return (0.0005, 0.5)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the published parameter values."""
        return (ParamTable(names=("k",), rows=((3.0,), (7.0,)), summary="The published parameter values."),)

    test_cases = (
        FormulaTestCase.value(params={"k": 3.0}, x=0.15035, c=0.0, expected=-11.760615174862355),
        FormulaTestCase.value(params={"k": 3.0}, x=0.15035, c=0.12475, expected=-6.319223455335856),
        FormulaTestCase.value(params={"k": 7.0}, x=0.15035, c=0.0, expected=-30.181295918814723),
        FormulaTestCase.interval_bounds(params={"k": 3.0}, expected=(0.0005, 0.5)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class GanchovskiEtAl2026FunctionF47Presentation(FormulaPresentation, formula=GanchovskiEtAl2026FunctionF47):
    """This class declares what a reader sees of `GanchovskiEtAl2026FunctionF47`."""

    param_presentations = (ParamPresentation("k", latex_symbol="k"),)
    location_in_publication = "Table 2, f47 and f48"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"\frac{1}{\sqrt{\tmp{u}}} - 2 \ln{\left(5 \cdot 10^{\param{k}} \sqrt{\tmp{u}} \right)} + " r"0.8"
    interval = "[0.0005, 0.5]"
    summary = (
        r"A decreasing function, unbounded toward $\x = \c$ just below the lower bound, with its 1 root 0.008"
        r" above $\x = \c$, or 0.0013 for $\param{k} = 7$."
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
