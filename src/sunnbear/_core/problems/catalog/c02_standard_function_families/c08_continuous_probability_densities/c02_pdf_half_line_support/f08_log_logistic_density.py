"""This formula is the log-logistic density minus its value at the root, ``p(u) - p(r)``."""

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
    ParamTupleValidity,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsOrStretchesX
from sunnbear._core.utils.math_functions import (
    log_logistic_log_density,
    log_logistic_log_density_ratio,
)

from .helpers import REMARK_AT_END_OF_DENSITY_WITH_POLES, REMARK_INSIDE_OF_DENSITY_WITH_POLES, half_line_recipes


class LogLogisticDensityParamConditions(ParamConditionsEnum):
    """`LogLogisticDensityParamConditions` holds the conditions on the parameters of `LogLogisticDensity`."""

    BETA_IS_POSITIVE = r"$\param{beta} > 0$"


class LogLogisticDensity(Formula):
    """`LogLogisticDensity` is ``p(u) - p(r)``, with ``p(u) = u^(beta - 1)/(1 + u^beta)^2``, the log-logistic density.

    ``beta`` is the shape: ``p`` behaves as ``u^(beta - 1)`` next to the support's end, a pole for ``beta < 1``, and
    as ``u^(-beta - 1)`` in its tail. The category's docstring describes the form and the other parameters.
    """

    number = (2, 8, 2, 8)
    name = "Log-logistic density"
    stable_id = "k6de74k3"
    param_names = ("beta", *ROOT_AND_DISTANCE_PARAM_NAMES)
    param_conditions = (
        LogLogisticDensityParamConditions,
        DensityParamConditions,
        DensitySupportEndParamConditions,
        DensityPoleParamConditions,
    )

    @staticmethod
    def parametrized_fun(x: float, c: float, beta: float, r: float, d1: float, d2: float) -> float:
        """Evaluate ``p(u) - p(r)`` as ``p(r)*expm1(D)``, and at or past the support's end from the limit of ``p``."""
        u, _, offset = shifted_or_stretched_position_and_offsets(x, c, r, math.inf)
        log_density_at_root = log_logistic_log_density(r, beta)
        if 0.0 < u < math.inf:
            return density_difference(
                log_density_at_root,
                log_logistic_log_density(u, beta),
                log_logistic_log_density_ratio(u, offset, r, beta),
            )
        else:
            # p tends to 0 at u = inf, which u reaches when x - c overflows
            return density_difference_off_support(u == 0.0, power_limit_at_end(beta - 1.0), log_density_at_root)

    def interval_bounds(self, beta: float, r: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[r - d1*r, r + d2*r]``."""
        return interval_around_root(r, d1, d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 2 recipes: 1 with the lower bound at the support's end, and 1 with it inside the support.

        With the bound at the support's end, ``beta`` starts at 1, so that the density has no pole on the bound.
        """
        return half_line_recipes(
            shape_axes_at_end=(ParamAxis("beta", 0.0, 5.0, 0.05, ParamNotation.POW2),),
            shape_axes_inside=(ParamAxis("beta", -1.0, 5.0, 0.05, ParamNotation.POW2),),
            n_tuples_at_end=250,
            n_tuples_inside=220,
            highest_log10_r_inside=4.0,
            remark_at_end=REMARK_AT_END_OF_DENSITY_WITH_POLES,
            remark_inside=(
                f"{REMARK_INSIDE_OF_DENSITY_WITH_POLES} "
                "Moving the root further out than in these test problems hardly changes the difficulty."
            ),
        )

    def check_param_tuple_validity(self, beta: float, r: float, d1: float, d2: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = LogLogisticDensityParamConditions
        if not beta > 0.0:
            return ParamTupleValidity.new_invalid(conditions.BETA_IS_POSITIVE)
        else:
            return check_distribution_param_tuple_validity(
                self._compiled_formula(),
                (beta, r, d1, d2),
                interval=self.interval_bounds(beta, r, d1, d2),
                log_density_at_root=log_logistic_log_density(r, beta),
                support=(0.0, math.inf),
                has_pole_at_lower_end=beta < 1.0,
            )

    test_cases = (
        # the root
        FormulaTestCase.value(params={"beta": 2.0, "r": 1.5, "d1": 0.5, "d2": 1.0}, x=2.0, c=0.5, expected=0.0),
        # p(2) - p(1) = 2/25 - 1/4, at c = 1, where u = x*r/(r + c) = 4/2
        FormulaTestCase.value(
            params={"beta": 2.0, "r": 1.0, "d1": 0.5, "d2": 1.0},
            x=4.0,
            c=1.0,
            expected=2.0 / 25.0 - 1.0 / 4.0,
            rtol=1e-14,
        ),
        # p(3) - p(1) = 3/100 - 1/4, at c = -1, where u = x - c
        FormulaTestCase.value(
            params={"beta": 2.0, "r": 1.0, "d1": 0.5, "d2": 3.0},
            x=2.0,
            c=-1.0,
            expected=3.0 / 100.0 - 1.0 / 4.0,
            rtol=1e-14,
        ),
        FormulaTestCase.invalid(params={"beta": -1.0, "r": 1.0, "d1": 0.5, "d2": 0.5}),  # beta <= 0
        FormulaTestCase.invalid(params={"beta": 0.5, "r": 1.0, "d1": 1.0, "d2": 1.0}),  # the bound on the pole at 0
        FormulaTestCase.invalid(
            params={"beta": 2.0, "r": 0.25, "d1": 0.5, "d2": 8.0}
        ),  # the 2nd root, near 1.1, inside
        # the level, near 10^-500, below 2^-1000
        FormulaTestCase.invalid(params={"beta": 4.0, "r": 1e100, "d1": 0.1, "d2": 0.1}),
        FormulaTestCase.invalid(params={"beta": 2.0, "r": 1.5, "d1": 0.0, "d2": 1.0}),  # d1 <= 0
        # the lower bound lies outside the support
        FormulaTestCase.invalid(params={"beta": 2.0, "r": 1.5, "d1": 2.0, "d2": 1.0}),
        # f is about -5*10^-302 at the lower bound and 5*10^-302 at the upper bound, closer to 0 than 2^-1000
        FormulaTestCase.invalid(params={"beta": 2.0, "r": 1e-301, "d1": 0.5, "d2": 0.5}),
        FormulaTestCase.interval_bounds(params={"beta": 2.0, "r": 1.0, "d1": 1.0, "d2": 1.5}, expected=(0.0, 2.5)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class LogLogisticDensityPresentation(FormulaPresentation, formula=LogLogisticDensity):
    """This class declares what a reader sees of `LogLogisticDensity`."""

    param_presentations = (
        ParamPresentation(
            "beta",
            latex_symbol=r"\beta",
            meaning=(
                r"The shape: next to the support's end $\fn{p}$ behaves as $\x^{\param{beta} - 1}$, a pole for "
                r"$\param{beta} < 1$, and in its tail as $\x^{-\param{beta} - 1}$; the median lies at 1."
            ),
        ),
        *ROOT_AND_DISTANCE_PARAM_PRESENTATIONS,
    )
    definitions = (
        (r"\fn{p}(\x)", r"\frac{\x^{\param{beta} - 1}}{\left(1 + \x^{\param{beta}}\right)^2}"),
        (r"\tmp{u}", HALF_LINE_POSITION_LATEX),
    )
    expression = r"\fn{p}(\tmp{u}) - \fn{p}(\param{r})"
    interval = INTERVAL_AROUND_ROOT_LATEX
    summary = (
        r"The log-logistic density, a pole, a falling curve or a skewed bell by its shape, with a power tail, "
        r"shifted down by its value at the root."
    )
    notes = (
        r"$\fn{p}$ is the density of the log-logistic distribution with scale 1, without its normalizing constant "
        r"$\param{beta}$.",
        ROOT_MOVES_BY_C_NOTE,
        log_density_ratio_note(
            r"(\param{beta} - 1) v - 2 \ln\left(1 + \frac{\param{r}^{\param{beta}}}{1 + \param{r}^{\param{beta}}} "
            r"\left(e^{\param{beta} v} - 1\right)\right)",
            symbol_definitions=((r"v", r"\ln\left(1 + \frac{\Delta}{\param{r}}\right)"),),
        ),
        SHIFTS_OR_STRETCHES_X_NOTE,
        SHIFTS_OR_STRETCHES_X_OFFSET_NOTE,
        SUPPORT_END_NOTE,
        r"The 2nd term of $D$ is $-2 \ln\left((1 + \tmp{u}^{\param{beta}}) / (1 + \param{r}^{\param{beta}})\right)$, "
        r"written in a form that keeps full precision next to the root. Where $\param{beta} v > 1$, the 2 logarithms "
        r"of $1 + \tmp{u}^{\param{beta}}$ and $1 + \param{r}^{\param{beta}}$ are subtracted; this far from the root, "
        r"the subtraction loses at most about 8 bits.",
        r"At $\param{beta} = 1$, $\fn{p}(\x)$ is $1 / (1 + \x)^2$.",
    )
    effect_of_c = ShiftsOrStretchesX()
