"""This formula is the F distribution's CDF minus its value at the root, ``F(u) - F(r)``."""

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
    f_distribution_cdf,
    f_distribution_cdf_complement,
    f_distribution_cdf_difference,
    f_distribution_log_normalized_density,
)

from .helpers import (
    HARDER_WHEN_INTERVAL_EXTENDS_BEYOND_ROOT_REMARK,
    HARDER_WHEN_WIDER_OR_STEEPER_REMARK,
    HalfLineRecipeSpec,
    half_line_recipes,
)


class FCDFParamConditions(ParamConditionsEnum):
    """`FCDFParamConditions` holds the conditions on the parameters of `FCDF`."""

    NU1_AND_NU2_ARE_POSITIVE = r"$\param{nu1} > 0$ and $\param{nu2} > 0$"


class FCDF(Formula):
    """`FCDF` is ``F(u) - F(r)``, with ``F(u) = I_z(nu1/2, nu2/2)``, the F distribution's CDF.

    ``z`` is ``nu1*u/(nu1*u + nu2)``, ``I`` is the regularized incomplete beta function, and ``nu1`` and ``nu2`` are the
    degrees of freedom of the numerator and the denominator. The docstring of the category "Continuous cumulative
    distributions" describes the form and the other parameters.
    """

    number = (2, 9, 2, 5)
    name = "F CDF"
    stable_id = "yi34kuqn"
    param_names = ("nu1", "nu2", *ROOT_AND_DISTANCE_PARAM_NAMES)
    param_conditions = (FCDFParamConditions, CDFParamConditions, CDFSupportEndParamConditions)

    @staticmethod
    def parametrized_fun(x: float, c: float, nu1: float, nu2: float, r: float, d1: float, d2: float) -> float:
        """Evaluate ``F(u) - F(r)`` with `f_distribution_cdf_difference`.

        Where ``u <= 0`` or ``u`` is infinite, ``F(u)`` is 0 or 1.
        """
        u, _, offset = shifted_or_stretched_position_and_offsets(x, c, r, math.inf)
        if 0.0 < u < math.inf:
            return f_distribution_cdf_difference(u, offset, r, nu1, nu2)
        elif u <= 0.0:
            return -f_distribution_cdf(r, nu1, nu2)
        else:
            return f_distribution_cdf_complement(r, nu1, nu2)

    def interval_bounds(self, nu1: float, nu2: float, r: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[r - d1*r, r + d2*r]``."""
        return interval_around_root(r, d1, d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the 4 recipes of the module `helpers`; the step recipe's ``r`` lies near 1, where the CDF rises."""
        nu1_axis = ParamAxis("nu1", 0.0, 2.0, 0.05, ParamNotation.POW10, ParamRounding.NEAREST_INTEGER)
        nu2_axis = ParamAxis("nu2", 0.0, 2.0, 0.05, ParamNotation.POW10, ParamRounding.NEAREST_INTEGER)
        return half_line_recipes(
            body=HalfLineRecipeSpec(
                shape_axes=(
                    ParamAxis("nu1", 0.0, 1.75, 0.25, ParamNotation.POW10, ParamRounding.NEAREST_INTEGER),
                    ParamAxis("nu2", 0.0, 1.75, 0.25, ParamNotation.POW10, ParamRounding.NEAREST_INTEGER),
                ),
                log10_range_of_r=(-1.5, 1.0),
                n_tuples=41,
                log10_step_of_r=0.25,
            ),
            lower_tail=HalfLineRecipeSpec(
                shape_axes=(
                    ParamAxis("nu1", 0.3, 2.0, 0.05, ParamNotation.POW10, ParamRounding.NEAREST_INTEGER),
                    nu2_axis,
                ),
                log10_range_of_r=(-3.0, -0.2),
                n_tuples=120,
            ),
            upper_tail=HalfLineRecipeSpec(
                shape_axes=(nu1_axis, nu2_axis),
                log10_range_of_r=(0.2, 3.0),
                n_tuples=120,
                remark=HARDER_WHEN_INTERVAL_EXTENDS_BEYOND_ROOT_REMARK,
            ),
            step=HalfLineRecipeSpec(
                shape_axes=(
                    ParamAxis("nu1", 1.5, 3.0, 0.05, ParamNotation.POW10, ParamRounding.NEAREST_INTEGER),
                    ParamAxis("nu2", 1.5, 3.0, 0.05, ParamNotation.POW10, ParamRounding.NEAREST_INTEGER),
                ),
                log10_range_of_r=(-0.3, 0.3),
                n_tuples=127,
                remark=HARDER_WHEN_WIDER_OR_STEEPER_REMARK,
            ),
        )

    def check_param_tuple_validity(self, nu1: float, nu2: float, r: float, d1: float, d2: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = FCDFParamConditions
        if not (nu1 > 0.0 and nu2 > 0.0):
            return ParamTupleValidity.new_invalid(conditions.NU1_AND_NU2_ARE_POSITIVE)
        else:
            return check_distribution_param_tuple_validity(
                self._compiled_formula(),
                (nu1, nu2, r, d1, d2),
                interval=self.interval_bounds(nu1, nu2, r, d1, d2),
                is_cdf=True,
                log_density_at_root=f_distribution_log_normalized_density(r, nu1, nu2),
                support=(0.0, math.inf),
            )

    test_cases = (
        FormulaTestCase.value(
            params={"nu1": 4.0, "nu2": 6.0, "r": 1.5, "d1": 0.5, "d2": 1.0}, x=2.0, c=0.5, expected=0.0
        ),  # the root
        # at nu1 = nu2 = 2, F(u) = u/(1 + u), so F(3) - F(1) = 1/4, at c = 1, where u = x*r/(r + c) = 6*1/2
        FormulaTestCase.value(
            params={"nu1": 2.0, "nu2": 2.0, "r": 1.0, "d1": 0.5, "d2": 3.0}, x=6.0, c=1.0, expected=0.25, rtol=1e-14
        ),
        FormulaTestCase.invalid(params={"nu1": 0.0, "nu2": 2.0, "r": 1.0, "d1": 0.5, "d2": 0.5}),  # nu1 <= 0
        # the lower bound below 0
        FormulaTestCase.invalid(params={"nu1": 2.0, "nu2": 2.0, "r": 1.0, "d1": 1.5, "d2": 0.5}),
        # the density at the root below 2^-1000
        FormulaTestCase.invalid(params={"nu1": 1000.0, "nu2": 1000.0, "r": 100.0, "d1": 0.1, "d2": 0.1}),
        FormulaTestCase.invalid(params={"nu1": 4.0, "nu2": 6.0, "r": 1.5, "d1": 0.0, "d2": 1.0}),  # d1 <= 0
        # the lower bound rounds to the root
        FormulaTestCase.invalid(params={"nu1": 4.0, "nu2": 6.0, "r": 1.5, "d1": 1e-20, "d2": 1.0}),
        # f is about -2*10^-302 at the lower bound and 3*10^-302 at the upper bound, closer to 0 than 2^-1000
        FormulaTestCase.invalid(params={"nu1": 4.0, "nu2": 6.0, "r": 1e-151, "d1": 0.5, "d2": 0.5}),
        FormulaTestCase.interval_bounds(
            params={"nu1": 2.0, "nu2": 2.0, "r": 1.0, "d1": 1.0, "d2": 1.5}, expected=(0.0, 2.5)
        ),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class FCDFPresentation(FormulaPresentation, formula=FCDF):
    """This class declares what a reader sees of `FCDF`."""

    param_presentations = (
        ParamPresentation(
            "nu1",
            latex_symbol=r"\nu_1",
            meaning=(
                r"The numerator's degrees of freedom: next to the support's end $\fn{F}$ rises as "
                r"$\x^{\param{nu1}/2}$."
            ),
        ),
        ParamPresentation(
            "nu2",
            latex_symbol=r"\nu_2",
            meaning=r"The denominator's degrees of freedom: $1 - \fn{F}$ falls as $\x^{-\param{nu2}/2}$.",
        ),
        *ROOT_AND_DISTANCE_PARAM_PRESENTATIONS,
    )
    definitions = (
        (
            r"\fn{F}(\x)",
            r"I_{\param{nu1} \x / (\param{nu1} \x + \param{nu2})}\left(\frac{\param{nu1}}{2}, "
            r"\frac{\param{nu2}}{2}\right)",
        ),
        (r"\tmp{u}", HALF_LINE_POSITION_LATEX),
    )
    expression = r"\fn{F}(\tmp{u}) - \fn{F}(\param{r})"
    interval = INTERVAL_AROUND_ROOT_LATEX
    summary = (
        r"The CDF of the F distribution, which starts as a power of $\x$, ends in a power tail and steepens around 1 "
        "as both degrees of freedom grow, shifted down by its value at the root."
    )
    notes = (
        r"$\fn{F}$ is the CDF of the F distribution, written with the regularized incomplete beta function $I$.",
        ROOT_MOVES_BY_C_NOTE,
        CDF_DIFFERENCE_NOTE,
        SHIFTS_OR_STRETCHES_X_NOTE,
        SHIFTS_OR_STRETCHES_X_OFFSET_NOTE,
        CDF_SUPPORT_END_NOTE,
        r"Statistics references often write the degrees of freedom $\param{nu1}$ and $\param{nu2}$ as $d_1$ and $d_2$; "
        r"this formula uses $\param{d1}$ and $\param{d2}$ for the distances from the root to the bounds.",
    )
    effect_of_c = ShiftsOrStretchesX()
