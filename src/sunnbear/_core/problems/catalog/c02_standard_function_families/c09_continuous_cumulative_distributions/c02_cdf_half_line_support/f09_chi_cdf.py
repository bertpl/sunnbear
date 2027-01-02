"""This formula is the chi CDF minus its value at the root, ``F(u) - F(r)``, with ``F(u) = P(k/2, u^2/2)``."""

import math

from sunnbear._core.problems.catalog.c02_standard_function_families.distribution_formula_helpers import (
    CDF_DIFFERENCE_NOTE,
    CDF_SUPPORT_END_NOTE,
    INTERVAL_AROUND_ROOT_LATEX,
    ROOT_AND_DISTANCE_PARAM_NAMES,
    ROOT_AND_DISTANCE_PARAM_PRESENTATIONS,
    ROOT_MOVES_BY_C_NOTE,
    SHIFTS_OR_STRETCHES_X_NOTE,
    SHIFTS_OR_STRETCHES_X_OFFSET_NOTE,
    CDFParamConditions,
    CDFSupportEndParamConditions,
    check_distribution_param_tuple_validity,
    interval_around_root,
)
from sunnbear._core.problems.catalog.c02_standard_function_families.shift_or_stretch_helpers import (
    HALF_LINE_POSITION_LATEX,
    shifted_or_stretched_position_and_offsets,
)
from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamConditionsEnum,
    ParamNotation,
    ParamRecipe,
    ParamRounding,
    ParamTupleValidity,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsOrStretchesX
from sunnbear._core.utils.math_functions import (
    chi_cdf,
    chi_cdf_complement,
    chi_cdf_difference,
    chi_log_normalized_density,
)

from .helpers import HalfLineRecipeSpec, half_line_recipes


class ChiCDFParamConditions(ParamConditionsEnum):
    """`ChiCDFParamConditions` holds the conditions on the parameters of `ChiCDF`."""

    K_IS_POSITIVE = r"$\param{k} > 0$"


