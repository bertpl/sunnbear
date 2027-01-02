"""This formula is the F density minus its value at the root, ``p(u) - p(r)``."""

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
from sunnbear._core.utils.math_functions import f_distribution_log_density, f_distribution_log_density_ratio

from .helpers import REMARK_AT_END_OF_DENSITY_WITH_POLES, REMARK_INSIDE_OF_DENSITY_WITH_POLES, half_line_recipes


class FDensityParamConditions(ParamConditionsEnum):
    """`FDensityParamConditions` holds the conditions on the parameters of `FDensity`."""

    NU1_AND_NU2_ARE_POSITIVE = r"$\param{nu1} > 0$ and $\param{nu2} > 0$"


class FDensity(Formula):
    """`FDensity` is ``p(u) - p(r)``, with ``p(u) = u^(nu1/2 - 1)*(1 + nu1*u/nu2)^(-(nu1 + nu2)/2)``, the F density.

    ``nu1`` and ``nu2`` are the degrees of freedom of the numerator and the denominator: next to the support's end,
    ``p`` behaves as ``u^(nu1/2 - 1)``, a pole for ``nu1 < 2``, and its tail falls as ``u^(-nu2/2 - 1)``. The category's
    docstring describes the form and the other parameters.
    """

    number = (2, 8, 2, 5)
    name = "F density"
    stable_id = "uyvemkz5"
    param_names = ("nu1", "nu2", *ROOT_AND_DISTANCE_PARAM_NAMES)
    param_conditions = (
        FDensityParamConditions,
        DensityParamConditions,
        DensitySupportEndParamConditions,
        DensityPoleParamConditions,
    )

    @staticmethod
    def parametrized_fun(x: float, c: float, nu1: float, nu2: float, r: float, d1: float, d2: float) -> float:
        """Evaluate ``p(u) - p(r)`` as ``p(r)*expm1(D)``, and at or past the support's end from the limit of ``p``."""
        u, _, offset = shifted_or_stretched_position_and_offsets(x, c, r, math.inf)
        log_density_at_root = f_distribution_log_density(r, nu1, nu2)
        if 0.0 < u < math.inf:
            return density_difference(
                log_density_at_root,
                f_distribution_log_density(u, nu1, nu2),
                f_distribution_log_density_ratio(u, offset, r, nu1, nu2),
            )
        else:
            # p tends to 0 at u = inf, which u reaches when x - c overflows
            return density_difference_off_support(u == 0.0, power_limit_at_end(0.5 * nu1 - 1.0), log_density_at_root)

    def interval_bounds(self, nu1: float, nu2: float, r: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[r - d1*r, r + d2*r]``."""
        return interval_around_root(r, d1, d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 2 recipes: 1 with the lower bound at the support's end, and 1 with it inside the support.

        With the bound at the support's end, ``nu1`` starts at 2, so that the density has no pole on the bound.
        """
        nu2_axis = ParamAxis("nu2", 0.0, 2.0, 0.05, ParamNotation.POW10, ParamRounding.NEAREST_INTEGER)
        return half_line_recipes(
            shape_axes_at_end=(
                ParamAxis("nu1", 0.3, 2.0, 0.05, ParamNotation.POW10, ParamRounding.NEAREST_INTEGER),
                nu2_axis,
            ),
            shape_axes_inside=(
                ParamAxis("nu1", 0.0, 2.0, 0.05, ParamNotation.POW10, ParamRounding.NEAREST_INTEGER),
                nu2_axis,
            ),
            n_tuples_at_end=200,
            n_tuples_inside=260,
            remark_at_end=REMARK_AT_END_OF_DENSITY_WITH_POLES,
            remark_inside=REMARK_INSIDE_OF_DENSITY_WITH_POLES,
        )

    def check_param_tuple_validity(self, nu1: float, nu2: float, r: float, d1: float, d2: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = FDensityParamConditions
        if not (nu1 > 0.0 and nu2 > 0.0):
            return ParamTupleValidity.new_invalid(conditions.NU1_AND_NU2_ARE_POSITIVE)
        else:
            return check_distribution_param_tuple_validity(
                self._compiled_formula(),
                (nu1, nu2, r, d1, d2),
                interval=self.interval_bounds(nu1, nu2, r, d1, d2),
                log_density_at_root=f_distribution_log_density(r, nu1, nu2),
                support=(0.0, math.inf),
                has_pole_at_lower_end=nu1 < 2.0,
            )

    test_cases = (
        # the root
        FormulaTestCase.value(
            params={"nu1": 4.0, "nu2": 4.0, "r": 0.5, "d1": 0.5, "d2": 1.0}, x=1.0, c=0.5, expected=0.0
        ),
        # p(2) - p(1) = 2/3^4 - 1/2^4, at c = 1, where u = x*r/(r + c) = 4/2
        FormulaTestCase.value(
            params={"nu1": 4.0, "nu2": 4.0, "r": 1.0, "d1": 0.5, "d2": 1.0},
            x=4.0,
            c=1.0,
            expected=2.0 / 81.0 - 1.0 / 16.0,
            rtol=1e-14,
        ),
        # p(3) - p(1) = 3/4^4 - 1/2^4, at c = -1, where u = x - c
        FormulaTestCase.value(
            params={"nu1": 4.0, "nu2": 4.0, "r": 1.0, "d1": 0.5, "d2": 3.0},
            x=2.0,
            c=-1.0,
            expected=3.0 / 256.0 - 1.0 / 16.0,
            rtol=1e-14,
        ),
        # the bound on the pole at 0
        FormulaTestCase.invalid(params={"nu1": -1.0, "nu2": 2.0, "r": 1.0, "d1": 0.5, "d2": 0.5}),  # nu1 <= 0
        FormulaTestCase.invalid(params={"nu1": 1.0, "nu2": 4.0, "r": 1.0, "d1": 1.0, "d2": 1.0}),
        # the 2nd root, near 0.9, inside
        FormulaTestCase.invalid(params={"nu1": 4.0, "nu2": 4.0, "r": 0.1, "d1": 0.5, "d2": 9.0}),
        # the level, below 2^-1000
        FormulaTestCase.invalid(params={"nu1": 4.0, "nu2": 100.0, "r": 1e10, "d1": 0.1, "d2": 0.1}),
        FormulaTestCase.invalid(params={"nu1": 4.0, "nu2": 4.0, "r": 0.5, "d1": 0.0, "d2": 1.0}),  # d1 <= 0
        # the lower bound lies outside the support
        FormulaTestCase.invalid(params={"nu1": 4.0, "nu2": 4.0, "r": 0.5, "d1": 2.0, "d2": 1.0}),
        # f is about -5*10^-302 at the lower bound and 5*10^-302 at the upper bound, closer to 0 than 2^-1000
        FormulaTestCase.invalid(params={"nu1": 4.0, "nu2": 4.0, "r": 1e-301, "d1": 0.5, "d2": 0.5}),
        FormulaTestCase.interval_bounds(
            params={"nu1": 4.0, "nu2": 4.0, "r": 1.0, "d1": 1.0, "d2": 1.5}, expected=(0.0, 2.5)
        ),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class FDensityPresentation(FormulaPresentation, formula=FDensity):
    """This class declares what a reader sees of `FDensity`."""

    param_presentations = (
        ParamPresentation(
            "nu1",
            latex_symbol=r"\nu_1",
            meaning=(
                r"The numerator's degrees of freedom: next to the support's end $\fn{p}$ behaves as "
                r"$\x^{\param{nu1}/2 - 1}$, a pole for $\param{nu1} < 2$, a finite value at 2 and a zero above."
            ),
        ),
        ParamPresentation(
            "nu2",
            latex_symbol=r"\nu_2",
            meaning=r"The denominator's degrees of freedom: the tail falls as $\x^{-\param{nu2}/2 - 1}$.",
        ),
        *ROOT_AND_DISTANCE_PARAM_PRESENTATIONS,
    )
    definitions = (
        (
            r"\fn{p}(\x)",
            r"\x^{\param{nu1}/2 - 1} \left(1 + \frac{\param{nu1} \x}{\param{nu2}}\right)^{-(\param{nu1} + "
            r"\param{nu2})/2}",
        ),
        (r"\tmp{u}", HALF_LINE_POSITION_LATEX),
    )
    expression = r"\fn{p}(\tmp{u}) - \fn{p}(\param{r})"
    interval = INTERVAL_AROUND_ROOT_LATEX
    summary = (
        r"The F density, a pole, a falling curve or a skewed bell by its degrees of freedom, each with a power "
        r"tail, shifted down by its value at the root."
    )
    notes = (
        r"$\fn{p}$ is the density of the F distribution without its normalizing constant $(\param{nu1} / "
        r"\param{nu2})^{\param{nu1}/2} / \mathrm{B}(\param{nu1}/2, \param{nu2}/2)$.",
        ROOT_MOVES_BY_C_NOTE,
        log_density_ratio_note(
            r"\left(\frac{\param{nu1}}{2} - 1\right) \ln\left(1 + \frac{\Delta}{\param{r}}\right) - \frac{\param{nu1} "
            r"+ \param{nu2}}{2} \ln\left(1 + \frac{\param{nu1} \Delta}{\param{nu2} + \param{nu1} \param{r}}\right)"
        ),
        SHIFTS_OR_STRETCHES_X_NOTE,
        SHIFTS_OR_STRETCHES_X_OFFSET_NOTE,
        SUPPORT_END_NOTE,
        r"$D$ equals $(\param{nu1}/2 - 1) \ln(\tmp{u} / \param{r}) - (\param{nu1} + \param{nu2})/2 \ln((\param{nu2} + "
        r"\param{nu1} \tmp{u}) / (\param{nu2} + \param{nu1} \param{r}))$; the 2nd ratio is written as $1 + \param{nu1} "
        r"\Delta / (\param{nu2} + \param{nu1} \param{r})$, which keeps full precision next to the root.",
        r"Statistics references often write the degrees of freedom $\param{nu1}$ and $\param{nu2}$ as $d_1$ and $d_2$; "
        r"this formula uses $\param{d1}$ and $\param{d2}$ for the distances from the root to the bounds.",
        r"The beta prime density is this density on a scaled $\x$-axis, with exponents $\param{nu1}/2$ and "
        r"$\param{nu2}/2$; the beta prime density has no formula of its own, since its non-integer exponents add no "
        r"variety that the gamma, Weibull and log-logistic densities lack.",
    )
    effect_of_c = ShiftsOrStretchesX()
