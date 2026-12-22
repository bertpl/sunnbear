"""This module holds a formula of Alefeld, Potra, Shi (1995).

The formula comes from the row with the key ``12`` in the survey of published test problems.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe, ParamTable
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY


class AlefeldPotraShi1995Problem12(Formula):
    """This formula comes from Alefeld, Potra, Shi (1995).

    The survey writes the source's function as ``x^(1/n) - n^(1/n)``, with the parameters ``n = 2(1)6, 7(2)33``; the
    formula's interval is ``[1, 100]``.

    Driver problem 25.
    """

    number = (1, 1, 6, 3)
    name = "Problem 12"
    stable_id = "vvb0m9ew"
    param_names = ("n",)

    @staticmethod
    def parametrized_fun(x: float, c: float, n: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 100.0 * c
        return x ** (1 / n) - n ** (1 / n)

    def interval_bounds(self, n: float) -> tuple[float, float]:
        """Return the formula's interval."""
        return (1.0, 100.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the published parameter values."""
        return (
            ParamTable(
                names=("n",),
                rows=(
                    (2.0,),
                    (3.0,),
                    (4.0,),
                    (5.0,),
                    (6.0,),
                    (7.0,),
                    (9.0,),
                    (11.0,),
                    (13.0,),
                    (15.0,),
                    (17.0,),
                    (19.0,),
                    (21.0,),
                    (23.0,),
                    (25.0,),
                    (27.0,),
                    (29.0,),
                    (31.0,),
                    (33.0,),
                ),
                summary="The published parameter values.",
            ),
        )

    test_cases = (
        FormulaTestCase.value(params={"n": 2.0}, x=30.7, c=0.0, expected=4.126544508504932),
        FormulaTestCase.value(params={"n": 2.0}, x=30.7, c=0.2475, expected=1.0250486211569985),
        FormulaTestCase.value(params={"n": 3.0}, x=30.7, c=0.0, expected=1.6889647305566342),
        FormulaTestCase.value(params={"n": 4.0}, x=30.7, c=0.0, expected=0.9396679280333415),
        FormulaTestCase.value(params={"n": 5.0}, x=30.7, c=0.0, expected=0.603749650635323),
        FormulaTestCase.value(params={"n": 6.0}, x=30.7, c=0.0, expected=0.4215175951342829),
        FormulaTestCase.value(params={"n": 7.0}, x=30.7, c=0.0, expected=0.3105096400457152),
        FormulaTestCase.value(params={"n": 9.0}, x=30.7, c=0.0, expected=0.18645932581031444),
        FormulaTestCase.value(params={"n": 11.0}, x=30.7, c=0.0, expected=0.12161885656952544),
        FormulaTestCase.value(params={"n": 13.0}, x=30.7, c=0.0, expected=0.08323938212570105),
        FormulaTestCase.value(params={"n": 15.0}, x=30.7, c=0.0, expected=0.058582268411528776),
        FormulaTestCase.value(params={"n": 17.0}, x=30.7, c=0.0, expected=0.041795132398540685),
        FormulaTestCase.value(params={"n": 19.0}, x=30.7, c=0.0, expected=0.029862505562582648),
        FormulaTestCase.value(params={"n": 21.0}, x=30.7, c=0.0, expected=0.021094181804954037),
        FormulaTestCase.value(params={"n": 23.0}, x=30.7, c=0.0, expected=0.014479601689152816),
        FormulaTestCase.value(params={"n": 25.0}, x=30.7, c=0.0, expected=0.009382862924458743),
        FormulaTestCase.value(params={"n": 27.0}, x=30.7, c=0.0, expected=0.005386854214642424),
        FormulaTestCase.value(params={"n": 29.0}, x=30.7, c=0.0, expected=0.0022084021405079255),
        FormulaTestCase.value(params={"n": 31.0}, x=30.7, c=0.0, expected=-0.0003503871256924706),
        FormulaTestCase.value(params={"n": 33.0}, x=30.7, c=0.0, expected=-0.002431272114851467),
        FormulaTestCase.interval_bounds(params={"n": 2.0}, expected=(1.0, 100.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class AlefeldPotraShi1995Problem12Presentation(FormulaPresentation, formula=AlefeldPotraShi1995Problem12):
    """This class declares what a reader sees of `AlefeldPotraShi1995Problem12`."""

    param_presentations = (ParamPresentation("n", latex_symbol="n", meaning=r"The root lies at $\x = \param{n}$."),)
    location_in_publication = "Table I, problem 12"
    definitions = ((r"\tmp{u}", r"\x - 100 \c"),)
    expression = r"\tmp{u}^{\frac{1}{\param{n}}} - \param{n}^{\frac{1}{\param{n}}}"
    interval = "[1, 100]"
    summary = (
        r"An increasing, concave function with 1 simple root, flatter for larger $\param{n}$, down to a slope of "
        r"$10^{-3}$ at that root for $\param{n} = 33$."
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=100.0)
