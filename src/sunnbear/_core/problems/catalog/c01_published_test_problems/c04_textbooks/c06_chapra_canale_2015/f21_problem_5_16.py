"""This module holds a formula of Chapra, Canale (2015).

The formula comes from the row with the key ``Prob. 5.16`` in the survey of published test problems.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class ChapraCanale2015Problem516(Formula):
    """This formula comes from Chapra, Canale (2015).

    The survey writes the source's function as ``1 - Q^2/(g*Ac^3)*B``, with the parameters `Q = 20` m^3/s, `g = 9.81`
    m/s^2, `B = 3 + y`, `Ac = 3*y + y^2/2`; the formula's interval is ``[0.5, 2.5]``.

    Unknown ``y``, the critical depth (m); ``B`` is the width at the surface and ``Ac`` the cross-sectional area.
    Graphically, and by bisection and false position to ``es = 1%`` or at most 10 iterations.

    The formula's ``x`` is the source's depth ``y``.
    """

    number = (1, 4, 6, 21)
    name = "Problem 5.16"
    stable_id = "p3c4cm9w"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        surface_width = 3.0 + x
        area = 3.0 * x + x**2 / 2.0
        return 1.0 - 20.0**2 / (9.81 * area**3) * surface_width

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (0.5, 2.5)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=1.1, c=0.0, expected=-1.8074480329135572),
        FormulaTestCase.value(params={}, x=1.1, c=0.5, expected=-17.910278020703927),
        FormulaTestCase.interval_bounds(params={}, expected=(0.5, 2.5)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class ChapraCanale2015Problem516Presentation(FormulaPresentation, formula=ChapraCanale2015Problem516):
    """This class declares what a reader sees of `ChapraCanale2015Problem516`."""

    param_presentations = ()
    location_in_publication = "Prob. 5.16"
    definitions = (
        (r"\tmp{u}", r"\x - \c"),
        (r"\tmp{B}", r"3 + \tmp{u}"),
        (r"\tmp{A_c}", r"3 \tmp{u} + \frac{\tmp{u}^2}{2}"),
    )
    expression = r"1 - \frac{20^2}{9.81 \tmp{A_c}^3} \tmp{B}"
    interval = "[0.5, 2.5]"
    summary = (
        "The critical-flow condition of a trapezoidal channel in terms of the depth, with 1 simple root and a pole "
        "below the lower bound that makes the function steep near that bound."
    )
    notes = (r"$\tmp{u}$ is the source's variable $y$, the depth of the water in the channel, in m.",)
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
