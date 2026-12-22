"""This module holds a formula of Li et al. (2026).

The formula comes from the row with the key ``7.1`` in the survey of published test problems.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe, ParamTable
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY


class LiEtAl2026Section71(Formula):
    """This formula comes from Li et al. (2026).

    The survey writes the source's function as ``a3*theta^m + a2*theta^2 + a1*theta + a0``, with the parameters ``{a0,
    a1, a2, a3, m} = {1, -1, 1, -1, 3}`` and ``{1, -1, -3, 1, 3}``; the formula's interval is ``(0, a)`` with ``a = 2``;
    starting values drawn from ``U(0, 2)``.

    The formula's x is the source's ``theta``. Eq. (7.1), with ``m >= 3`` real and ``a0 > 0``. The article states the
    roots ``0.4608111`` and ``1`` "for the two cases"; with the printed coefficients, the first case has root ``1`` and
    the second ``0.4608111``. Table 2.
    """

    number = (1, 2, 20, 3)
    name = "Section 7.1"
    stable_id = "d2fh6wxy"
    param_names = ("a0", "a1", "a2", "a3", "m")

    @staticmethod
    def parametrized_fun(x: float, c: float, a0: float, a1: float, a2: float, a3: float, m: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return a3 * x**m + a2 * x**2 + a1 * x + a0

    def interval_bounds(self, a0: float, a1: float, a2: float, a3: float, m: float) -> tuple[float, float]:
        """Return the formula's interval."""
        return (0.0, 2.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the published parameter values."""
        return (
            ParamTable(
                names=("a0", "a1", "a2", "a3", "m"),
                rows=(
                    (
                        1.0,
                        -1.0,
                        1.0,
                        -1.0,
                        3.0,
                    ),
                    (
                        1.0,
                        -1.0,
                        -3.0,
                        1.0,
                        3.0,
                    ),
                ),
                summary="The published parameter values.",
            ),
        )

    test_cases = (
        FormulaTestCase.value(
            params={"a0": 1.0, "a1": -1.0, "a2": 1.0, "a3": -1.0, "m": 3.0}, x=0.6, c=0.0, expected=0.544
        ),
        FormulaTestCase.value(
            params={"a0": 1.0, "a1": -1.0, "a2": 1.0, "a3": -1.0, "m": 3.0}, x=0.6, c=0.5, expected=0.909
        ),
        FormulaTestCase.value(
            params={"a0": 1.0, "a1": -1.0, "a2": -3.0, "a3": 1.0, "m": 3.0}, x=0.6, c=0.0, expected=-0.4639999999999999
        ),
        FormulaTestCase.interval_bounds(
            params={"a0": 1.0, "a1": -1.0, "a2": 1.0, "a3": -1.0, "m": 3.0}, expected=(0.0, 2.0)
        ),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class LiEtAl2026Section71Presentation(FormulaPresentation, formula=LiEtAl2026Section71):
    """This class declares what a reader sees of `LiEtAl2026Section71`."""

    param_presentations = (
        ParamPresentation("a0", latex_symbol="a_0"),
        ParamPresentation("a1", latex_symbol="a_1"),
        ParamPresentation("a2", latex_symbol="a_2"),
        ParamPresentation("a3", latex_symbol="a_3"),
        ParamPresentation("m", latex_symbol="m"),
    )
    location_in_publication = "Section 7.1"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"\param{a3} \tmp{u}^{\param{m}} + \param{a2} \tmp{u}^2 + \param{a1} \tmp{u} + \param{a0}"
    interval = "[0, 2]"
    summary = (
        r"A cubic with 1 simple root on the interval for both parameter sets, at $\x = 1 + \c$ for $\param{a2} = "
        r"1$, where the cubic decreases everywhere."
    )
    notes = (r"$\tmp{u}$ is the source's variable $\theta$.",)
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
