"""This module holds a formula of Gorgey et al. (2025).

The formula comes from the row with the key ``Equation 1`` in the survey of published test problems.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe, ParamTable
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY


class GorgeyEtAl2025Equation1(Formula):
    """This formula comes from Gorgey et al. (2025).

    The survey writes the source's function as ``(x + 2)*(x + 1)*(x - 3)^3``; the formula's intervals are `[-2.5, 3]`;
    `[2, 3.5]` (Figure 1's caption and the text below Table 2).

    Roots `-2`, `-1` and `3`; the text names `3` as the root found.
    """

    number = (1, 1, 12, 1)
    name = "Equation 1"
    stable_id = "sibvi977"
    param_names = ("a", "b", "c_scale")

    @staticmethod
    def parametrized_fun(x: float, c: float, a: float, b: float, c_scale: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - c_scale * c
        return (x + 2) * (x + 1) * (x - 3) ** 3

    def interval_bounds(self, a: float, b: float, c_scale: float) -> tuple[float, float]:
        """Return the interval of the tuple, its parameters ``a`` and ``b``."""
        return (a, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the published parameter values."""
        return (
            ParamTable(
                names=("a", "b", "c_scale"),
                rows=((-2.5, 3.0, 10.0), (2.0, 3.5, 1.0)),
                summary="The published intervals.",
            ),
        )

    test_cases = (
        FormulaTestCase.value(
            params={"a": -2.5, "b": 3.0, "c_scale": 10.0}, x=-0.85, c=0.0, expected=-9.843992812500002
        ),
        FormulaTestCase.value(
            params={"a": -2.5, "b": 3.0, "c_scale": 10.0}, x=-0.85, c=0.1375, expected=-39.316739150390646
        ),
        FormulaTestCase.value(params={"a": 2.0, "b": 3.5, "c_scale": 1.0}, x=2.45, c=0.0, expected=-2.554272187499998),
        FormulaTestCase.interval_bounds(params={"a": -2.5, "b": 3.0, "c_scale": 10.0}, expected=(-2.5, 3.0)),
        FormulaTestCase.interval_bounds(params={"a": 2.0, "b": 3.5, "c_scale": 1.0}, expected=(2.0, 3.5)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class GorgeyEtAl2025Equation1Presentation(FormulaPresentation, formula=GorgeyEtAl2025Equation1):
    """This class declares what a reader sees of `GorgeyEtAl2025Equation1`."""

    param_presentations = (
        ParamPresentation("a", latex_symbol="a"),
        ParamPresentation("b", latex_symbol="b"),
        ParamPresentation("c_scale", latex_symbol="s"),
    )
    location_in_publication = "Equation 1"
    definitions = ((r"\tmp{u}", r"\x - \param{c_scale} \c"),)
    expression = r"\left(\tmp{u} + 2\right) \left(\tmp{u} + 1\right) \left(\tmp{u} - 3\right)^{3}"
    interval = r"[\param{a}, \param{b}]"
    summary = (
        "A quintic with 2 simple roots and, above them, a triple root, which is the only root on the narrow interval."
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=lambda c_scale: c_scale)