class ChiCDF(Formula):
    """`ChiCDF` is ``F(u) - F(r)``, with ``F(u) = P(k/2, u^2/2)``, the chi CDF.

    ``P`` is the regularized lower incomplete gamma function and ``k`` the degrees of freedom. The docstring of the
    category "Continuous cumulative distributions" describes the form and the other parameters.
    """

    number = (2, 9, 2, 9)
    name = "Chi CDF"
    stable_id = "mucbaa5v"
    param_names = ("k", *ROOT_AND_DISTANCE_PARAM_NAMES)
    param_conditions = (ChiCDFParamConditions, CDFParamConditions, CDFSupportEndParamConditions)

    @staticmethod
    def parametrized_fun(x: float, c: float, k: float, r: float, d1: float, d2: float) -> float:
        """Evaluate ``F(u) - F(r)`` with `chi_cdf_difference`.

        Where ``u <= 0`` or ``u`` is infinite, ``F(u)`` is 0 or 1.
        """
        u, _, offset = shifted_or_stretched_position_and_offsets(x, c, r, math.inf)
        if 0.0 < u < math.inf:
            return chi_cdf_difference(u, offset, r, k)
        elif u <= 0.0:
            return -chi_cdf(r, k)
        else:
            return chi_cdf_complement(r, k)

    def interval_bounds(self, k: float, r: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[r - d1*r, r + d2*r]``."""
        return interval_around_root(r, d1, d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the 4 recipes of the module `helpers`, with ranges of ``r`` that follow the rise as ``k`` moves it."""
        return half_line_recipes(
            body=HalfLineRecipeSpec(
                shape_axes=(ParamAxis("k", 0.0, 1.25, 0.05, ParamNotation.POW10, ParamRounding.NEAREST_INTEGER),),
                log10_range_of_r=(-1.0, 0.75),
                n_tuples=30,
                log10_step_of_r=0.25,
            ),
            lower_tail=HalfLineRecipeSpec(
                shape_axes=(ParamAxis("k", 0.3, 2.0, 0.05, ParamNotation.POW10, ParamRounding.NEAREST_INTEGER),),
                log10_range_of_r=(-1.0, 0.9),
                n_tuples=100,
            ),
            upper_tail=HalfLineRecipeSpec(
                shape_axes=(ParamAxis("k", 0.0, 1.5, 0.05, ParamNotation.POW10, ParamRounding.NEAREST_INTEGER),),
                log10_range_of_r=(0.2, 1.5),
                n_tuples=100,
            ),
            step=HalfLineRecipeSpec(
                shape_axes=(ParamAxis("k", 1.2, 2.4, 0.05, ParamNotation.POW10, ParamRounding.NEAREST_INTEGER),),
                log10_range_of_r=(0.5, 1.2),
                n_tuples=121,
            ),
        )

    def check_param_tuple_validity(self, k: float, r: float, d1: float, d2: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = ChiCDFParamConditions
        if not k > 0.0:
            return ParamTupleValidity.new_invalid(conditions.K_IS_POSITIVE)
        else:
            return check_distribution_param_tuple_validity(
                self._compiled_formula(),
                (k, r, d1, d2),
                interval=self.interval_bounds(k, r, d1, d2),
                is_cdf=True,
                log_density_at_root=chi_log_normalized_density(r, k),
                support=(0.0, math.inf),
            )

    test_cases = (
        FormulaTestCase.value(params={"k": 3.0, "r": 1.5, "d1": 0.5, "d2": 1.0}, x=2.0, c=0.5, expected=0.0),  # root
        # at k = 2, F(u) = 1 - e^(-u^2/2), so F(2) - F(1) = e^-0.5 - e^-2, at c = 1, where u = x*r/(r + c) = 4*1/2
        FormulaTestCase.value(
            params={"k": 2.0, "r": 1.0, "d1": 0.5, "d2": 2.0},
            x=4.0,
            c=1.0,
            expected=math.exp(-0.5) - math.exp(-2.0),
            rtol=1e-14,
        ),
        FormulaTestCase.invalid(params={"k": 0.0, "r": 1.0, "d1": 0.5, "d2": 0.5}),  # k <= 0
        FormulaTestCase.invalid(params={"k": 2.0, "r": 1.0, "d1": 1.5, "d2": 0.5}),  # the lower bound below 0
        FormulaTestCase.invalid(
            params={"k": 2.0, "r": 40.0, "d1": 0.1, "d2": 0.1}
        ),  # the density at the root below 2^-1000
        FormulaTestCase.invalid(params={"k": 3.0, "r": 1.5, "d1": 0.0, "d2": 1.0}),  # d1 <= 0
        # the lower bound rounds to the root
        FormulaTestCase.invalid(params={"k": 3.0, "r": 1.5, "d1": 1e-20, "d2": 1.0}),
        # f is about -4*10^-303 at the lower bound and 6*10^-303 at the upper bound, closer to 0 than 2^-1000
        FormulaTestCase.invalid(params={"k": 2.0, "r": 1e-151, "d1": 0.5, "d2": 0.5}),
        FormulaTestCase.interval_bounds(params={"k": 2.0, "r": 1.0, "d1": 1.0, "d2": 1.5}, expected=(0.0, 2.5)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class ChiCDFPresentation(FormulaPresentation, formula=ChiCDF):
    """This class declares what a reader sees of `ChiCDF`."""

    param_presentations = (
        ParamPresentation(
            "k",
            latex_symbol="k",
            meaning=(
                r"The degrees of freedom: next to the support's end $\fn{F}$ rises as $\x^{\param{k}}$; the rise lies "
                r"near $\sqrt{\param{k}}$ and narrows relative to it as $\param{k}$ grows."
            ),
        ),
        *ROOT_AND_DISTANCE_PARAM_PRESENTATIONS,
    )
    definitions = (
        (r"\fn{F}(\x)", r"\frac{\gamma(\param{k}/2, \x^2/2)}{\Gamma(\param{k}/2)}"),
        (r"\tmp{u}", HALF_LINE_POSITION_LATEX),
    )
    expression = r"\fn{F}(\tmp{u}) - \fn{F}(\param{r})"
    interval = INTERVAL_AROUND_ROOT_LATEX
    summary = (
        r"The chi CDF, which starts as a power of $\x$, has a Gaussian tail and centers on about $\sqrt{\param{k}}$ "
        "as its degrees of freedom grow, shifted down by its value at the root."
    )
    notes = (
        r"$\fn{F}$ is the CDF of the chi distribution, written with the lower incomplete gamma function $\gamma$.",
        ROOT_MOVES_BY_C_NOTE,
        CDF_DIFFERENCE_NOTE,
        SHIFTS_OR_STRETCHES_X_NOTE,
        SHIFTS_OR_STRETCHES_X_OFFSET_NOTE,
        CDF_SUPPORT_END_NOTE,
        r"Named cases on the axis of $\param{k}$: the half-normal CDF at $\param{k} = 1$, the Rayleigh CDF at 2, and "
        r"the Maxwell CDF at 3.",
    )
    effect_of_c = ShiftsOrStretchesX()
