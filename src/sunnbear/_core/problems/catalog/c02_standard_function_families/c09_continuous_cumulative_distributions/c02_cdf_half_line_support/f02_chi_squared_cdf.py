"""This formula is the chi-squared CDF minus its value at the root, ``F(u) - F(r)``, with ``F(u) = P(nu/2, u/2)``."""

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
    chi_squared_cdf,
    chi_squared_cdf_complement,
    chi_squared_cdf_difference,
    chi_squared_log_normalized_density,
)

from .helpers import HalfLineRecipeSpec, half_line_recipes


class ChiSquaredCDFParamConditions(ParamConditionsEnum):
    """`ChiSquaredCDFParamConditions` holds the conditions on the parameters of `ChiSquaredCDF`."""

    NU_IS_POSITIVE = r"$\param{nu} > 0$"


class ChiSquaredCDF(Formula):
    """`ChiSquaredCDF` is ``F(u) - F(r)``, with ``F(u) = P(nu/2, u/2)``, the chi-squared CDF.

    ``P`` is the regularized lower incomplete gamma function and ``nu`` the degrees of freedom. The docstring of the
    category "Continuous cumulative distributions" describes the form and the other parameters.
    """

    number = (2, 9, 2, 2)
    name = "Chi-squared CDF"
    stable_id = "dzji8ql9"
    param_names = ("nu", *ROOT_AND_DISTANCE_PARAM_NAMES)
    param_conditions = (ChiSquaredCDFParamConditions, CDFParamConditions, CDFSupportEndParamConditions)

    @staticmethod
    def parametrized_fun(x: float, c: float, nu: float, r: float, d1: float, d2: float) -> float:
        """Evaluate ``F(u) - F(r)`` with `chi_squared_cdf_difference`.

        Where ``u <= 0`` or ``u`` is infinite, ``F(u)`` is 0 or 1.
        """
        u, _, offset = shifted_or_stretched_position_and_offsets(x, c, r, math.inf)
        if 0.0 < u < math.inf:
            return chi_squared_cdf_difference(u, offset, r, nu)
        elif u <= 0.0:
            return -chi_squared_cdf(r, nu)
        else:
            return chi_squared_cdf_complement(r, nu)

    def interval_bounds(self, nu: float, r: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[r - d1*r, r + d2*r]``."""
        return interval_around_root(r, d1, d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the 4 recipes of the module `helpers`, with ranges of ``r`` that follow the rise as ``nu`` moves."""
        return half_line_recipes(
            body=HalfLineRecipeSpec(
                shape_axes=(ParamAxis("nu", 0.0, 1.25, 0.05, ParamNotation.POW10, ParamRounding.NEAREST_INTEGER),),
                log10_range_of_r=(-1.5, 1.5),
                n_tuples=30,
            ),
            lower_tail=HalfLineRecipeSpec(
                shape_axes=(ParamAxis("nu", 0.5, 2.5, 0.05, ParamNotation.POW10, ParamRounding.NEAREST_INTEGER),),
                log10_range_of_r=(-1.0, 2.3),
                n_tuples=100,
            ),
            upper_tail=HalfLineRecipeSpec(
                shape_axes=(ParamAxis("nu", 0.0, 2.0, 0.05, ParamNotation.POW10, ParamRounding.NEAREST_INTEGER),),
                log10_range_of_r=(0.8, 3.0),
                n_tuples=100,
            ),
            step=HalfLineRecipeSpec(
                shape_axes=(ParamAxis("nu", 1.0, 2.0, 0.05, ParamNotation.POW10, ParamRounding.NEAREST_INTEGER),),
                log10_range_of_r=(0.9, 2.0),
                n_tuples=125,
            ),
        )

    def check_param_tuple_validity(self, nu: float, r: float, d1: float, d2: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = ChiSquaredCDFParamConditions
        if not nu > 0.0:
            return ParamTupleValidity.new_invalid(conditions.NU_IS_POSITIVE)
        else:
            return check_distribution_param_tuple_validity(
                self._compiled_formula(),
                (nu, r, d1, d2),
                interval=self.interval_bounds(nu, r, d1, d2),
                is_cdf=True,
                log_density_at_root=chi_squared_log_normalized_density(r, nu),
                support=(0.0, math.inf),
            )

    test_cases = (
        FormulaTestCase.value(params={"nu": 4.0, "r": 1.5, "d1": 0.5, "d2": 1.0}, x=2.0, c=0.5, expected=0.0),  # root
        # at nu = 2, F(u) = 1 - e^(-u/2), so F(3) - F(2) = e^-1 - e^-1.5, at c = 1, where u = x*r/(r + c) = 4.5*2/3
        FormulaTestCase.value(
            params={"nu": 2.0, "r": 2.0, "d1": 0.5, "d2": 1.0},
            x=4.5,
            c=1.0,
            expected=math.exp(-1.0) - math.exp(-1.5),
            rtol=1e-14,
        ),
        FormulaTestCase.invalid(params={"nu": -1.0, "r": 1.0, "d1": 0.5, "d2": 0.5}),  # nu <= 0
        FormulaTestCase.invalid(params={"nu": 2.0, "r": 1.0, "d1": 1.5, "d2": 0.5}),  # the lower bound below 0
        FormulaTestCase.invalid(
            params={"nu": 2.0, "r": 2000.0, "d1": 0.1, "d2": 0.1}
        ),  # the density at the root below 2^-1000
        FormulaTestCase.invalid(params={"nu": 4.0, "r": 1.5, "d1": 0.0, "d2": 1.0}),  # d1 <= 0
        # the lower bound rounds to the root
        FormulaTestCase.invalid(params={"nu": 4.0, "r": 1.5, "d1": 1e-20, "d2": 1.0}),
        # f is about -10^-302 at the lower bound, closer to 0 than 2^-1000
        FormulaTestCase.invalid(params={"nu": 300.0, "r": 1.1, "d1": 0.5, "d2": 0.5}),
        FormulaTestCase.interval_bounds(params={"nu": 2.0, "r": 1.0, "d1": 1.0, "d2": 1.5}, expected=(0.0, 2.5)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class ChiSquaredCDFPresentation(FormulaPresentation, formula=ChiSquaredCDF):
    """This class declares what a reader sees of `ChiSquaredCDF`."""

    param_presentations = (
        ParamPresentation(
            "nu",
            latex_symbol=r"\nu",
            meaning=(
                r"The degrees of freedom: next to the support's end $\fn{F}$ rises as $\x^{\param{nu}/2}$; the mean "
                r"lies at $\param{nu}$, and the CDF's rise narrows relative to it as $\param{nu}$ grows."
            ),
        ),
        *ROOT_AND_DISTANCE_PARAM_PRESENTATIONS,
    )
    definitions = (
        (r"\fn{F}(\x)", r"\frac{\gamma(\param{nu}/2, \x/2)}{\Gamma(\param{nu}/2)}"),
        (r"\tmp{u}", HALF_LINE_POSITION_LATEX),
    )
    expression = r"\fn{F}(\tmp{u}) - \fn{F}(\param{r})"
    interval = INTERVAL_AROUND_ROOT_LATEX
    summary = (
        r"The chi-squared CDF, which starts as a power of $\x$ and is skewed or nearly normal, depending on its "
        "degrees of freedom, shifted down by its value at the root."
    )
    notes = (
        r"$\fn{F}$ is the CDF of the chi-squared distribution, written with the lower incomplete gamma function "
        r"$\gamma$.",
        ROOT_MOVES_BY_C_NOTE,
        CDF_DIFFERENCE_NOTE,
        SHIFTS_OR_STRETCHES_X_NOTE,
        SHIFTS_OR_STRETCHES_X_OFFSET_NOTE,
        CDF_SUPPORT_END_NOTE,
        r"This CDF is the gamma CDF with shape $\param{nu}/2$ on an $\x$-axis scaled by 2; the chi-squared CDF has a "
        r"formula of its own because a reader looks for it by name.",
        r"Named case on the axis of $\param{nu}$: the exponential CDF at $\param{nu} = 2$.",
    )
    effect_of_c = ShiftsOrStretchesX()
