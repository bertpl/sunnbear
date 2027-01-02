"""This formula is the wrapped Cauchy CDF minus its value at the root, ``F(x - c) - F(r)``."""

import math

from sunnbear._core.problems.catalog.c02_standard_function_families.distribution_formula_helpers import (
    CDF_SUPPORT_END_NOTE,
    INTERVAL_AROUND_ROOT_LATEX,
    OFFSET_FROM_ROOT_NOTE,
    ROOT_AND_DISTANCE_PARAM_NAMES,
    ROOT_AND_DISTANCE_PARAM_PRESENTATIONS,
    ROOT_MOVES_BY_C_NOTE,
    CDFParamConditions,
    CDFSupportEndParamConditions,
    check_distribution_param_tuple_validity,
    interval_around_root,
)
from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamConditionsEnum,
    ParamNotation,
    ParamRecipe,
    ParamTupleValidity,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY
from sunnbear._core.utils.math_functions import (
    offset_from_root,
    wrapped_cauchy_cdf_difference,
    wrapped_cauchy_log_normalized_density,
)

from .helpers import CIRCLE_NOTE, circle_recipes


class WrappedCauchyCDFParamConditions(ParamConditionsEnum):
    """`WrappedCauchyCDFParamConditions` holds the conditions on the parameters of `WrappedCauchyCDF`."""

    GAMMA_IS_POSITIVE = r"$\param{gamma} > 0$"


