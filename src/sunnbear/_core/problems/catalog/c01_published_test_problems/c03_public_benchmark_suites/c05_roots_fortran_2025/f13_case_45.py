"""This module holds a formula of roots-fortran (2025).

The formula comes from the row with the key ``45`` in the survey of published test problems.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe, ParamTable
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY


class RootsFortran2025Case45(Formula):
    """This formula comes from roots-fortran (2025).

    The survey writes the source's function as ``(n*x - 1.0)/((n - 1.0)*x)``, with the parameters ``n = 20, 30``; the
    formula's interval is ``[0.01, 1]``.

    the comment calls it case 11 from "Algorithm 748: Enclosing Zeros of Continuous Functions", with n = 20;
    Alefeld–Potra–Shi (1995) give that function at n = 2, 5, 15 and 20, so n = 30 is roots-fortran's own
    """

    number = (1, 3, 5, 13)
    name = "Case 45"
    stable_id = "s1ommp36"
    param_names = ("n",)

    @staticmethod
    def parametrized_fun(x: float, c: float, n: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return (n * x - 1.0) / ((n - 1.0) * x)

    def interval_bounds(self, n: float) -> tuple[float, float]:
        """Return the formula's interval."""
        return (0.01, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the published parameter values."""
        return (ParamTable(names=("n",), rows=((20.0,), (30.0,)), summary="The published parameter values."),)

    test_cases = (
        FormulaTestCase.value(params={"n": 20.0}, x=0.307, c=0.0, expected=0.8811932110406309),
        FormulaTestCase.value(params={"n": 20.0}, x=0.307, c=0.2475, expected=0.16806722689075626),
        FormulaTestCase.value(params={"n": 30.0}, x=0.307, c=0.0, expected=0.9221610693024823),
        FormulaTestCase.interval_bounds(params={"n": 20.0}, expected=(0.01, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class RootsFortran2025Case45Presentation(FormulaPresentation, formula=RootsFortran2025Case45):
    """This class declares what a reader sees of `RootsFortran2025Case45`."""

    param_presentations = (ParamPresentation("n", latex_symbol="n"),)
    location_in_publication = "root_tests.f90, case 45"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"\frac{\param{n} \tmp{u} - 1}{\left(\param{n} - 1\right) \tmp{u}}"
    interval = "[0.01, 1]"
    summary = (
        r"A hyperbola with 1 root close to the lower bound, steep there because of a pole $1/\param{n}$ below that "
        r"root, and nearly flat over the upper half."
    )
    notes = (
        (
            "The source takes this function from problem 11 of G. E. Alefeld, F. A. Potra and Yixun Shi, "
            '"Algorithm 748: Enclosing Zeros of Continuous Functions", ACM Transactions on Mathematical Software '
            r"21(3), 327–344 (1995), https://doi.org/10.1145/210089.210111. The article gives the function at "
            r"$\param{n} = 20$ among other values; the value $\param{n} = 30$ is the source's own choice."
        ),
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
