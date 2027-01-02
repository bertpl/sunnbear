"""This formula is the chi-squared density minus its value at the root, ``p(u) - p(r)``."""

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
from sunnbear._core.utils.math_functions import chi_squared_log_density, chi_squared_log_density_ratio

from .helpers import REMARK_AT_END_OF_DENSITY_WITH_POLES, REMARK_INSIDE_OF_DENSITY_WITH_POLES, half_line_recipes


class ChiSquaredDensityParamConditions(ParamConditionsEnum):
    """`ChiSquaredDensityParamConditions` holds the conditions on the parameters of `ChiSquaredDensity`."""

    NU_IS_POSITIVE = r"$\param{nu} > 0$"


class ChiSquaredDensity(Formula):
    """`ChiSquaredDensity` is ``p(u) - p(r)``, with ``p(u) = u^(nu/2 - 1)*exp(-u/2)``, the chi-squared density.

    ``nu`` is the degrees of freedom: next to the support's end, ``p`` behaves as ``u^(nu/2 - 1)``, a pole for
    ``nu < 2``. The category's docstring describes the form and the other parameters.
    """

    number = (2, 8, 2, 2)
    name = "Chi-squared density"
    stable_id = "zvddnqk0"
    param_names = ("nu", *ROOT_AND_DISTANCE_PARAM_NAMES)
    param_conditions = (
        ChiSquaredDensityParamConditions,
        DensityParamConditions,
        DensitySupportEndParamConditions,
        DensityPoleParamConditions,
    )

    @staticmethod
    def parametrized_fun(x: float, c: float, nu: float, r: float, d1: float, d2: float) -> float:
        """Evaluate ``p(u) - p(r)`` as ``p(r)*expm1(D)``, and at or past the support's end from the limit of ``p``."""
        u, _, offset = shifted_or_stretched_position_and_offsets(x, c, r, math.inf)
        log_density_at_root = chi_squared_log_density(r, nu)
        if 0.0 < u < math.inf:
            return density_difference(
                log_density_at_root, chi_squared_log_density(u, nu), chi_squared_log_density_ratio(u, offset, r, nu)
            )
        else:
            # p tends to 0 at u = inf, which u reaches when x - c overflows
            return density_difference_off_support(u == 0.0, power_limit_at_end(0.5 * nu - 1.0), log_density_at_root)

    def interval_bounds(self, nu: float, r: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[r - d1*r, r + d2*r]``."""
        return interval_around_root(r, d1, d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 2 recipes: 1 with the lower bound at the support's end, and 1 with it inside the support.

        With the bound at the support's end, ``nu`` starts at 2, so that the density has no pole on the bound.
        """
        return half_line_recipes(
            shape_axes_at_end=(ParamAxis("nu", 0.3, 2.0, 0.05, ParamNotation.POW10, ParamRounding.NEAREST_INTEGER),),
            shape_axes_inside=(ParamAxis("nu", 0.0, 2.0, 0.05, ParamNotation.POW10, ParamRounding.NEAREST_INTEGER),),
            n_tuples_at_end=90,
            n_tuples_inside=200,
            highest_log10_r_at_end=1.5,
            remark_at_end=REMARK_AT_END_OF_DENSITY_WITH_POLES,
            remark_inside=REMARK_INSIDE_OF_DENSITY_WITH_POLES,
        )

    def check_param_tuple_validity(self, nu: float, r: float, d1: float, d2: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = ChiSquaredDensityParamConditions
        if not nu > 0.0:
            return ParamTupleValidity.new_invalid(conditions.NU_IS_POSITIVE)
        else:
            return check_distribution_param_tuple_validity(
                self._compiled_formula(),
                (nu, r, d1, d2),
                interval=self.interval_bounds(nu, r, d1, d2),
                log_density_at_root=chi_squared_log_density(r, nu),
                support=(0.0, math.inf),
                has_pole_at_lower_end=nu < 2.0,
            )

    test_cases = (
        FormulaTestCase.value(params={"nu": 4.0, "r": 1.5, "d1": 0.5, "d2": 0.5}, x=2.0, c=0.5, expected=0.0),  # root
        # p(2) - p(1) = 2*e^-1 - e^-1/2, at c = 1, where u = x*r/(r + c) = 4/2
        FormulaTestCase.value(
            params={"nu": 4.0, "r": 1.0, "d1": 0.5, "d2": 1.0},
            x=4.0,
            c=1.0,
            expected=2.0 * math.exp(-1.0) - math.exp(-0.5),
            rtol=1e-14,
        ),
        # p(3) - p(1) = 3*e^-3/2 - e^-1/2, at c = -1, where u = x - c
        FormulaTestCase.value(
            params={"nu": 4.0, "r": 1.0, "d1": 0.5, "d2": 1.0},
            x=2.0,
            c=-1.0,
            expected=3.0 * math.exp(-1.5) - math.exp(-0.5),
            rtol=1e-14,
        ),
        FormulaTestCase.invalid(params={"nu": -1.0, "r": 1.0, "d1": 0.5, "d2": 0.5}),  # nu <= 0
        FormulaTestCase.invalid(params={"nu": 1.0, "r": 1.0, "d1": 1.0, "d2": 1.0}),  # the bound on the pole at 0
        FormulaTestCase.invalid(params={"nu": 4.0, "r": 0.5, "d1": 0.5, "d2": 12.0}),  # the 2nd root, near 5.2, inside
        FormulaTestCase.invalid(params={"nu": 4.0, "r": 2000.0, "d1": 0.1, "d2": 0.1}),  # the level, below 2^-1000
        FormulaTestCase.invalid(params={"nu": 4.0, "r": 1.5, "d1": 0.0, "d2": 0.5}),  # d1 <= 0
        # the lower bound lies outside the support
        FormulaTestCase.invalid(params={"nu": 4.0, "r": 1.5, "d1": 2.0, "d2": 0.5}),
        # f is about -5*10^-302 at the lower bound and 5*10^-302 at the upper bound, closer to 0 than 2^-1000
        FormulaTestCase.invalid(params={"nu": 4.0, "r": 1e-301, "d1": 0.5, "d2": 0.5}),
        FormulaTestCase.interval_bounds(params={"nu": 4.0, "r": 1.0, "d1": 1.0, "d2": 1.5}, expected=(0.0, 2.5)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class ChiSquaredDensityPresentation(FormulaPresentation, formula=ChiSquaredDensity):
    """This class declares what a reader sees of `ChiSquaredDensity`."""

    param_presentations = (
        ParamPresentation(
            "nu",
            latex_symbol=r"\nu",
            meaning=(
                r"The degrees of freedom: next to the support's end $\fn{p}$ behaves as $\x^{\param{nu}/2 - 1}$, a "
                r"pole for $\param{nu} < 2$; the mode lies at $\param{nu} - 2$ for $\param{nu} > 2$."
            ),
        ),
        *ROOT_AND_DISTANCE_PARAM_PRESENTATIONS,
    )
    definitions = (
        (r"\fn{p}(\x)", r"\x^{\param{nu}/2 - 1} e^{-\x/2}"),
        (r"\tmp{u}", HALF_LINE_POSITION_LATEX),
    )
    expression = r"\fn{p}(\tmp{u}) - \fn{p}(\param{r})"
    interval = INTERVAL_AROUND_ROOT_LATEX
    summary = (
        r"The chi-squared density, a pole, an exponential or a skewed bell by its degrees of freedom, shifted down "
        r"by its value at the root."
    )
    notes = (
        r"$\fn{p}$ is the density of the chi-squared distribution without its normalizing constant $1 / "
        r"(2^{\param{nu}/2} \Gamma(\param{nu}/2))$.",
        ROOT_MOVES_BY_C_NOTE,
        log_density_ratio_note(
            r"\left(\frac{\param{nu}}{2} - 1\right) \ln\left(1 + \frac{\Delta}{\param{r}}\right) - \frac{\Delta}{2}"
        ),
        SHIFTS_OR_STRETCHES_X_NOTE,
        SHIFTS_OR_STRETCHES_X_OFFSET_NOTE,
        SUPPORT_END_NOTE,
        r"This density is the gamma density with shape $\param{nu}/2$ on an $\x$-axis scaled by 2; the chi-squared "
        r"density has a formula of its own because a reader looks for it by name.",
        r"$\param{nu}$ takes every integer up to about 10, then fewer and fewer integers up to 100, where the test "
        r"problems' difficulty stops rising, so its values differ from the rows 1 to 30 of a usual chi-squared table.",
        r"Named case on the axis of $\param{nu}$: the exponential density at $\param{nu} = 2$.",
    )
    effect_of_c = ShiftsOrStretchesX()
