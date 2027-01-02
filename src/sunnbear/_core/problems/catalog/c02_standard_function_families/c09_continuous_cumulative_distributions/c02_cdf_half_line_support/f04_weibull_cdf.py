"""This formula is the Weibull CDF minus its value at the root, ``F(u) - F(r)``, with ``F(u) = 1 - exp(-u^k)``."""

import math

from sunnbear._core.problems.catalog.c02_standard_function_families.distribution_formula_helpers import (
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
    weibull_cdf,
    weibull_cdf_complement,
    weibull_cdf_difference,
    weibull_log_normalized_density,
)

from .helpers import HARDER_WHEN_WIDER_OR_STEEPER_REMARK, HalfLineRecipeSpec, half_line_recipes


class WeibullCDFParamConditions(ParamConditionsEnum):
    """`WeibullCDFParamConditions` holds the conditions on the parameters of `WeibullCDF`."""

    K_IS_POSITIVE = r"$\param{k} > 0$"


class WeibullCDF(Formula):
    """`WeibullCDF` is ``F(u) - F(r)``, with ``F(u) = 1 - exp(-u^k)``, the Weibull CDF.

    ``k`` is the shape. ``F(u) - F(r)`` is computed by an exact identity, ``exp(-r^k)*(1 - exp(-(u^k - r^k)))``, in
    which no 2 nearly equal values are subtracted. A valid tuple's density of at least ``2^-1000`` at the root keeps
    ``r^k`` below about 705, so the identity does not overflow below the root. The docstring of the category "Continuous
    cumulative distributions" describes the form and the other parameters.
    """

    number = (2, 9, 2, 4)
    name = "Weibull CDF"
    stable_id = "yy12tjid"
    param_names = ("k", *ROOT_AND_DISTANCE_PARAM_NAMES)
    param_conditions = (WeibullCDFParamConditions, CDFParamConditions, CDFSupportEndParamConditions)

    @staticmethod
    def parametrized_fun(x: float, c: float, k: float, r: float, d1: float, d2: float) -> float:
        """Evaluate ``F(u) - F(r)`` with `weibull_cdf_difference`.

        Where ``u <= 0`` or ``u`` is infinite, ``F(u)`` is 0 or 1.
        """
        u, _, offset = shifted_or_stretched_position_and_offsets(x, c, r, math.inf)
        if 0.0 < u < math.inf:
            return weibull_cdf_difference(u, offset, r, k)
        elif u <= 0.0:
            return -weibull_cdf(r, k)
        else:
            return weibull_cdf_complement(r, k)

    def interval_bounds(self, k: float, r: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[r - d1*r, r + d2*r]``."""
        return interval_around_root(r, d1, d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the 4 recipes of the module `helpers`; the step recipe's large ``k`` needs a fine step of ``r``."""
        return half_line_recipes(
            body=HalfLineRecipeSpec(
                shape_axes=(ParamAxis("k", -1.0, 3.0, 0.25, ParamNotation.POW2),),
                log10_range_of_r=(-1.5, 0.3),
                n_tuples=31,
                remark="By far the hardest test problems have their root far out in the right tail.",
            ),
            lower_tail=HalfLineRecipeSpec(
                shape_axes=(ParamAxis("k", 0.0, 4.0, 0.1, ParamNotation.POW2),),
                log10_range_of_r=(-3.0, -0.2),
                n_tuples=100,
            ),
            upper_tail=HalfLineRecipeSpec(
                shape_axes=(ParamAxis("k", -1.0, 3.0, 0.1, ParamNotation.POW2),),
                log10_range_of_r=(0.0, 2.5),
                n_tuples=100,
            ),
            step=HalfLineRecipeSpec(
                shape_axes=(ParamAxis("k", 3.0, 7.0, 0.1, ParamNotation.POW2),),
                log10_range_of_r=(-0.16, 0.06),
                n_tuples=125,
                log10_step_of_r=0.002,
                remark=HARDER_WHEN_WIDER_OR_STEEPER_REMARK,
            ),
        )

    def check_param_tuple_validity(self, k: float, r: float, d1: float, d2: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = WeibullCDFParamConditions
        if not k > 0.0:
            return ParamTupleValidity.new_invalid(conditions.K_IS_POSITIVE)
        else:
            return check_distribution_param_tuple_validity(
                self._compiled_formula(),
                (k, r, d1, d2),
                interval=self.interval_bounds(k, r, d1, d2),
                is_cdf=True,
                log_density_at_root=weibull_log_normalized_density(r, k),
                support=(0.0, math.inf),
            )

    test_cases = (
        FormulaTestCase.value(params={"k": 2.0, "r": 1.5, "d1": 0.5, "d2": 1.0}, x=2.0, c=0.5, expected=0.0),  # root
        # F(2) - F(1) = e^-1 - e^-4 at k = 2, at c = 1, where u = x*r/(r + c) = 4*1/2
        FormulaTestCase.value(
            params={"k": 2.0, "r": 1.0, "d1": 0.5, "d2": 2.0},
            x=4.0,
            c=1.0,
            expected=math.exp(-1.0) - math.exp(-4.0),
            rtol=1e-14,
        ),
        FormulaTestCase.invalid(params={"k": 0.0, "r": 1.0, "d1": 0.5, "d2": 0.5}),  # k <= 0
        FormulaTestCase.invalid(params={"k": 2.0, "r": 1.0, "d1": 1.5, "d2": 0.5}),  # the lower bound below 0
        FormulaTestCase.invalid(
            params={"k": 2.0, "r": 30.0, "d1": 0.1, "d2": 0.1}
        ),  # the density at the root below 2^-1000
        FormulaTestCase.invalid(params={"k": 2.0, "r": 1.5, "d1": 0.0, "d2": 1.0}),  # d1 <= 0
        # the lower bound rounds to the root
        FormulaTestCase.invalid(params={"k": 2.0, "r": 1.5, "d1": 1e-20, "d2": 1.0}),
        # f is about -8*10^-303 at the lower bound and 10^-302 at the upper bound, closer to 0 than 2^-1000
        FormulaTestCase.invalid(params={"k": 2.0, "r": 1e-151, "d1": 0.5, "d2": 0.5}),
        FormulaTestCase.interval_bounds(params={"k": 2.0, "r": 1.0, "d1": 1.0, "d2": 1.5}, expected=(0.0, 2.5)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class WeibullCDFPresentation(FormulaPresentation, formula=WeibullCDF):
    """This class declares what a reader sees of `WeibullCDF`."""

    param_presentations = (
        ParamPresentation(
            "k",
            latex_symbol="k",
            meaning=(
                r"The shape: next to the support's end $\fn{F}$ rises as $\x^{\param{k}}$; the CDF's rise around 1 "
                r"narrows as $\param{k}$ grows."
            ),
        ),
        *ROOT_AND_DISTANCE_PARAM_PRESENTATIONS,
    )
    definitions = (
        (r"\fn{F}(\x)", r"1 - e^{-\x^{\param{k}}}"),
        (r"\tmp{u}", HALF_LINE_POSITION_LATEX),
    )
    expression = r"\fn{F}(\tmp{u}) - \fn{F}(\param{r})"
    interval = INTERVAL_AROUND_ROOT_LATEX
    summary = (
        r"The Weibull CDF, which starts as a power of $\x$ and steepens around 1 as its shape parameter grows, "
        "shifted down by its value at the root."
    )
    notes = (
        r"$\fn{F}$ is the CDF of the Weibull distribution with scale 1.",
        ROOT_MOVES_BY_C_NOTE,
        SHIFTS_OR_STRETCHES_X_NOTE,
        SHIFTS_OR_STRETCHES_X_OFFSET_NOTE,
        r"$f$ is computed as $$e^{-\param{r}^{\param{k}}} \left(1 - e^{-(\tmp{u}^{\param{k}} - "
        r"\param{r}^{\param{k}})}\right),$$ in which no 2 nearly equal values are subtracted. $\tmp{u}^{\param{k}} - "
        r"\param{r}^{\param{k}}$ is written as $\param{r}^{\param{k}} (e^{\param{k} v} - 1)$, with $v = \ln(1 + \Delta "
        r"/ \param{r})$, which keeps full precision next to the root; where $\param{k} v > \ln(2)$, the 2 powers are "
        r"subtracted.",
        CDF_SUPPORT_END_NOTE,
        r"Named cases on the axis of $\param{k}$: the exponential CDF at $\param{k} = 1$, the Rayleigh CDF at "
        r"$\param{k} = 2$.",
    )
    effect_of_c = ShiftsOrStretchesX()
