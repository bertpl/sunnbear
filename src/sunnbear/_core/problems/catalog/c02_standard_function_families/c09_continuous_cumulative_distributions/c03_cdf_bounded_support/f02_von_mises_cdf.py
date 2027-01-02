"""This formula is the von Mises CDF minus its value at the root, ``F(x - c) - F(r)``."""

import math

from sunnbear._core.problems.catalog.c02_standard_function_families.distribution_formula_helpers import (
    CDF_DIFFERENCE_NOTE,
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
    von_mises_cdf_difference,
    von_mises_log_normalized_density,
)

from .helpers import CIRCLE_NOTE, circle_recipes


class VonMisesCDFParamConditions(ParamConditionsEnum):
    """`VonMisesCDFParamConditions` holds the conditions on the parameters of `VonMisesCDF`."""

    KAPPA_IS_POSITIVE = r"$\param{kappa} > 0$"


class VonMisesCDF(Formula):
    """`VonMisesCDF` is ``F(x - c) - F(r)``, with ``F`` the CDF of the von Mises distribution on ``[-pi, pi]``.

    The density is ``exp(kappa*cos(u))/(2*pi*I_0(kappa))``, with its mode at 0; ``kappa`` is the concentration. ``F``
    is 0 below ``-pi`` and 1 above ``pi``. The category's docstring describes the form and the other parameters.
    """

    number = (2, 9, 3, 2)
    name = "Von Mises CDF"
    stable_id = "a7nlqw4y"
    param_names = ("kappa", *ROOT_AND_DISTANCE_PARAM_NAMES)
    param_conditions = (VonMisesCDFParamConditions, CDFParamConditions, CDFSupportEndParamConditions)

    @staticmethod
    def parametrized_fun(x: float, c: float, kappa: float, r: float, d1: float, d2: float) -> float:
        """Evaluate ``F(r + offset) - F(r)`` with `von_mises_cdf_difference`, ``offset = x - c - r``."""
        return von_mises_cdf_difference(offset_from_root(x, c, r), r, kappa)

    def interval_bounds(self, kappa: float, r: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[r - d1*|r|, r + d2*|r|]``."""
        return interval_around_root(r, d1, d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the 4 recipes left of the median."""
        return circle_recipes(
            shape_axis=ParamAxis("kappa", 0.0, 2.5, 0.05, ParamNotation.POW10),
            concentrated_shape_axis=ParamAxis("kappa", 2.55, 4.5, 0.05, ParamNotation.POW10),
            n_tuples_near_linear=150,
            n_tuples_body=75,
            n_tuples_tail=150,
            n_tuples_step=150,
            remark_tail="The narrower the CDF's rise around the median, the harder the test problems.",
        )

    def check_param_tuple_validity(self, kappa: float, r: float, d1: float, d2: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = VonMisesCDFParamConditions
        if not kappa > 0.0:
            return ParamTupleValidity.new_invalid(conditions.KAPPA_IS_POSITIVE)
        else:
            return check_distribution_param_tuple_validity(
                self._compiled_formula(),
                (kappa, r, d1, d2),
                interval=self.interval_bounds(kappa, r, d1, d2),
                is_cdf=True,
                log_density_at_root=von_mises_log_normalized_density(r, kappa),
                support=(-math.pi, math.pi),
            )

    test_cases = (
        FormulaTestCase.value(params={"kappa": 2.0, "r": -1.0, "d1": 0.5, "d2": 1.5}, x=-0.5, c=0.5, expected=0.0),
        # F(0.5) - F(-1) at kappa = 2, from mpmath
        FormulaTestCase.value(
            params={"kappa": 2.0, "r": -1.0, "d1": 0.5, "d2": 1.5},
            x=0.5,
            c=0.0,
            expected=0.6277699513735627,
            rtol=1e-13,
        ),
        # past the support's lower end: -F(-1) at kappa = 2, from mpmath
        FormulaTestCase.value(
            params={"kappa": 2.0, "r": -1.0, "d1": 0.5, "d2": 1.5},
            x=-3.5,
            c=0.5,
            expected=-0.11042226304496347,
            rtol=1e-13,
        ),
        # past the upper end: 1 - F(-1) = F(1)
        FormulaTestCase.value(
            params={"kappa": 2.0, "r": -1.0, "d1": 0.5, "d2": 1.5},
            x=4.0,
            c=0.0,
            expected=1.0 - 0.11042226304496347,
            rtol=1e-14,
        ),
        FormulaTestCase.invalid(params={"kappa": 0.0, "r": -1.0, "d1": 0.5, "d2": 0.5}),
        # the lower bound r - d1*|r| = -4, below -pi
        FormulaTestCase.invalid(params={"kappa": 2.0, "r": -2.0, "d1": 1.0, "d2": 0.5}),
        # the density at the root, about exp(-2*kappa*sin(1.5)^2), below 2^-1000 at kappa = 10^4
        FormulaTestCase.invalid(params={"kappa": 1e4, "r": -3.0, "d1": 0.01, "d2": 0.01}),
        FormulaTestCase.invalid(params={"kappa": 2.0, "r": -1.0, "d1": 0.0, "d2": 1.5}),  # d1 <= 0
        # the lower bound rounds to the root
        FormulaTestCase.invalid(params={"kappa": 2.0, "r": -1.0, "d1": 1e-20, "d2": 1.5}),
        # f is about -3*10^-303 at the lower bound and 3*10^-303 at the upper bound, closer to 0 than 2^-1000
        FormulaTestCase.invalid(params={"kappa": 2.0, "r": 1e-302, "d1": 0.5, "d2": 0.5}),
        FormulaTestCase.interval_bounds(params={"kappa": 2.0, "r": -1.0, "d1": 1.0, "d2": 1.5}, expected=(-2.0, 0.5)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class VonMisesCDFPresentation(FormulaPresentation, formula=VonMisesCDF):
    """This class declares what a reader sees of `VonMisesCDF`."""

    param_presentations = (
        ParamPresentation(
            "kappa",
            latex_symbol=r"\kappa",
            meaning=r"The concentration: a nearly uniform rise when small, a steep rise around the median when large.",
        ),
        *ROOT_AND_DISTANCE_PARAM_PRESENTATIONS,
    )
    definitions = (
        (r"\fn{F}(\x)", r"\frac{1}{2 \pi I_0(\param{kappa})} \int_{-\pi}^{\x} e^{\param{kappa} \cos(t)} \, dt"),
    )
    expression = r"\fn{F}(\x - \c) - \fn{F}(\param{r})"
    interval = INTERVAL_AROUND_ROOT_LATEX
    summary = (
        r"The von Mises CDF on $[-\pi, \pi]$, which steepens around its median at 0 as its concentration grows, "
        "shifted down by its value at the root, which lies left of the median."
    )
    notes = (
        r"$\fn{F}$ is the CDF of the von Mises distribution, for $-\pi \le \x \le \pi$, with $I_0$ the modified Bessel "
        r"function of order 0. The code integrates the density by Gauss-Legendre quadrature, whose terms are all "
        r"positive, and takes $e^{-\param{kappa}} I_0(\param{kappa})$ from a Chebyshev series.",
        ROOT_MOVES_BY_C_NOTE,
        CDF_DIFFERENCE_NOTE,
        OFFSET_FROM_ROOT_NOTE,
        CIRCLE_NOTE,
        CDF_SUPPORT_END_NOTE,
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
