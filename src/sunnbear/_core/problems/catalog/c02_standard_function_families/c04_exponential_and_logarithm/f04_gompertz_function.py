"""This formula is the Gompertz function minus its value at the root, ``G(x - c - x0) - G(-x0)``."""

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
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY


class GompertzFunctionParamConditions(ParamConditionsEnum):
    """`GompertzFunctionParamConditions` holds the conditions on the parameters of `GompertzFunction`."""

    A_IS_NEGATIVE_AND_B_IS_POSITIVE = r"$\param{a} < 0 < \param{b}$"


class GompertzFunction(Formula):
    """`GompertzFunction` is ``G(x - c - x0) - G(-x0)`` with ``G(x) = exp(-exp(-x))``, on ``[a, b]``, ``a < 0 < b``.

    The Gompertz function ``A*exp(-B*exp(-k*x))`` is a double exponential: flat toward 0 on the left and toward 1 on
    the right, and asymmetric around its inflection.

    The 3 constants of the Gompertz function reduce to ``G``, because none of them changes a root-finding problem on an
    interval that scales and shifts with x:

    - ``A`` scales f;
    - ``k`` scales x;
    - ``B`` shifts x.

    - ``x0`` is the location of ``G``'s inflection, relative to the root. ``x0`` sets where on the curve the root lies,
      at the level ``G(-x0)``:

      - for a large ``x0``, far out in the flat left tail;
      - for a large negative ``x0``, in the approach to 1 on the right, where the curve near the root is an
        exponential tail.
    - ``a`` and ``b`` are the bounds of the interval.

    ``c`` shifts x, so the root lies at ``x = c`` and the inflection at ``x = x0 + c``.

    The function is computed as ``G(-x0)*expm1(-exp(x0)*expm1(-(x - c)))``, which equals ``G(x - c - x0) - G(-x0)``.
    Subtracting the 2 values of ``G`` would cancel their leading digits next to a root at a level close to 1.

    The formula puts the root at ``x = c``, not at the inflection, because ``x - c`` is exact next to the root, where
    ``x`` and ``c`` are close. A root at the inflection ``x = x0 + c`` would need ``(x - c) - x0``, which rounds to
    exactly 0 on an interval of x about 1 ulp of ``x0`` wide around the root.

    References:
        - Gompertz, B. (1825). On the nature of the function expressive of the law of human mortality, and on a new
          mode of determining the value of life contingencies. Philosophical Transactions of the Royal Society of
          London, 115, 513-583. https://doi.org/10.1098/rstl.1825.0026
    """

    number = (2, 4, 4)
    name = "Gompertz function"
    stable_id = "g15ph8xr"
    param_names = ("x0", "a", "b")
    param_conditions = (GompertzFunctionParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, x0: float, a: float, b: float) -> float:
        """Evaluate ``G(x - c - x0) - G(-x0)`` as ``G(-x0)*expm1(-exp(x0)*expm1(-(x - c)))``."""
        exp_x0 = math.exp(x0)
        return math.exp(-exp_x0) * math.expm1(-exp_x0 * math.expm1(-(x - c)))

    def interval_bounds(self, x0: float, a: float, b: float) -> tuple[float, float]:
        """Return the interval ``[a, b]``."""
        return (a, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the recipe of a spread subset of the triples of ``x0``, ``a`` and ``b``.

        - ``x0`` runs from -15 to 6. Above 6, the level ``G(-x0)`` nears float64's smallest values (about 1e-175 at
          ``x0 = 6``). Below -15, the curve near the root is an exponential tail at every level, so a lower ``x0``
          changes little.
        - ``a`` and ``b`` run over the same ranges as the subset of `Exponential`.

        No value of a parameter stands out as the one to hold fixed, so the recipe holds no sweep of 1
        parameter.
        """
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("x0", -15.0, 6.0, 0.5),
                    ParamAxis("a", -1.0, 2.0, 0.05, ParamNotation.NEG_POW10),
                    ParamAxis("b", -1.0, 2.0, 0.05, ParamNotation.POW10),
                ),
                n_tuples=300,
                summary=(
                    "The root lies at any height of the curve, from close to its limit 1 to far out in the flat left "
                    "tail. Test problems get harder further out in the left tail."
                ),
            ),
        )

    def check_param_tuple_validity(self, x0: float, a: float, b: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = GompertzFunctionParamConditions
        if not a < 0.0 < b:
            return ParamTupleValidity.new_invalid(conditions.A_IS_NEGATIVE_AND_B_IS_POSITIVE)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"x0": 0.0, "a": -1.0, "b": 1.0}, x=0.0, c=0.0, expected=0.0),  # the root, at c
        FormulaTestCase.value(params={"x0": 2.0, "a": -1.0, "b": 1.0}, x=0.5, c=0.5, expected=0.0),
        # G(1) - G(0) = exp(-exp(-1)) - exp(-1)
        FormulaTestCase.value(
            params={"x0": 0.0, "a": -1.0, "b": 1.0},
            x=1.0,
            c=0.0,
            expected=math.exp(-math.exp(-1.0)) - math.exp(-1.0),
            rtol=1e-14,
        ),
        # G(-3) - G(-2), with x0 = 2 and x - c = -1
        FormulaTestCase.value(
            params={"x0": 2.0, "a": -10.0, "b": 1.0},
            x=-0.5,
            c=0.5,
            expected=math.exp(-math.exp(3.0)) - math.exp(-math.exp(2.0)),
            rtol=1e-12,
        ),
        FormulaTestCase.invalid(params={"x0": 0.0, "a": 0.0, "b": 1.0}),
        FormulaTestCase.invalid(params={"x0": 0.0, "a": -1.0, "b": 0.0}),
        FormulaTestCase.interval_bounds(params={"x0": 0.0, "a": -2.0, "b": 5.0}, expected=(-2.0, 5.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class GompertzFunctionPresentation(FormulaPresentation, formula=GompertzFunction):
    """This class declares what a reader sees of `GompertzFunction`."""

    param_presentations = (
        ParamPresentation("x0", latex_symbol="x_0", meaning="The location of the inflection, relative to the root."),
        ParamPresentation("a", latex_symbol="a"),
        ParamPresentation("b", latex_symbol="b"),
    )
    definitions = ((r"\fn{G}(\x)", r"e^{-e^{-\x}}"),)
    expression = r"\fn{G}(\x - \c - \param{x0}) - \fn{G}(-\param{x0})"
    interval = r"[\param{a}, \param{b}]"
    summary = (
        r"The Gompertz function, a double exponential, with the root at any level between its flat left tail and "
        r"its approach to 1."
    )
    notes = (
        r"$f$ is computed as $$\fn{G}(-\param{x0}) \left(e^{-e^{\param{x0}} (e^{-(\x - \c)} - 1)} - 1\right),$$ which "
        r"keeps full precision next to a root at a level close to 1.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