class WrappedCauchyCDF(Formula):
    """`WrappedCauchyCDF` is ``F(x - c) - F(r)``, with ``F`` the wrapped Cauchy CDF on ``[-pi, pi]``.

    ``F(u) = 1/2 + atan(tan(u/2)/tanh(gamma/2))/pi``, with ``gamma`` the scale of the Cauchy distribution wrapped around
    the circle. ``F`` is 0 below ``-pi`` and 1 above ``pi``. The category's docstring
    describes the form and the other parameters.
    """

    number = (2, 9, 3, 5)
    name = "Wrapped Cauchy CDF"
    stable_id = "pup9m5af"
    param_names = ("gamma", *ROOT_AND_DISTANCE_PARAM_NAMES)
    param_conditions = (WrappedCauchyCDFParamConditions, CDFParamConditions, CDFSupportEndParamConditions)

    @staticmethod
    def parametrized_fun(x: float, c: float, gamma: float, r: float, d1: float, d2: float) -> float:
        """Evaluate ``F(r + offset) - F(r)`` with `wrapped_cauchy_cdf_difference`, ``offset = x - c - r``."""
        return wrapped_cauchy_cdf_difference(offset_from_root(x, c, r), r, gamma)

    def interval_bounds(self, gamma: float, r: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[r - d1*|r|, r + d2*|r|]``."""
        return interval_around_root(r, d1, d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the 4 recipes left of the median."""
        return circle_recipes(
            shape_axis=ParamAxis("gamma", -2.0, 0.0, 0.05, ParamNotation.POW10),
            concentrated_shape_axis=ParamAxis("gamma", -5.0, -2.05, 0.05, ParamNotation.POW10),
            n_tuples_near_linear=150,
            n_tuples_body=75,
            n_tuples_tail=150,
            n_tuples_step=150,
            remark_near_linear="The interval is so narrow that the CDF is nearly straight, unless the CDF's rise is "
            "about as narrow as the interval.",
            remark_tail="Test problems stay easy, even far out in the tail.",
        )

    def check_param_tuple_validity(self, gamma: float, r: float, d1: float, d2: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = WrappedCauchyCDFParamConditions
        if not gamma > 0.0:
            return ParamTupleValidity.new_invalid(conditions.GAMMA_IS_POSITIVE)
        else:
            return check_distribution_param_tuple_validity(
                self._compiled_formula(),
                (gamma, r, d1, d2),
                interval=self.interval_bounds(gamma, r, d1, d2),
                is_cdf=True,
                log_density_at_root=wrapped_cauchy_log_normalized_density(r, gamma),
                support=(-math.pi, math.pi),
            )

    # At gamma = 2*asinh(1), tanh(gamma/2) = 1/sqrt(2), so F(-pi/2) = 1/2 - atan(sqrt(2))/pi.
    test_cases = (
        FormulaTestCase.value(params={"gamma": 0.5, "r": -1.5, "d1": 0.5, "d2": 0.5}, x=-1.0, c=0.5, expected=0.0),
        # F(0) - F(-pi/2) = atan(sqrt(2))/pi
        FormulaTestCase.value(
            params={"gamma": 2.0 * math.asinh(1.0), "r": -0.5 * math.pi, "d1": 0.5, "d2": 1.5},
            x=0.0,
            c=0.0,
            expected=math.atan(math.sqrt(2.0)) / math.pi,
            rtol=1e-14,
        ),
        # past the support's ends: -F(-pi/2) and 1 - F(-pi/2), with x - c = -4 and 4
        FormulaTestCase.value(
            params={"gamma": 2.0 * math.asinh(1.0), "r": -0.5 * math.pi, "d1": 0.5, "d2": 1.5},
            x=-3.5,
            c=0.5,
            expected=math.atan(math.sqrt(2.0)) / math.pi - 0.5,
            rtol=1e-14,
        ),
        FormulaTestCase.value(
            params={"gamma": 2.0 * math.asinh(1.0), "r": -0.5 * math.pi, "d1": 0.5, "d2": 1.5},
            x=4.0,
            c=0.0,
            expected=0.5 + math.atan(math.sqrt(2.0)) / math.pi,
            rtol=1e-14,
        ),
        FormulaTestCase.invalid(params={"gamma": 0.0, "r": -1.0, "d1": 0.5, "d2": 0.5}),
        # the lower bound r - d1*|r| = -4, below -pi
        FormulaTestCase.invalid(params={"gamma": 0.5, "r": -2.0, "d1": 1.0, "d2": 0.5}),
        FormulaTestCase.invalid(params={"gamma": 0.5, "r": -1.5, "d1": 0.0, "d2": 0.5}),  # d1 <= 0
        # the density at the root is below 2^-1000
        FormulaTestCase.invalid(params={"gamma": 1e-305, "r": -1.5, "d1": 0.5, "d2": 0.5}),
        # the lower bound rounds to the root
        FormulaTestCase.invalid(params={"gamma": 0.5, "r": -1.5, "d1": 1e-20, "d2": 0.5}),
        # f is about -3*10^-303 at the lower bound and 3*10^-303 at the upper bound, closer to 0 than 2^-1000
        FormulaTestCase.invalid(params={"gamma": 0.5, "r": 1e-302, "d1": 0.5, "d2": 0.5}),
        FormulaTestCase.interval_bounds(params={"gamma": 0.5, "r": -1.0, "d1": 1.0, "d2": 1.5}, expected=(-2.0, 0.5)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class WrappedCauchyCDFPresentation(FormulaPresentation, formula=WrappedCauchyCDF):
    """This class declares what a reader sees of `WrappedCauchyCDF`."""

    param_presentations = (
        ParamPresentation(
            "gamma",
            latex_symbol=r"\gamma",
            meaning=r"The scale of the wrapped Cauchy distribution: a steep rise when small, a nearly uniform one when "
            r"large.",
        ),
        *ROOT_AND_DISTANCE_PARAM_PRESENTATIONS,
    )
    definitions = (
        (
            r"\fn{F}(\x)",
            r"\frac{1}{2} + \frac{1}{\pi} \arctan\left(\frac{\tan(\x / 2)}{\tanh(\param{gamma} / 2)}\right)",
        ),
    )
    expression = r"\fn{F}(\x - \c) - \fn{F}(\param{r})"
    interval = INTERVAL_AROUND_ROOT_LATEX
    summary = (
        r"The wrapped Cauchy CDF on $[-\pi, \pi]$, which has heavy tails and steepens around its median at 0 as its "
        "scale shrinks, shifted down by its value at the root, which lies left of the median."
    )
    notes = (
        r"$\fn{F}$ is the CDF of the wrapped Cauchy distribution, the Cauchy distribution wrapped around a circle, for "
        r"$-\pi \le \x \le \pi$.",
        ROOT_MOVES_BY_C_NOTE,
        OFFSET_FROM_ROOT_NOTE,
        r"The code computes the difference of the 2 values of $\arctan$ as 1 angle, from the identity $\arctan(A) - "
        r"\arctan(B) = \operatorname{atan2}(A - B, 1 + A B)$, with both arguments multiplied by $\cos((\param{r} + "
        r"\Delta) / 2) \cos(\param{r} / 2)$; $A - B$ then becomes a multiple of $\sin(\Delta / 2)$, so that $f$ keeps "
        r"full precision next to the root.",
        CIRCLE_NOTE,
        CDF_SUPPORT_END_NOTE,
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
