"""This formula is the gamma CDF minus its value at the root, ``F(u) - F(r)``, with ``F(u) = P(k, u)``."""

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
    ParamTupleValidity,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsOrStretchesX
from sunnbear._core.utils.math_functions import (
    gamma_cdf,
    gamma_cdf_complement,
    gamma_cdf_difference,
    gamma_log_normalized_density,
)

from .helpers import HalfLineRecipeSpec, half_line_recipes


class GammaCDFParamConditions(ParamConditionsEnum):
    """`GammaCDFParamConditions` holds the conditions on the parameters of `GammaCDF`."""

    K_IS_POSITIVE = r"$\param{k} > 0$"


class GammaCDF(Formula):
    """`GammaCDF` is ``F(u) - F(r)``, with ``F(u) = P(k, u)``, the gamma CDF.

    ``P`` is the regularized lower incomplete gamma function and ``k`` the shape. The docstring of the category
    "Continuous cumulative distributions" describes the form and the other parameters.
    """

    number = (2, 9, 2, 1)
    name = "Gamma CDF"
    stable_id = "j4r4i4j2"
    param_names = ("k", *ROOT_AND_DISTANCE_PARAM_NAMES)
    param_conditions = (GammaCDFParamConditions, CDFParamConditions, CDFSupportEndParamConditions)

    @staticmethod
    def parametrized_fun(x: float, c: float, k: float, r: float, d1: float, d2: float) -> float:
        """Evaluate ``F(u) - F(r)`` with `gamma_cdf_difference`.

        Where ``u <= 0`` or ``u`` is infinite, ``F(u)`` is 0 or 1.
        """
        u, _, offset = shifted_or_stretched_position_and_offsets(x, c, r, math.inf)
        if 0.0 < u < math.inf:
            return gamma_cdf_difference(u, offset, r, k)
        elif u <= 0.0:
            return -gamma_cdf(r, k)
        else:
            return gamma_cdf_complement(r, k)

    def interval_bounds(self, k: float, r: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[r - d1*r, r + d2*r]``."""
        return interval_around_root(r, d1, d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the 4 recipes of the module `helpers`, with ranges of ``r`` that follow the rise as ``k`` moves it."""
        return half_line_recipes(
            body=HalfLineRecipeSpec(
                shape_axes=(ParamAxis("k", -2.0, 3.0, 0.5, ParamNotation.POW2),),
                log10_range_of_r=(-2.0, 1.2),
                n_tuples=31,
            ),
            lower_tail=HalfLineRecipeSpec(
                shape_axes=(ParamAxis("k", 1.0, 6.0, 0.1, ParamNotation.POW2),),
                log10_range_of_r=(-2.0, 1.7),
                n_tuples=100,
            ),
            upper_tail=HalfLineRecipeSpec(
                shape_axes=(ParamAxis("k", -2.0, 4.0, 0.1, ParamNotation.POW2),),
                log10_range_of_r=(0.5, 2.8),
                n_tuples=100,
            ),
            step=HalfLineRecipeSpec(
                shape_axes=(ParamAxis("k", 3.0, 6.0, 0.1, ParamNotation.POW2),),
                log10_range_of_r=(0.6, 1.85),
                n_tuples=140,
            ),
        )

    def check_param_tuple_validity(self, k: float, r: float, d1: float, d2: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = GammaCDFParamConditions
        if not k > 0.0:
            return ParamTupleValidity.new_invalid(conditions.K_IS_POSITIVE)
        else:
            return check_distribution_param_tuple_validity(
                self._compiled_formula(),
                (k, r, d1, d2),
                interval=self.interval_bounds(k, r, d1, d2),
                is_cdf=True,
                log_density_at_root=gamma_log_normalized_density(r, k),
                support=(0.0, math.inf),
            )

    test_cases = (
        FormulaTestCase.value(params={"k": 2.0, "r": 1.5, "d1": 0.5, "d2": 1.0}, x=2.0, c=0.5, expected=0.0),  # root
        # at k = 1, F(u) = 1 - e^-u, so F(3) - F(2) = e^-2 - e^-3, at c = 1, where u = x*r/(r + c) = 4.5*2/3
        FormulaTestCase.value(
            params={"k": 1.0, "r": 2.0, "d1": 0.5, "d2": 1.0},
            x=4.5,
            c=1.0,
            expected=math.exp(-2.0) - math.exp(-3.0),
            rtol=1e-14,
        ),
        # F(1) - F(2) = e^-2 - e^-1 at k = 1, at c = -1, where u = x - c
        FormulaTestCase.value(
            params={"k": 1.0, "r": 2.0, "d1": 0.5, "d2": 1.0},
            x=0.0,
            c=-1.0,
            expected=math.exp(-2.0) - math.exp(-1.0),
            rtol=1e-14,
        ),
        FormulaTestCase.invalid(params={"k": -1.0, "r": 1.0, "d1": 0.5, "d2": 0.5}),  # k <= 0
        FormulaTestCase.invalid(params={"k": 2.0, "r": 1.0, "d1": 1.5, "d2": 0.5}),  # the lower bound below 0
        FormulaTestCase.invalid(
            params={"k": 2.0, "r": 1000.0, "d1": 0.1, "d2": 0.1}
        ),  # the density at the root below 2^-1000
        FormulaTestCase.invalid(params={"k": 2.0, "r": 1.5, "d1": 0.0, "d2": 1.0}),  # d1 <= 0
        # the lower bound rounds to the root
        FormulaTestCase.invalid(params={"k": 2.0, "r": 1.5, "d1": 1e-20, "d2": 1.0}),
        # f is about -4*10^-303 at the lower bound and 6*10^-303 at the upper bound, closer to 0 than 2^-1000
        FormulaTestCase.invalid(params={"k": 2.0, "r": 1e-151, "d1": 0.5, "d2": 0.5}),
        FormulaTestCase.interval_bounds(params={"k": 2.0, "r": 1.0, "d1": 1.0, "d2": 1.5}, expected=(0.0, 2.5)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class GammaCDFPresentation(FormulaPresentation, formula=GammaCDF):
    """This class declares what a reader sees of `GammaCDF`."""

    param_presentations = (
        ParamPresentation(
            "k",
            latex_symbol="k",
            meaning=(
                r"The shape: next to the support's end $\fn{F}$ rises as $\x^{\param{k}}$; the mean lies at "
                r"$\param{k}$, and the CDF's rise narrows relative to it as $\param{k}$ grows."
            ),
        ),
        *ROOT_AND_DISTANCE_PARAM_PRESENTATIONS,
    )
    definitions = (
        (r"\fn{F}(\x)", r"\frac{\gamma(\param{k}, \x)}{\Gamma(\param{k})}"),
        (r"\tmp{u}", HALF_LINE_POSITION_LATEX),
    )
    expression = r"\fn{F}(\tmp{u}) - \fn{F}(\param{r})"
    interval = INTERVAL_AROUND_ROOT_LATEX
    summary = (
        r"The gamma CDF, which starts as a power of $\x$ and is skewed or nearly normal, depending on its shape "
        "parameter, shifted down by its value at the root."
    )
    notes = (
        r"$\fn{F}$ is the CDF of the gamma distribution, written with the lower incomplete gamma function $\gamma$.",
        ROOT_MOVES_BY_C_NOTE,
        CDF_DIFFERENCE_NOTE,
        SHIFTS_OR_STRETCHES_X_NOTE,
        SHIFTS_OR_STRETCHES_X_OFFSET_NOTE,
        CDF_SUPPORT_END_NOTE,
        r"Named case on the axis of $\param{k}$: the exponential CDF at $\param{k} = 1$.",
    )
    effect_of_c = ShiftsOrStretchesX()
