"""This module holds a formula of SciPy (2026).

The formula comes from the row with the key ``aps14_f`` in the survey of published test problems.
"""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe, ParamTable
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY


class Scipy2026FunctionAps14F(Formula):
    """This formula comes from SciPy (2026).

    The survey writes the source's function as ``n/20.0*(x/1.5 + sin(x) - 1)`` (x > 0); ``-n/20.0`` (x <= 0), with the
    parameters ``n = 1, 2, ..., 40``; the formula's interval is ``[-1000, pi/2]``.

    IDs aps.14.00–aps.14.39; smoothness 0; the interval starts at -1000, where Alefeld–Potra–Shi (1995), Table I, and
    their driver start it at -10^4; for x <= 0 the code returns ``-n/20.0``, not the 0 of the docstring; derivatives
    given
    """

    number = (1, 3, 8, 7)
    name = "Function aps14_f"
    stable_id = "uky7gk37"
    param_names = ("n",)

    @staticmethod
    def parametrized_fun(x: float, c: float, n: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1000.0 * c
        if x > 0.0:
            return n / 20.0 * (x / 1.5 + math.sin(x) - 1)
        else:
            return -n / 20.0

    def interval_bounds(self, n: float) -> tuple[float, float]:
        """Return the formula's interval."""
        return (-1000.0, 1.5707963267948966)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the published parameter values."""
        return (
            ParamTable(
                names=("n",),
                rows=(
                    (1.0,),
                    (2.0,),
                    (3.0,),
                    (4.0,),
                    (5.0,),
                    (6.0,),
                    (7.0,),
                    (8.0,),
                    (9.0,),
                    (10.0,),
                    (11.0,),
                    (12.0,),
                    (13.0,),
                    (14.0,),
                    (15.0,),
                    (16.0,),
                    (17.0,),
                    (18.0,),
                    (19.0,),
                    (20.0,),
                    (21.0,),
                    (22.0,),
                    (23.0,),
                    (24.0,),
                    (25.0,),
                    (26.0,),
                    (27.0,),
                    (28.0,),
                    (29.0,),
                    (30.0,),
                    (31.0,),
                    (32.0,),
                    (33.0,),
                    (34.0,),
                    (35.0,),
                    (36.0,),
                    (37.0,),
                    (38.0,),
                    (39.0,),
                    (40.0,),
                ),
                summary="The published parameter values.",
            ),
        )

    test_cases = (
        FormulaTestCase.value(params={"n": 1.0}, x=-699.529, c=0.0, expected=-0.05),
        FormulaTestCase.value(params={"n": 1.0}, x=-699.529, c=0.25, expected=-0.05),
        FormulaTestCase.value(params={"n": 2.0}, x=-699.529, c=0.0, expected=-0.1),
        FormulaTestCase.value(params={"n": 3.0}, x=-699.529, c=0.0, expected=-0.15),
        FormulaTestCase.value(params={"n": 4.0}, x=-699.529, c=0.0, expected=-0.2),
        FormulaTestCase.value(params={"n": 5.0}, x=-699.529, c=0.0, expected=-0.25),
        FormulaTestCase.value(params={"n": 6.0}, x=-699.529, c=0.0, expected=-0.3),
        FormulaTestCase.value(params={"n": 7.0}, x=-699.529, c=0.0, expected=-0.35),
        FormulaTestCase.value(params={"n": 8.0}, x=-699.529, c=0.0, expected=-0.4),
        FormulaTestCase.value(params={"n": 9.0}, x=-699.529, c=0.0, expected=-0.45),
        FormulaTestCase.value(params={"n": 10.0}, x=-699.529, c=0.0, expected=-0.5),
        FormulaTestCase.value(params={"n": 11.0}, x=-699.529, c=0.0, expected=-0.55),
        FormulaTestCase.value(params={"n": 12.0}, x=-699.529, c=0.0, expected=-0.6),
        FormulaTestCase.value(params={"n": 13.0}, x=-699.529, c=0.0, expected=-0.65),
        FormulaTestCase.value(params={"n": 14.0}, x=-699.529, c=0.0, expected=-0.7),
        FormulaTestCase.value(params={"n": 15.0}, x=-699.529, c=0.0, expected=-0.75),
        FormulaTestCase.value(params={"n": 16.0}, x=-699.529, c=0.0, expected=-0.8),
        FormulaTestCase.value(params={"n": 17.0}, x=-699.529, c=0.0, expected=-0.85),
        FormulaTestCase.value(params={"n": 18.0}, x=-699.529, c=0.0, expected=-0.9),
        FormulaTestCase.value(params={"n": 19.0}, x=-699.529, c=0.0, expected=-0.95),
        FormulaTestCase.value(params={"n": 20.0}, x=-699.529, c=0.0, expected=-1.0),
        FormulaTestCase.value(params={"n": 21.0}, x=-699.529, c=0.0, expected=-1.05),
        FormulaTestCase.value(params={"n": 22.0}, x=-699.529, c=0.0, expected=-1.1),
        FormulaTestCase.value(params={"n": 23.0}, x=-699.529, c=0.0, expected=-1.15),
        FormulaTestCase.value(params={"n": 24.0}, x=-699.529, c=0.0, expected=-1.2),
        FormulaTestCase.value(params={"n": 25.0}, x=-699.529, c=0.0, expected=-1.25),
        FormulaTestCase.value(params={"n": 26.0}, x=-699.529, c=0.0, expected=-1.3),
        FormulaTestCase.value(params={"n": 27.0}, x=-699.529, c=0.0, expected=-1.35),
        FormulaTestCase.value(params={"n": 28.0}, x=-699.529, c=0.0, expected=-1.4),
        FormulaTestCase.value(params={"n": 29.0}, x=-699.529, c=0.0, expected=-1.45),
        FormulaTestCase.value(params={"n": 30.0}, x=-699.529, c=0.0, expected=-1.5),
        FormulaTestCase.value(params={"n": 31.0}, x=-699.529, c=0.0, expected=-1.55),
        FormulaTestCase.value(params={"n": 32.0}, x=-699.529, c=0.0, expected=-1.6),
        FormulaTestCase.value(params={"n": 33.0}, x=-699.529, c=0.0, expected=-1.65),
        FormulaTestCase.value(params={"n": 34.0}, x=-699.529, c=0.0, expected=-1.7),
        FormulaTestCase.value(params={"n": 35.0}, x=-699.529, c=0.0, expected=-1.75),
        FormulaTestCase.value(params={"n": 36.0}, x=-699.529, c=0.0, expected=-1.8),
        FormulaTestCase.value(params={"n": 37.0}, x=-699.529, c=0.0, expected=-1.85),
        FormulaTestCase.value(params={"n": 38.0}, x=-699.529, c=0.0, expected=-1.9),
        FormulaTestCase.value(params={"n": 39.0}, x=-699.529, c=0.0, expected=-1.95),
        FormulaTestCase.value(params={"n": 40.0}, x=-699.529, c=0.0, expected=-2.0),
        FormulaTestCase.value(params={"n": 1.0}, x=1.0, c=0.0, expected=0.025406882573728157),
        FormulaTestCase.interval_bounds(params={"n": 1.0}, expected=(-1000.0, 1.5707963267948966)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Scipy2026FunctionAps14FPresentation(FormulaPresentation, formula=Scipy2026FunctionAps14F):
    """This class declares what a reader sees of `Scipy2026FunctionAps14F`."""

    param_presentations = (ParamPresentation("n", latex_symbol="n"),)
    location_in_publication = "Collection “aps”, aps14_f"
    definitions = ((r"\tmp{u}", r"\x - 1000 \c"),)
    expression = (
        r"\begin{cases} "
        r"\frac{\param{n}}{20} \left(\frac{\tmp{u}}{1.5} + \sin(\tmp{u}) - 1\right) & \text{if } \tmp{u} > 0 \\ "
        r"-\frac{\param{n}}{20} & \text{otherwise} "
        r"\end{cases}"
    )
    interval = r"\left[-1000, \frac{\pi}{2}\right]"
    summary = (
        r"A continuous function, constant up to a kink at $\x = 1000 \c$, then oscillating around a rising line, "
        r"with 1 simple root 0.62 above the kink."
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1000.0)
