"""This formula is the log-normal density minus its value at the root, ``p(u) - p(r)``."""

import math

from sunnbear._core.problems.catalog.c02_standard_function_families.distribution_formula_helpers import (
    HARDER_WHEN_INTERVAL_EXTENDS_INTO_TAIL_REMARK,
    INTERVAL_AROUND_ROOT_LATEX,
    ROOT_AND_DISTANCE_PARAM_NAMES,
    ROOT_AND_DISTANCE_PARAM_PRESENTATIONS,
    ROOT_MOVES_BY_C_NOTE,
    SHIFTS_OR_STRETCHES_X_NOTE,
    SHIFTS_OR_STRETCHES_X_OFFSET_NOTE,
    SUPPORT_END_NOTE,
    DensityParamConditions,
    DensitySupportEndParamConditions,
    check_distribution_param_tuple_validity,
    density_difference,
    density_difference_off_support,
    interval_around_root,
    log_density_ratio_note,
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
from sunnbear._core.utils.math_functions import log_normal_log_density, log_normal_log_density_ratio

from .helpers import (
    HARDER_NEAR_NORMAL_BELL_REMARK,
    half_line_recipes,
)


class LogNormalDensityParamConditions(ParamConditionsEnum):
    """`LogNormalDensityParamConditions` holds the conditions on the parameters of `LogNormalDensity`."""

    SIGMA_IS_POSITIVE = r"$\param{sigma} > 0$"


class LogNormalDensity(Formula):
    """`LogNormalDensity` is ``p(u) - p(r)``, with ``p(u) = exp(-log(u)^2/(2*sigma^2))/u``, the log-normal density.

    ``sigma`` is the standard deviation of ``log(u)``; the median lies at 1, and ``p`` is flat to all orders at the
    support's end. The category's docstring describes the form and the other parameters.
    """

    number = (2, 8, 2, 3)
    name = "Log-normal density"
    stable_id = "rg4jqwhb"
    param_names = ("sigma", *ROOT_AND_DISTANCE_PARAM_NAMES)
    param_conditions = (LogNormalDensityParamConditions, DensityParamConditions, DensitySupportEndParamConditions)

    @staticmethod
    def parametrized_fun(x: float, c: float, sigma: float, r: float, d1: float, d2: float) -> float:
        """Evaluate ``p(u) - p(r)`` as ``p(r)*expm1(D)``, and at or past the support's end from the limit of ``p``."""
        u, _, offset = shifted_or_stretched_position_and_offsets(x, c, r, math.inf)
        log_density_at_root = log_normal_log_density(r, sigma)
        if 0.0 < u < math.inf:
            return density_difference(
                log_density_at_root, log_normal_log_density(u, sigma), log_normal_log_density_ratio(u, offset, r, sigma)
            )
        else:
            # p is flat to all orders at the support's end, so its limit there is 0; p also tends to 0 at u = inf,
            # which u reaches when x - c overflows
            return density_difference_off_support(u == 0.0, 0.0, log_density_at_root)

    def interval_bounds(self, sigma: float, r: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[r - d1*r, r + d2*r]``."""
        return interval_around_root(r, d1, d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 2 recipes: 1 with the lower bound at the support's end, and 1 with it inside the support."""
        return half_line_recipes(
            shape_axes_at_end=(ParamAxis("sigma", -1.5, 0.5, 0.02, ParamNotation.POW10),),
            shape_axes_inside=(ParamAxis("sigma", -1.5, 0.5, 0.02, ParamNotation.POW10),),
            n_tuples_at_end=350,
            n_tuples_inside=260,
            remark_at_end=HARDER_NEAR_NORMAL_BELL_REMARK,
            remark_inside=HARDER_WHEN_INTERVAL_EXTENDS_INTO_TAIL_REMARK,
        )

    def check_param_tuple_validity(self, sigma: float, r: float, d1: float, d2: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = LogNormalDensityParamConditions
        if not sigma > 0.0:
            return ParamTupleValidity.new_invalid(conditions.SIGMA_IS_POSITIVE)
        else:
            return check_distribution_param_tuple_validity(
                self._compiled_formula(),
                (sigma, r, d1, d2),
                interval=self.interval_bounds(sigma, r, d1, d2),
                log_density_at_root=log_normal_log_density(r, sigma),
                support=(0.0, math.inf),
            )

    test_cases = (
        # the root
        FormulaTestCase.value(params={"sigma": 1.0, "r": 2.0, "d1": 0.5, "d2": 1.0}, x=2.5, c=0.5, expected=0.0),
        # p(2) - p(1) = e^(-ln(2)^2/2)/2 - 1, at c = 1, where u = x*r/(r + c) = 4/2
        FormulaTestCase.value(
            params={"sigma": 1.0, "r": 1.0, "d1": 0.5, "d2": 1.0},
            x=4.0,
            c=1.0,
            expected=math.exp(-0.5 * math.log(2.0) ** 2) / 2.0 - 1.0,
            rtol=1e-14,
        ),
        # p(3) - p(1) = e^(-ln(3)^2/2)/3 - 1, at c = -1, where u = x - c
        FormulaTestCase.value(
            params={"sigma": 1.0, "r": 1.0, "d1": 0.5, "d2": 3.0},
            x=2.0,
            c=-1.0,
            expected=math.exp(-0.5 * math.log(3.0) ** 2) / 3.0 - 1.0,
            rtol=1e-14,
        ),
        FormulaTestCase.invalid(params={"sigma": -1.0, "r": 1.0, "d1": 0.5, "d2": 0.5}),  # sigma <= 0
        FormulaTestCase.invalid(
            params={"sigma": 1.0, "r": 0.2, "d1": 0.5, "d2": 4.0}
        ),  # the 2nd root, near 0.68, inside
        FormulaTestCase.invalid(params={"sigma": 0.1, "r": 100.0, "d1": 0.1, "d2": 0.1}),  # the level, below 2^-1000
        FormulaTestCase.invalid(params={"sigma": 1.0, "r": 2.0, "d1": 0.0, "d2": 1.0}),  # d1 <= 0
        # the lower bound lies outside the support
        FormulaTestCase.invalid(params={"sigma": 1.0, "r": 2.0, "d1": 2.0, "d2": 1.0}),
        # f is about -3*10^-304 at the upper bound, closer to 0 than 2^-1000
        FormulaTestCase.invalid(params={"sigma": 0.1, "r": 40.0, "d1": 0.5, "d2": 1e-09}),
        FormulaTestCase.interval_bounds(params={"sigma": 1.0, "r": 1.0, "d1": 1.0, "d2": 1.5}, expected=(0.0, 2.5)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class LogNormalDensityPresentation(FormulaPresentation, formula=LogNormalDensity):
    """This class declares what a reader sees of `LogNormalDensity`."""

    param_presentations = (
        ParamPresentation(
            "sigma",
            latex_symbol=r"\sigma",
            meaning=(
                r"The standard deviation of $\ln(\x)$: a narrow bell when small, a skewed one when large; the mode "
                r"lies at $e^{-\param{sigma}^2}$."
            ),
        ),
        *ROOT_AND_DISTANCE_PARAM_PRESENTATIONS,
    )
    definitions = (
        (r"\fn{p}(\x)", r"\frac{1}{\x} e^{-\ln(\x)^2 / (2 \param{sigma}^2)}"),
        (r"\tmp{u}", HALF_LINE_POSITION_LATEX),
    )
    expression = r"\fn{p}(\tmp{u}) - \fn{p}(\param{r})"
    interval = INTERVAL_AROUND_ROOT_LATEX
    summary = r"The log-normal density, a bell with a long right tail, shifted down by its value at the root."
    notes = (
        r"$\fn{p}$ is the density of the log-normal distribution with median 1 without its normalizing constant $1 / "
        r"(\param{sigma} \sqrt{2 \pi})$.",
        ROOT_MOVES_BY_C_NOTE,
        log_density_ratio_note(
            r"-\frac{v (2 \ln(\param{r}) + v)}{2 \param{sigma}^2} - v",
            symbol_definitions=((r"v", r"\ln\left(1 + \frac{\Delta}{\param{r}}\right)"),),
        ),
        SHIFTS_OR_STRETCHES_X_NOTE,
        SHIFTS_OR_STRETCHES_X_OFFSET_NOTE,
        SUPPORT_END_NOTE,
        r"$D$ equals $-(\ln(\tmp{u})^2 - \ln(\param{r})^2) / (2 \param{sigma}^2) - v$; the difference of the 2 squares "
        r"is written as $v (2 \ln(\param{r}) + v)$, which keeps full precision next to the root, where $v$ is small.",
        r"The support's end is flat to all orders: $\fn{p}$ and each of its derivatives tend to 0 there.",
    )
    effect_of_c = ShiftsOrStretchesX()
