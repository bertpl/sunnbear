"""This module holds a formula of Oliveira, Takahashi (2021).

The formula comes from the row with the key ``1.9`` in the survey of published test problems.
"""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class OliveiraTakahashi2021WellBehavedFunction9(Formula):
    """This formula comes from Oliveira, Takahashi (2021).

    The survey writes the source's function as ``1/10^3 + sum(sin(pi*i^3*x/2)/(pi*i^3), i = 1..10)``; the formula's
    interval is ``[-1, 1]``.

    The article prints the divisor as `/pi i^3`, without parentheses; the formula divides by `pi*i^3`, as the authors'
    MATLAB code and sunnbear's test transcription in `tests/solvers/paper_problems/oliveira_takahashi.py` do.
    """

    number = (1, 1, 11, 8)
    name = "Well-behaved function 9"
    stable_id = "hut03o9h"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return 1 / 10**3 + (
            (math.sin(math.pi * (1) ** 3 * x / 2) / (math.pi * (1) ** 3))
            + (math.sin(math.pi * (2) ** 3 * x / 2) / (math.pi * (2) ** 3))
            + (math.sin(math.pi * (3) ** 3 * x / 2) / (math.pi * (3) ** 3))
            + (math.sin(math.pi * (4) ** 3 * x / 2) / (math.pi * (4) ** 3))
            + (math.sin(math.pi * (5) ** 3 * x / 2) / (math.pi * (5) ** 3))
            + (math.sin(math.pi * (6) ** 3 * x / 2) / (math.pi * (6) ** 3))
            + (math.sin(math.pi * (7) ** 3 * x / 2) / (math.pi * (7) ** 3))
            + (math.sin(math.pi * (8) ** 3 * x / 2) / (math.pi * (8) ** 3))
            + (math.sin(math.pi * (9) ** 3 * x / 2) / (math.pi * (9) ** 3))
            + (math.sin(math.pi * (10) ** 3 * x / 2) / (math.pi * (10) ** 3))
        )

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (-1.0, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=-0.4, c=0.0, expected=-0.14031870036510996),
        FormulaTestCase.value(params={}, x=-0.4, c=0.5, expected=-0.28624612512652314),
        FormulaTestCase.interval_bounds(params={}, expected=(-1.0, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class OliveiraTakahashi2021WellBehavedFunction9Presentation(
    FormulaPresentation, formula=OliveiraTakahashi2021WellBehavedFunction9
):
    """This class declares what a reader sees of `OliveiraTakahashi2021WellBehavedFunction9`."""

    param_presentations = ()
    location_in_publication = "Table 1, well-behaved function 9"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = (
        r"\frac{1}{10^{3}} + \sum_{i=1}^{10} \frac{\sin{\left(\frac{\pi i^{3} \tmp{u}}{2} " r"\right)}}{\pi i^{3}}"
    )
    interval = "[-1, 1]"
    summary = (
        r"A sum of 10 sines of rapidly rising frequency, with about 500 local extrema but only 1 simple root, near "
        r'$\x = \c$, referred to in the source as "Weierstrass".'
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
