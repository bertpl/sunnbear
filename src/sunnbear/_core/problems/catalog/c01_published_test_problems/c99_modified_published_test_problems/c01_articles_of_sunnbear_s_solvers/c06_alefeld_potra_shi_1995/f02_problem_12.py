"""This module holds formula f1.99.1.6.2, the modified version of the published formula f1.1.6.2.

A change of formula f1.1.6.2 may need a matching change of this module.
"""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe, ParamTable
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY


class ModifiedAlefeldPotraShi1995Problem12(Formula):
    """This formula is the modified version of formula f1.1.6.2, from Alefeld, Potra, Shi (1995).

    The source's function is ``x^(1/n) - n^(1/n)``, with the parameters ``n = 2(1)6, 7(2)33``, ``n`` from 2 to 6 in
    steps of 1 and from 7 to 33 in steps of 2; the published interval is ``[1, 100]``.

    Driver problem 25.

    The formula computes the published function in the equivalent form ``n**(1/n) * expm1(log(x/n)/n)``, on the
    published interval; ``c`` shifts x by the rule of category 1, with ``c_scale`` the rounded width of the published
    interval.

    Some of the published test problems do not satisfy the benchmark suite inclusion conditions, because the conditions
    require bisection to spend a fixed number of evaluations, and bisection stops early where a midpoint lands on an
    exact 0 of f.

    Near the root, ``x = n``, the 2 terms of the published form cancel, so that f is exactly 0 at many x-values within
    about 1e-13 of the root. ``expm1(log(x/n)/n)`` computes ``(x/n)**(1/n) - 1`` without the subtraction.

    Whether bisection lands on an x-value where f is exactly 0 depends on ``n`` and on the sampled values of ``c``, so
    the values of ``n`` that the validation stage rejects can change with the sampled values; the formula therefore
    holds every published value of ``n``.
    """

    number = (1, 99, 1, 6, 2)
    name = "Problem 12"
    stable_id = "cv0710nn"
    param_names = ("n",)

    @staticmethod
    def parametrized_fun(x: float, c: float, n: float) -> float:
        """Evaluate the published function at ``y = x - c_scale*c``, as ``n**(1/n) * expm1(log(y/n)/n)``.

        Category 1 states the rule for ``c_scale``.
        """
        x = x - 100.0 * c
        return n ** (1 / n) * math.expm1(math.log(x / n) / n)

    def interval_bounds(self, n: float) -> tuple[float, float]:
        """Return the formula's interval."""
        return (1.0, 100.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the parameter values of the modified test problems."""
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
        FormulaTestCase.interval_bounds(params={"n": 27.0}, expected=(1.0, 100.0)),
        FormulaTestCase.value(params={"n": 27.0}, x=30.7, c=0.2475, expected=-0.061549203181192384),
        FormulaTestCase.interval_bounds(params={"n": 31.0}, expected=(1.0, 100.0)),
        FormulaTestCase.value(params={"n": 31.0}, x=30.7, c=0.2475, expected=-0.05792643762161267),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class ModifiedAlefeldPotraShi1995Problem12Presentation(
    FormulaPresentation, formula=ModifiedAlefeldPotraShi1995Problem12
):
    """This class declares what a reader sees of `ModifiedAlefeldPotraShi1995Problem12`."""

    param_presentations = (ParamPresentation("n", latex_symbol="n", meaning=r"The root lies at $\x = \param{n}$."),)
    location_in_publication = "Table I, problem 12"
    definitions = ((r"\tmp{u}", r"\x - 100 \c"),)
    expression = (
        r"\param{n}^{1/\param{n}} " r"\operatorname{expm1}\left(\frac{\ln(\tmp{u}/\param{n})}{\param{n}}\right)"
    )
    interval = "[1, 100]"
    summary = (
        r"An increasing, concave function with 1 simple root, at which the function is flatter for larger "
        r"$\param{n}$."
    )
    notes = (
        (
            r"The expression equals the published function, $$\tmp{u}^{\frac{1}{\param{n}}} - "
            r"\param{n}^{\frac{1}{\param{n}}},$$ without the cancellation that makes the published "
            "function exactly 0 at many x-values next to the root."
        ),
        r"$\operatorname{expm1}(z)$ is $e^z - 1$, computed without cancellation for a small $z$.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=100.0)
