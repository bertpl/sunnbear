"""This formula is the inverse gamma CDF minus its value at the root, ``F(u) - F(r)``, with ``F(u) = Q(alpha, 1/u)``."""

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
    inverse_gamma_cdf,
    inverse_gamma_cdf_complement,
    inverse_gamma_cdf_difference,
    inverse_gamma_log_normalized_density,
)

from .helpers import (
    HARDER_FURTHER_OUT_REMARK,
    HARDER_WHEN_INTERVAL_EXTENDS_BEYOND_ROOT_REMARK,
    HalfLineRecipeSpec,
    half_line_recipes,
)


class InverseGammaCDFParamConditions(ParamConditionsEnum):
    """`InverseGammaCDFParamConditions` holds the conditions on the parameters of `InverseGammaCDF`."""

    ALPHA_IS_POSITIVE = r"$\param{alpha} > 0$"


class InverseGammaCDF(Formula):
    """`InverseGammaCDF` is ``F(u) - F(r)``, with ``F(u) = Q(alpha, 1/u)``, the inverse gamma CDF.

    ``Q`` is the regularized upper incomplete gamma function and ``alpha`` the shape. The docstring of the category
    "Continuous cumulative distributions" describes the form and the other parameters.
    """

    number = (2, 9, 2, 7)
    name = "Inverse gamma CDF"
    stable_id = "frddju81"
    param_names = ("alpha", *ROOT_AND_DISTANCE_PARAM_NAMES)
    param_conditions = (InverseGammaCDFParamConditions, CDFParamConditions, CDFSupportEndParamConditions)

    @staticmethod
    def parametrized_fun(x: float, c: float, alpha: float, r: float, d1: float, d2: float) -> float:
        """Evaluate ``F(u) - F(r)`` with `inverse_gamma_cdf_difference`.

        Where ``u <= 0`` or ``u`` is infinite, ``F(u)`` is 0 or 1.
        """
        u, _, offset = shifted_or_stretched_position_and_offsets(x, c, r, math.inf)
        if 0.0 < u < math.inf:
            return inverse_gamma_cdf_difference(u, offset, r, alpha)
        elif u <= 0.0:
            return -inverse_gamma_cdf(r, alpha)
        else:
            return inverse_gamma_cdf_complement(r, alpha)

    def interval_bounds(self, alpha: float, r: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[r - d1*r, r + d2*r]``."""
        return interval_around_root(r, d1, d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the 4 recipes of the module `helpers`, with ranges of ``r`` that follow the rise of the CDF."""
        return half_line_recipes(
            body=HalfLineRecipeSpec(
                shape_axes=(ParamAxis("alpha", -1.0, 3.0, 0.25, ParamNotation.POW2),),
                log10_range_of_r=(-1.5, 1.5),
                n_tuples=31,
            ),
            lower_tail=HalfLineRecipeSpec(
                shape_axes=(ParamAxis("alpha", -1.0, 5.0, 0.1, ParamNotation.POW2),),
                log10_range_of_r=(-2.8, -0.8),
                n_tuples=100,
                remark=HARDER_FURTHER_OUT_REMARK,
            ),
            upper_tail=HalfLineRecipeSpec(
                shape_axes=(ParamAxis("alpha", -1.0, 4.0, 0.1, ParamNotation.POW2),),
                log10_range_of_r=(0.0, 3.0),
                n_tuples=100,
                remark=HARDER_WHEN_INTERVAL_EXTENDS_BEYOND_ROOT_REMARK,
            ),
            step=HalfLineRecipeSpec(
                shape_axes=(ParamAxis("alpha", 4.0, 7.0, 0.1, ParamNotation.POW2),),
                log10_range_of_r=(-2.2, -1.1),
                n_tuples=125,
            ),
        )

    def check_param_tuple_validity(self, alpha: float, r: float, d1: float, d2: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = InverseGammaCDFParamConditions
        if not alpha > 0.0:
            return ParamTupleValidity.new_invalid(conditions.ALPHA_IS_POSITIVE)
        else:
            return check_distribution_param_tuple_validity(
                self._compiled_formula(),
                (alpha, r, d1, d2),
                interval=self.interval_bounds(alpha, r, d1, d2),
                is_cdf=True,
                log_density_at_root=inverse_gamma_log_normalized_density(r, alpha),
                support=(0.0, math.inf),
            )

    test_cases = (
        FormulaTestCase.value(params={"alpha": 2.0, "r": 1.5, "d1": 0.5, "d2": 1.0}, x=2.0, c=0.5, expected=0.0),
        # at alpha = 1, F(u) = e^(-1/u), so F(2) - F(1) = e^-0.5 - e^-1, at c = 1, where u = x*r/(r + c) = 4*1/2
        FormulaTestCase.value(
            params={"alpha": 1.0, "r": 1.0, "d1": 0.5, "d2": 2.0},
            x=4.0,
            c=1.0,
            expected=math.exp(-0.5) - math.exp(-1.0),
            rtol=1e-14,
        ),
        FormulaTestCase.invalid(params={"alpha": 0.0, "r": 1.0, "d1": 0.5, "d2": 0.5}),  # alpha <= 0
        FormulaTestCase.invalid(params={"alpha": 1.0, "r": 1.0, "d1": 1.5, "d2": 0.5}),  # the lower bound below 0
        FormulaTestCase.invalid(
            params={"alpha": 1.0, "r": 0.001, "d1": 0.1, "d2": 0.1}
        ),  # the density at the root below 2^-1000
        FormulaTestCase.invalid(params={"alpha": 2.0, "r": 1.5, "d1": 0.0, "d2": 1.0}),  # d1 <= 0
        # the lower bound rounds to the root
        FormulaTestCase.invalid(params={"alpha": 2.0, "r": 1.5, "d1": 1e-20, "d2": 1.0}),
        # f is about -10^-303 at the lower bound, closer to 0 than 2^-1000
        FormulaTestCase.invalid(params={"alpha": 2.0, "r": 0.00142, "d1": 0.5, "d2": 0.5}),
        FormulaTestCase.interval_bounds(params={"alpha": 1.0, "r": 1.0, "d1": 1.0, "d2": 1.5}, expected=(0.0, 2.5)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class InverseGammaCDFPresentation(FormulaPresentation, formula=InverseGammaCDF):
    """This class declares what a reader sees of `InverseGammaCDF`."""

    param_presentations = (
        ParamPresentation(
            "alpha",
            latex_symbol=r"\alpha",
            meaning=(
                r"The shape: $1 - \fn{F}$ falls as $\x^{-\param{alpha}}$; the rise lies near "
                r"$1 / \param{alpha}$ and narrows relative to it as $\param{alpha}$ grows."
            ),
        ),
        *ROOT_AND_DISTANCE_PARAM_PRESENTATIONS,
    )
    definitions = (
        (r"\fn{F}(\x)", r"\frac{\Gamma(\param{alpha}, 1/\x)}{\Gamma(\param{alpha})}"),
        (r"\tmp{u}", HALF_LINE_POSITION_LATEX),
    )
    expression = r"\fn{F}(\tmp{u}) - \fn{F}(\param{r})"
    interval = INTERVAL_AROUND_ROOT_LATEX
    summary = (
        "The inverse gamma CDF, which is flat to all orders at the support's end and ends in a power tail, shifted "
        "down by its value at the root."
    )
    notes = (
        r"$\fn{F}$ is the CDF of the inverse gamma distribution, written with the upper incomplete gamma function "
        r"$\Gamma(\param{alpha}, \x)$.",
        ROOT_MOVES_BY_C_NOTE,
        CDF_DIFFERENCE_NOTE,
        SHIFTS_OR_STRETCHES_X_NOTE,
        SHIFTS_OR_STRETCHES_X_OFFSET_NOTE,
        CDF_SUPPORT_END_NOTE,
        r"Named case on the axis of $\param{alpha}$: the Lévy CDF at $\param{alpha} = 1/2$, up to a rescaling of $\x$.",
    )
    effect_of_c = ShiftsOrStretchesX()
