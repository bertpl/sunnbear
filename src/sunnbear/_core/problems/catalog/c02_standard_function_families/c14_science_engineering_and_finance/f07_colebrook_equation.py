"""This formula is the Colebrook equation for the friction factor of a turbulent flow in a pipe, shifted by ``c``."""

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


class ColebrookEquationParamConditions(ParamConditionsEnum):
    """`ColebrookEquationParamConditions` holds the conditions on the parameters of `ColebrookEquation`."""

    EPS_IS_NOT_NEGATIVE_AND_RE_IS_POSITIVE = r"$\param{eps} \ge 0$ and $\param{Re} > 0$"
    BOUNDS_ARE_POSITIVE_AND_ORDERED = r"$0 < \param{a} < \param{b}$"
    FUNCTION_IS_POSITIVE_THEN_NEGATIVE_AT_BOUNDS = (
        r"$f(\param{a}, 0) > 0$ and $f(\param{b}, 0) < 0$, so that the root lies inside the interval"
    )


class ColebrookEquation(Formula):
    """`ColebrookEquation` is ``F(x - c)`` on ``[a, b]``, with the friction factor ``x`` as the unknown.

    ``F(x) = 1/sqrt(x) + 2*log10(eps/3.7 + 2.51/(Re*sqrt(x)))``. It always decreases: steeply next to its pole at 0, and
    ever more slowly after that. So f has at most 1 root.

    - ``eps`` is the roughness of the pipe's wall divided by the pipe's diameter, at least 0. A perfectly smooth pipe
      has the roughness 0.
    - ``Re`` is the Reynolds number of the flow, above 0.
    - ``a`` is the lower bound of the interval, which is also the distance from the pole at 0 to the interval.
    - ``b`` is the upper bound of the interval.

    A tuple is valid only when the function has opposite signs at the 2 bounds.

    ``c`` shifts x, so the root and the pole move by ``c``. At and left of the pole, f is NaN, so the calibrated range
    of ``c`` keeps the pole outside the interval.

    References:
        - Colebrook, C. F. (1939). Turbulent flow in pipes, with particular reference to the transition region between
          the smooth and rough pipe laws. Journal of the Institution of Civil Engineers, 11(4), 133-156.
          https://doi.org/10.1680/ijoti.1939.13150
        - Moody, L. F. (1944). Friction factors for pipe flow. Transactions of the ASME, 66(8), 671-678, for the chart
          whose ranges the recipes follow. https://doi.org/10.1115/1.4018140
    """

    number = (2, 14, 7)
    name = "Colebrook equation"
    stable_id = "avsiqs6s"
    param_names = ("eps", "Re", "a", "b")
    param_conditions = (ColebrookEquationParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, eps: float, Re: float, a: float, b: float) -> float:  # noqa: N803
        """Evaluate ``F(x - c)``, or return NaN at and left of the pole."""
        if x <= c:
            return math.nan
        else:
            inverse_sqrt = 1.0 / math.sqrt(x - c)
            return inverse_sqrt + 2.0 * math.log10(eps / 3.7 + 2.51 * inverse_sqrt / Re)

    def interval_bounds(self, eps: float, Re: float, a: float, b: float) -> tuple[float, float]:  # noqa: N803
        """Return the interval ``[a, b]``."""
        return (a, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 2 recipes: the usual interval, and wide intervals.

        In both, ``eps`` goes from 0 to 0.05 and ``Re`` from 10^4 to 10^8, which stays on the usual chart of friction
        factors, the Moody chart.

        - The usual interval: ``a`` from 0.001 to 0.005, and ``b = 0.1``.
        - Wide intervals: ``a`` from 2^-20 to 2^-8, and ``b`` from 1/8 to 2^30.
        """
        relative_roughness_axis = ParamAxis("eps", 0.0, 0.05, 0.005)
        reynolds_number_axis = ParamAxis("Re", 4.0, 8.0, 0.25, ParamNotation.POW10)
        return (
            ParamProductGrid(
                axes=(
                    relative_roughness_axis,
                    reynolds_number_axis,
                    ParamAxis("a", 0.001, 0.005, 0.001),
                    ParamAxis("b", 0.1, 0.1, 1.0),
                ),
                n_tuples=65,
                summary=("The interval is one that an engineer would use, and the function on it is a gentle curve."),
            ),
            ParamProductGrid(
                axes=(
                    relative_roughness_axis,
                    reynolds_number_axis,
                    ParamAxis("a", -20.0, -8.0, 0.5, ParamNotation.POW2),
                    ParamAxis("b", -3.0, 30.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=260,
                summary=(
                    "The interval starts close to the pole at 0 and reaches far to the right, where the function is "
                    "nearly flat. Wider intervals are harder."
                ),
            ),
        )

    def check_param_tuple_validity(self, eps: float, Re: float, a: float, b: float) -> ParamTupleValidity:  # noqa: N803
        """Check the conditions in `param_conditions`."""
        conditions = ColebrookEquationParamConditions
        if not (eps >= 0.0 and Re > 0.0):
            return ParamTupleValidity.new_invalid(conditions.EPS_IS_NOT_NEGATIVE_AND_RE_IS_POSITIVE)
        elif not 0.0 < a < b:
            return ParamTupleValidity.new_invalid(conditions.BOUNDS_ARE_POSITIVE_AND_ORDERED)
        elif not self._has_opposite_signs_at_bounds(eps, Re, a, b):
            return ParamTupleValidity.new_invalid(conditions.FUNCTION_IS_POSITIVE_THEN_NEGATIVE_AT_BOUNDS)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        # at eps = 0 and Re = 251, the logarithm is that of 0.01/sqrt(x)
        FormulaTestCase.value(params={"eps": 0.0, "Re": 251.0, "a": 0.01, "b": 1.0}, x=0.01, c=0.0, expected=8.0),
        FormulaTestCase.value(params={"eps": 0.0, "Re": 251.0, "a": 0.01, "b": 1.0}, x=1.0, c=0.0, expected=-3.0),
        FormulaTestCase.value(
            params={"eps": 0.0, "Re": 251.0, "a": 0.01, "b": 1.0}, x=1.5, c=0.5, expected=-3.0
        ),  # c shifts the function
        # at eps = 0.37 and Re = 2.51e30, the 2nd term of the logarithm's argument is far below the 1st, 0.1
        FormulaTestCase.value(params={"eps": 0.37, "Re": 2.51e30, "a": 0.01, "b": 1.0}, x=0.25, c=0.0, expected=0.0),
        FormulaTestCase.value(params={"eps": 0.0, "Re": 251.0, "a": 0.01, "b": 1.0}, x=0.5, c=0.5, expected=math.nan),
        FormulaTestCase.invalid(params={"eps": -0.01, "Re": 1e5, "a": 0.01, "b": 1.0}),
        FormulaTestCase.invalid(params={"eps": 0.01, "Re": 0.0, "a": 0.01, "b": 1.0}),
        FormulaTestCase.invalid(params={"eps": 0.01, "Re": 1e5, "a": 0.0, "b": 1.0}),  # the pole on a bound
        FormulaTestCase.invalid(params={"eps": 0.01, "Re": 1e5, "a": 1.0, "b": 0.01}),
        FormulaTestCase.invalid(params={"eps": 0.01, "Re": 1e5, "a": 0.5, "b": 1.0}),  # the root left of the interval
        FormulaTestCase.interval_bounds(params={"eps": 0.01, "Re": 1e5, "a": 0.01, "b": 1.0}, expected=(0.01, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class ColebrookEquationPresentation(FormulaPresentation, formula=ColebrookEquation):
    """This class declares what a reader sees of `ColebrookEquation`."""

    param_presentations = (
        ParamPresentation(
            "eps",
            latex_symbol=r"\varepsilon",
            meaning="The roughness of the pipe's wall, divided by the pipe's diameter.",
        ),
        ParamPresentation("Re", latex_symbol=r"\mathrm{Re}", meaning="The Reynolds number of the flow."),
        ParamPresentation(
            "a",
            latex_symbol="a",
            meaning="The lower bound of the interval, which is also the distance from the pole at 0 to the interval.",
        ),
        ParamPresentation("b", latex_symbol="b", meaning="The upper bound of the interval."),
    )
    definitions = (
        (
            r"\fn{F}(\x)",
            r"\frac{1}{\sqrt{\x}} "
            r"+ 2 \log_{10}\left(\frac{\param{eps}}{3.7} + \frac{2.51}{\param{Re} \sqrt{\x}}\right)",
        ),
    )
    expression = r"\fn{F}(\x - \c)"
    interval = r"[\param{a}, \param{b}]"
    summary = (
        "The Colebrook equation for the friction factor of a turbulent flow in a pipe, with 1 root. The function falls "
        "steeply next to its pole at 0, and gets ever flatter after that."
    )
    notes = (
        r"Engineers solve this equation for the friction factor $\x$, which gives the loss of pressure along a pipe. "
        r"It is usually written as $$\frac{1}{\sqrt{\x}} = -2 \log_{10}\left(\frac{\param{eps}}{3.7} + "
        r"\frac{2.51}{\param{Re} \sqrt{\x}}\right).$$",
        r"The usual chart of friction factors, the Moody chart, goes from $\param{eps} = 0$, a perfectly smooth pipe, "
        r"to 0.05, and up to $\param{Re} = 10^8$. The recipes stay on that chart.",
        r"$\c$ shifts the curve along the x-axis, so the root moves by $\c$ and stays at the same point of the curve.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
