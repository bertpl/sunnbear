"""This formula is the cosine minus a level, ``cos(0.5*pi*x*exp(-c)) - cos(0.5*pi*d)``, with its root at ``x = d``."""

import math

from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamConditionsEnum,
    ParamNotation,
    ParamProductGrid,
    ParamRecipe,
    ParamTupleValidity,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ScalesX


class CosineParamConditions(ParamConditionsEnum):
    """`CosineParamConditions` holds the conditions on the parameters of `Cosine`."""

    D_IS_IN_RANGE = r"$0 < \param{d} \le 1$"


class Cosine(Formula):
    """`Cosine` is ``cos(0.5*pi*x*exp(-c)) - cos(0.5*pi*d)`` on ``[0, 2]``.

    The scale ``0.5*pi`` puts the zeros of the cosine at the odd integers and its extrema at the even integers, so the
    interval runs from a maximum at its lower bound to a minimum at its upper bound.

    ``d`` is the root at ``c = 0``, above 0 and at most 1. The cosine is even, so ``-d`` is a root too, which the
    interval leaves out. At ``d = 1`` the function is the plain cosine, whose root is an inflection point.

    As ``d`` falls, the root moves toward the maximum: the slope at the root falls with ``d``, and the roots ``d`` and
    ``-d`` come close to a double root.

    ``c`` scales x about the maximum, so the root moves to ``x = d*exp(c)``, while the maximum stays at the lower bound
    and the root ``-d`` stays outside the interval.

    A shift of x would move the maximum and the root ``-d`` into the interval, so the range of ``c`` that keeps the
    sign of the function at both bounds would shrink with ``d``.

    References:
        - NIST Digital Library of Mathematical Functions, §4.14, for the definition. https://dlmf.nist.gov/4.14
    """

    number = (2, 5, 2)
    name = "Cosine"
    stable_id = "iqbl7s44"
    param_names = ("d",)
    param_conditions = (CosineParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, d: float) -> float:
        """Evaluate ``cos(u) - cos(v)`` as ``-2*sin((u + v)/2)*sin((u - v)/2)``.

        Here ``u = 0.5*pi*x*exp(-c)`` and ``v = 0.5*pi*d``, and the 2 forms are equal. Subtracting the 2 values of
        ``cos`` would cancel their leading digits next to the root: for a small ``d`` both values are close to 1, so the
        function would be exactly 0 on a band of x around the root.
        """
        u = 0.5 * math.pi * x * math.exp(-c)
        v = 0.5 * math.pi * d
        return -2.0 * math.sin(0.5 * (u + v)) * math.sin(0.5 * (u - v))

    def interval_bounds(self, d: float) -> tuple[float, float]:
        """Return the interval ``[0, 2]``, from a maximum of ``cos(0.5*pi*x)`` to the minimum next to it."""
        return (0.0, 2.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the recipe that sweeps ``d`` from 2^-40 to 1.

        At ``d = 2^-40`` the root lies within the benchmark's ``xtol`` of the interval's lower bound at almost every
        ``c``. A smaller ``d`` would hardly change the number of evaluations that the solvers need.
        """
        return (
            ParamProductGrid(
                axes=(ParamAxis("d", -40.0, 0.0, 0.2, ParamNotation.POW2),),
                summary=(
                    "From the root of the plain cosine to a root almost at its maximum, where the function is nearly "
                    "flat. Test problems get harder toward the maximum, and easier again very close to it."
                ),
            ),
        )

    def check_param_tuple_validity(self, d: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = CosineParamConditions
        if not 0.0 < d <= 1.0:
            return ParamTupleValidity.new_invalid(conditions.D_IS_IN_RANGE)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"d": 1.0}, x=1.0, c=0.0, expected=0.0),  # the root at d, an inflection point
        FormulaTestCase.value(params={"d": 1.0}, x=0.0, c=0.0, expected=1.0),  # the maximum
        FormulaTestCase.value(params={"d": 1.0}, x=2.0, c=0.0, expected=-1.0),  # the minimum
        FormulaTestCase.value(params={"d": 0.25}, x=0.25 * math.exp(0.5), c=0.5, expected=0.0),  # c moves the root
        FormulaTestCase.value(
            params={"d": 0.25}, x=0.0, c=0.5, expected=1.0 - math.cos(0.125 * math.pi)
        ),  # c leaves the maximum at 0
        FormulaTestCase.invalid(params={"d": 0.0}),
        FormulaTestCase.invalid(params={"d": 1.5}),
        FormulaTestCase.interval_bounds(params={"d": 0.25}, expected=(0.0, 2.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class CosinePresentation(FormulaPresentation, formula=Cosine):
    """This class declares what a reader sees of `Cosine`."""

    param_presentations = (
        ParamPresentation(
            "d", latex_symbol="d", meaning=r"The distance from the maximum at 0 to the root, at $\c = 0$."
        ),
    )
    definitions = ((r"\tmp{u}", r"\frac{\pi}{2} \x e^{-\c}"),)
    expression = r"\cos(\tmp{u}) - \cos\left(\frac{\pi}{2} \param{d}\right)"
    interval = "[0, 2]"
    summary = (
        r"The cosine minus a level, with 1 root on the interval; for a small $\param{d}$ the root lies close to "
        r"a maximum of the cosine, where the root and its mirror image across the maximum come close to a double "
        r"root."
    )
    notes = (
        r"With $v = \frac{\pi}{2} \param{d}$, $f$ is computed as $$-2 \sin\left(\frac{\tmp{u} + v}{2}\right) \, "
        r"\sin\left(\frac{\tmp{u} - v}{2}\right),$$ which loses no precision to cancellation next to the root.",
    )
    effect_of_c = ScalesX()
