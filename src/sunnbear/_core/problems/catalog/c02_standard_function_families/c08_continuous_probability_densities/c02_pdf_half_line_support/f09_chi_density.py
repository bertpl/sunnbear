"""This formula is the chi density minus its value at the root, ``p(u) - p(r)``."""

import math

from sunnbear._core.problems.catalog.c02_standard_function_families.distribution_formula_helpers import (
    INTERVAL_AROUND_ROOT_LATEX,
    ROOT_AND_DISTANCE_PARAM_NAMES,
    ROOT_AND_DISTANCE_PARAM_PRESENTATIONS,
    ROOT_MOVES_BY_C_NOTE,
    SHIFTS_OR_STRETCHES_X_NOTE,
    SHIFTS_OR_STRETCHES_X_OFFSET_NOTE,
    SUPPORT_END_NOTE,
    DensityParamConditions,
    DensityPoleParamConditions,
    DensitySupportEndParamConditions,
    check_distribution_param_tuple_validity,
    density_difference,
    density_difference_off_support,
    interval_around_root,
    log_density_ratio_note,
    power_limit_at_end,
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
from sunnbear._core.utils.math_functions import chi_log_density, chi_log_density_ratio

from .helpers import half_line_recipes


class ChiDensityParamConditions(ParamConditionsEnum):
    """`ChiDensityParamConditions` holds the conditions on the parameters of `ChiDensity`."""

    K_IS_POSITIVE = r"$\param{k} > 0$"


class ChiDensity(Formula):
    """`ChiDensity` is ``p(u) - p(r)``, with ``p(u) = u^(k - 1)*exp(-u^2/2)``, the chi density.

    ``k`` is the degrees of freedom: next to the support's end, ``p`` behaves as ``u^(k - 1)``, and its tail is
    Gaussian. The category's docstring describes the form and the other parameters.
    """

    number = (2, 8, 2, 9)
    name = "Chi density"
    stable_id = "lamp5r6a"
    param_names = ("k", *ROOT_AND_DISTANCE_PARAM_NAMES)
    param_conditions = (
        ChiDensityParamConditions,
        DensityParamConditions,
        DensitySupportEndParamConditions,
        DensityPoleParamConditions,
    )

    @staticmethod
    def parametrized_fun(x: float, c: float, k: float, r: float, d1: float, d2: float) -> float:
        """Evaluate ``p(u) - p(r)`` as ``p(r)*expm1(D)``, and at or past the support's end from the limit of ``p``."""
        u, _, offset = shifted_or_stretched_position_and_offsets(x, c, r, math.inf)
        log_density_at_root = chi_log_density(r, k)
        if 0.0 < u < math.inf:
            return density_difference(
                log_density_at_root, chi_log_density(u, k), chi_log_density_ratio(u, offset, r, k)
            )
        else:
            # p tends to 0 at u = inf, which u reaches when x - c overflows
            return density_difference_off_support(u == 0.0, power_limit_at_end(k - 1.0), log_density_at_root)

    def interval_bounds(self, k: float, r: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[r - d1*r, r + d2*r]``."""
        return interval_around_root(r, d1, d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 2 recipes: 1 with the lower bound at the support's end, and 1 with it inside the support."""
        k_axis = ParamAxis("k", 0.0, 1.5, 0.05, ParamNotation.POW10, ParamRounding.NEAREST_INTEGER)
        return half_line_recipes(
            shape_axes_at_end=(k_axis,),
            shape_axes_inside=(k_axis,),
            n_tuples_at_end=200,
            n_tuples_inside=350,
            highest_log10_r_at_end=1.0,
            highest_log10_r_inside=1.5,
            remark_at_end="The flatter the density is there, the harder the test problems.",
            remark_inside="Roots far out in the right tail give the hardest test problems.",
        )

    def check_param_tuple_validity(self, k: float, r: float, d1: float, d2: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = ChiDensityParamConditions
        if not k > 0.0:
            return ParamTupleValidity.new_invalid(conditions.K_IS_POSITIVE)
        else:
            return check_distribution_param_tuple_validity(
                self._compiled_formula(),
                (k, r, d1, d2),
                interval=self.interval_bounds(k, r, d1, d2),
                log_density_at_root=chi_log_density(r, k),
                support=(0.0, math.inf),
                has_pole_at_lower_end=k < 1.0,
            )

    test_cases = (
        # the root
        FormulaTestCase.value(params={"k": 3.0, "r": 2.0, "d1": 0.5, "d2": 1.0}, x=2.5, c=0.5, expected=0.0),
        # p(3) - p(2) = 9*e^(-9/2) - 4*e^-2, at c = 2, where u = x*r/(r + c) = 12/4
        FormulaTestCase.value(
            params={"k": 3.0, "r": 2.0, "d1": 0.5, "d2": 1.0},
            x=6.0,
            c=2.0,
            expected=9.0 * math.exp(-4.5) - 4.0 * math.exp(-2.0),
            rtol=1e-14,
        ),
        # p(4) - p(2) = 16*e^-8 - 4*e^-2, at c = -1, where u = x - c
        FormulaTestCase.value(
            params={"k": 3.0, "r": 2.0, "d1": 0.5, "d2": 1.5},
            x=3.0,
            c=-1.0,
            expected=16.0 * math.exp(-8.0) - 4.0 * math.exp(-2.0),
            rtol=1e-14,
        ),
        FormulaTestCase.invalid(params={"k": -1.0, "r": 1.0, "d1": 0.5, "d2": 0.5}),  # k <= 0
        FormulaTestCase.invalid(params={"k": 0.5, "r": 1.0, "d1": 1.0, "d2": 1.0}),  # the bound on the pole at 0
        FormulaTestCase.invalid(params={"k": 3.0, "r": 0.5, "d1": 0.5, "d2": 8.0}),  # the 2nd root, near 2.6, inside
        # the level 10^4*e^-5000, below 2^-1000
        FormulaTestCase.invalid(params={"k": 3.0, "r": 100.0, "d1": 0.1, "d2": 0.1}),
        FormulaTestCase.invalid(params={"k": 3.0, "r": 2.0, "d1": 0.0, "d2": 1.0}),  # d1 <= 0
        # the lower bound lies outside the support
        FormulaTestCase.invalid(params={"k": 3.0, "r": 2.0, "d1": 2.0, "d2": 1.0}),
        # f is about -10^-304 at the upper bound, closer to 0 than 2^-1000
        FormulaTestCase.invalid(params={"k": 0.5, "r": 37.0, "d1": 0.5, "d2": 1e-09}),
        FormulaTestCase.interval_bounds(params={"k": 3.0, "r": 1.0, "d1": 1.0, "d2": 1.5}, expected=(0.0, 2.5)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class ChiDensityPresentation(FormulaPresentation, formula=ChiDensity):
    """This class declares what a reader sees of `ChiDensity`."""

    param_presentations = (
        ParamPresentation(
            "k",
            latex_symbol="k",
            meaning=(
                r"The degrees of freedom: next to the support's end $\fn{p}$ behaves as $\x^{\param{k} - 1}$; the "
                r"mode lies at $\sqrt{\param{k} - 1}$ for $\param{k} \ge 1$."
            ),
        ),
        *ROOT_AND_DISTANCE_PARAM_PRESENTATIONS,
    )
    definitions = (
        (r"\fn{p}(\x)", r"\x^{\param{k} - 1} e^{-\x^2/2}"),
        (r"\tmp{u}", HALF_LINE_POSITION_LATEX),
    )
    expression = r"\fn{p}(\tmp{u}) - \fn{p}(\param{r})"
    interval = INTERVAL_AROUND_ROOT_LATEX
    summary = (
        r"The chi density, the half-normal curve or a bell with a Gaussian tail by its degrees of freedom, shifted "
        r"down by its value at the root."
    )
    notes = (
        r"$\fn{p}$ is the density of the chi distribution without its normalizing constant $1 / \left(2^{\param{k}/2 - "
        r"1} \Gamma(\param{k}/2)\right)$.",
        ROOT_MOVES_BY_C_NOTE,
        log_density_ratio_note(
            r"(\param{k} - 1) \ln\left(1 + \frac{\Delta}{\param{r}}\right) - \frac{\Delta (2 \param{r} + \Delta)}{2}"
        ),
        SHIFTS_OR_STRETCHES_X_NOTE,
        SHIFTS_OR_STRETCHES_X_OFFSET_NOTE,
        SUPPORT_END_NOTE,
        r"Named cases on the axis of $\param{k}$, in both recipes: the half-normal density at $\param{k} = 1$, the "
        r"Rayleigh density at 2, and the Maxwell density at 3.",
        r"$\param{k}$ takes no values below 1: a number of degrees of freedom is at least 1, and the gamma density "
        r"already covers the pole that such a value would give at the support's end.",
        r"With the lower bound inside the support, $\param{r}$ ends at $10^{1.5}$, because the level "
        r"$\fn{p}(\param{r})$ falls below $2^{-1000}$ not much further out.",
    )
    effect_of_c = ShiftsOrStretchesX()
