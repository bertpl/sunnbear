"""This formula is the exponential function minus 1, shifted by ``c`` along x, ``exp(x - c) - 1``."""

import math

from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamConditionsEnum,
    ParamCoupledGrid,
    ParamNotation,
    ParamProductGrid,
    ParamRecipe,
    ParamTupleValidity,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY


class ExponentialParamConditions(ParamConditionsEnum):
    """`ExponentialParamConditions` holds the conditions on the parameters of `Exponential`."""

    A_IS_NEGATIVE_AND_B_IS_POSITIVE = r"$\param{a} < 0 < \param{b}$"


class Exponential(Formula):
    """`Exponential` is ``exp(x - c) - 1`` on ``[a, b]``, with ``a < 0 < b``.

    ``a`` and ``b`` are the bounds of the interval.

    The function is close to the line ``x - c`` for a narrow interval. Far below its root, the function is close to -1,
    and far above the root, it grows as an exponential. ``a`` sets how far the flat part reaches, and ``b`` how far the
    steep part does.

    ``c`` shifts x, so the root lies at ``x = c``. Next to the root, ``exp(x - c)`` is close to 1, so the function is
    computed as ``expm1(x - c)``, which keeps full precision there.

    References:
        - NIST Digital Library of Mathematical Functions, §4.2, for the definition. https://dlmf.nist.gov/4.2
    """

    number = (2, 4, 1)
    name = "Exponential"
    stable_id = "s2g9wsoo"
    param_names = ("a", "b")
    param_conditions = (ExponentialParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, a: float, b: float) -> float:
        """Evaluate ``exp(x - c) - 1`` as ``expm1(x - c)``."""
        return math.expm1(x - c)

    def interval_bounds(self, a: float, b: float) -> tuple[float, float]:
        """Return the interval ``[a, b]``."""
        return (a, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 2 recipes: the sweep of the symmetric interval ``[-b, b]``, and a spread subset of pairs ``(a, b)``.

        - The sweep: ``b`` from 10^-1 to 10^2 at ``a = -b``, the symmetric interval. At the low end the function is
          close to a line. At the high end the function's value at the upper bound is about 2.7e43.
        - The subset: pairs of ``a`` from -10^2 to -10^-1 and ``b`` from 10^-1 to 10^2, so that the flat part and the
          steep part can differ in length. At a fixed ``b``, ``a`` changes how many evaluations the solvers need.
        """
        return (
            ParamCoupledGrid(
                axes=(
                    ParamAxis("a", -1.0, 2.0, 0.02, ParamNotation.NEG_POW10),
                    ParamAxis("b", -1.0, 2.0, 0.02, ParamNotation.POW10),
                ),
                summary=(
                    "The interval reaches equally far to both sides of the root. Wider intervals, with a longer flat "
                    "part and steeper growth, are harder."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("a", -1.0, 2.0, 0.05, ParamNotation.NEG_POW10),
                    ParamAxis("b", -1.0, 2.0, 0.05, ParamNotation.POW10),
                ),
                n_tuples=300,
                summary=(
                    "The interval can reach much further to 1 side of the root than to the other. A long flat part "
                    "adds more difficulty than a long steep one."
                ),
            ),
        )

    def check_param_tuple_validity(self, a: float, b: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = ExponentialParamConditions
        if not a < 0.0 < b:
            return ParamTupleValidity.new_invalid(conditions.A_IS_NEGATIVE_AND_B_IS_POSITIVE)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"a": -1.0, "b": 1.0}, x=0.0, c=0.0, expected=0.0),  # the root, at x = c
        FormulaTestCase.value(params={"a": -1.0, "b": 1.0}, x=0.5, c=0.5, expected=0.0),
        FormulaTestCase.value(params={"a": -1.0, "b": 10.0}, x=10.0, c=0.0, expected=math.exp(10.0) - 1.0),
        FormulaTestCase.value(
            params={"a": -10.0, "b": 1.0}, x=-10.0, c=1.0, expected=math.exp(-11.0) - 1.0
        ),  # c shifts x
        FormulaTestCase.invalid(params={"a": 0.0, "b": 1.0}),
        FormulaTestCase.invalid(params={"a": -1.0, "b": 0.0}),
        FormulaTestCase.interval_bounds(params={"a": -0.5, "b": 10.0}, expected=(-0.5, 10.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class ExponentialPresentation(FormulaPresentation, formula=Exponential):
    """This class declares what a reader sees of `Exponential`."""

    param_presentations = (
        ParamPresentation("a", latex_symbol="a"),
        ParamPresentation("b", latex_symbol="b"),
    )
    expression = r"e^{\x - \c} - 1"
    interval = r"[\param{a}, \param{b}]"
    summary = (
        "The exponential function, nearly flat far below its root and steep far above it, on an interval that ranges "
        "from narrow to one that reaches far into either part or both."
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
