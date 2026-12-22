"""This module holds a formula of Oliveira, Takahashi (2021).

The formula comes from the row with the key ``2.10`` in the survey of published test problems.
"""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsSinePhase


class OliveiraTakahashi2021IllBehavedFunction10(Formula):
    """This formula comes from Oliveira, Takahashi (2021).

    The survey writes the source's function as ``(x > -1)*(1 + sin(1/(x + 1))) - 1``; the formula's interval is ``[-1,
    1]``.

    The authors' MATLAB code and sunnbear's test transcription in `tests/solvers/paper_problems/oliveira_takahashi.py`
    write the same function as `sin(1/(x + 1))` for `x > -1` and `-1` elsewhere. At `x = -1`, where the printed product
    holds `sin(1/0)`, they return `-1`, and so does the formula, which evaluates `sin(1/(x + 1))` only for `x > -1`.

    The formula subtracts ``c`` from the argument of its sine. The phase moves every root, and the roots still
    accumulate at ``x = -1``.

    c-range calibration rejects a shift along x: the roots accumulate at the interval's lower bound, ``x = -1``, so a
    shift by a negative ``c`` moves that bound into the part of the function that oscillates, where the sign of ``f(a)``
    flips ever faster as ``c`` approaches 0.
    """

    number = (1, 1, 11, 21)
    name = "Ill-behaved function 10"
    stable_id = "nrt2fybm"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function, with ``c`` subtracted from the argument of its sine."""
        return ((1 + math.sin(1 / (x + 1) - c)) if (x) > (-1) else 0.0) - 1

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (-1.0, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=-0.4, c=0.0, expected=0.9954079577517649),
        FormulaTestCase.value(params={}, x=-0.4, c=0.5, expected=0.9194449792537551),
        FormulaTestCase.value(params={}, x=-0.9, c=-1.0, expected=-0.9999902065507035),
        FormulaTestCase.value(params={}, x=-1.0, c=0.3, expected=-1.0),
        FormulaTestCase.interval_bounds(params={}, expected=(-1.0, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class OliveiraTakahashi2021IllBehavedFunction10Presentation(
    FormulaPresentation, formula=OliveiraTakahashi2021IllBehavedFunction10
):
    """This class declares what a reader sees of `OliveiraTakahashi2021IllBehavedFunction10`."""

    param_presentations = ()
    location_in_publication = "Table 1, ill-behaved function 10"
    expression = (
        r"\begin{cases} 1 + \sin{\left(\frac{1}{\x + 1} - \c \right)} & \text{for}\: \x > -1 "
        r"\\0 & \text{otherwise} \end{cases} - 1"
    )
    interval = "[-1, 1]"
    summary = (
        r"A sine that oscillates ever faster toward $\x = -1$, with roots that accumulate at that point, "
        r'referred to in the source as "Warsaw".'
    )
    effect_of_c = ShiftsSinePhase()
