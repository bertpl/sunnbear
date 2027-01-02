"""This formula is the inverse gamma density minus its value at the root, ``p(u) - p(r)``."""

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
from sunnbear._core.utils.math_functions import inverse_gamma_log_density, inverse_gamma_log_density_ratio

from .helpers import half_line_recipes


class InverseGammaDensityParamConditions(ParamConditionsEnum):
    """`InverseGammaDensityParamConditions` holds the conditions on the parameters of `InverseGammaDensity`."""

    ALPHA_IS_POSITIVE = r"$\param{alpha} > 0$"


class InverseGammaDensity(Formula):
    """`InverseGammaDensity` is ``p(u) - p(r)``, with ``p(u) = u^(-alpha - 1)*exp(-1/u)``, the inverse gamma density.

    ``alpha`` is the shape: the tail falls as ``u^(-alpha - 1)``, and the mode lies at ``1/(alpha + 1)``. ``p`` is flat
    to all orders at the support's end. The category's docstring describes the form and the other parameters.
    """

    number = (2, 8, 2, 7)
    name = "Inverse gamma density"
    stable_id = "dz7t8soj"
    param_names = ("alpha", *ROOT_AND_DISTANCE_PARAM_NAMES)
    param_conditions = (InverseGammaDensityParamConditions, DensityParamConditions, DensitySupportEndParamConditions)

    @staticmethod
    def parametrized_fun(x: float, c: float, alpha: float, r: float, d1: float, d2: float) -> float:
        """Evaluate ``p(u) - p(r)`` as ``p(r)*expm1(D)``, and at or past the support's end from the limit of ``p``."""
        u, _, offset = shifted_or_stretched_position_and_offsets(x, c, r, math.inf)
        log_density_at_root = inverse_gamma_log_density(r, alpha)
        if 0.0 < u < math.inf:
            return density_difference(
                log_density_at_root,
                inverse_gamma_log_density(u, alpha),
                inverse_gamma_log_density_ratio(u, offset, r, alpha),
            )
        else:
            # p is flat to all orders at the end, so its limit there is 0; p also tends to 0 at u = inf, which u
            # reaches when x - c overflows
            return density_difference_off_support(u == 0.0, 0.0, log_density_at_root)

    def interval_bounds(self, alpha: float, r: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[r - d1*r, r + d2*r]``."""
        return interval_around_root(r, d1, d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 2 recipes: 1 with the lower bound at the support's end, and 1 with it inside the support."""
        alpha_axis = ParamAxis("alpha", -1.0, 5.0, 0.05, ParamNotation.POW2)
        return half_line_recipes(
            shape_axes_at_end=(alpha_axis,),
            shape_axes_inside=(alpha_axis,),
            n_tuples_at_end=300,
            n_tuples_inside=240,
            remark_at_end=(
                "The density is flat there, and the closer the root lies to that end, the harder the test problems."
            ),
            remark_inside=HARDER_WHEN_INTERVAL_EXTENDS_INTO_TAIL_REMARK,
        )

    def check_param_tuple_validity(self, alpha: float, r: float, d1: float, d2: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = InverseGammaDensityParamConditions
        if not alpha > 0.0:
            return ParamTupleValidity.new_invalid(conditions.ALPHA_IS_POSITIVE)
        else:
            return check_distribution_param_tuple_validity(
                self._compiled_formula(),
                (alpha, r, d1, d2),
                interval=self.interval_bounds(alpha, r, d1, d2),
                log_density_at_root=inverse_gamma_log_density(r, alpha),
                support=(0.0, math.inf),
            )

    test_cases = (
        # the root
        FormulaTestCase.value(params={"alpha": 1.0, "r": 1.5, "d1": 0.5, "d2": 1.0}, x=2.0, c=0.5, expected=0.0),
        # p(2) - p(1) = e^(-1/2)/4 - e^-1, at c = 1, where u = x*r/(r + c) = 4/2
        FormulaTestCase.value(
            params={"alpha": 1.0, "r": 1.0, "d1": 0.5, "d2": 1.0},
            x=4.0,
            c=1.0,
            expected=math.exp(-0.5) / 4.0 - math.exp(-1.0),
            rtol=1e-14,
        ),
        # p(3) - p(1) = e^(-1/3)/9 - e^-1, at c = -1, where u = x - c
        FormulaTestCase.value(
            params={"alpha": 1.0, "r": 1.0, "d1": 0.5, "d2": 3.0},
            x=2.0,
            c=-1.0,
            expected=math.exp(-1.0 / 3.0) / 9.0 - math.exp(-1.0),
            rtol=1e-14,
        ),
        # the 2nd root, near 1.2, inside
        FormulaTestCase.invalid(params={"alpha": -1.0, "r": 1.0, "d1": 0.5, "d2": 0.5}),  # alpha <= 0
        FormulaTestCase.invalid(params={"alpha": 1.0, "r": 0.25, "d1": 0.5, "d2": 8.0}),
        # the level 10^6*e^-1000, below 2^-1000
        FormulaTestCase.invalid(params={"alpha": 1.0, "r": 0.001, "d1": 0.5, "d2": 0.5}),
        FormulaTestCase.invalid(params={"alpha": 1.0, "r": 1.5, "d1": 0.0, "d2": 1.0}),  # d1 <= 0
        # the lower bound lies outside the support
        FormulaTestCase.invalid(params={"alpha": 1.0, "r": 1.5, "d1": 2.0, "d2": 1.0}),
        # f is about -2*10^-303 at the upper bound, closer to 0 than 2^-1000
        FormulaTestCase.invalid(params={"alpha": 1.0, "r": 1e147, "d1": 0.5, "d2": 1e-09}),
        FormulaTestCase.interval_bounds(params={"alpha": 1.0, "r": 1.0, "d1": 1.0, "d2": 1.5}, expected=(0.0, 2.5)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class InverseGammaDensityPresentation(FormulaPresentation, formula=InverseGammaDensity):
    """This class declares what a reader sees of `InverseGammaDensity`."""

    param_presentations = (
        ParamPresentation(
            "alpha",
            latex_symbol=r"\alpha",
            meaning=(
                r"The shape: the power tail $\x^{-\param{alpha} - 1}$; the mode lies at $1 / (\param{alpha} + 1)$."
            ),
        ),
        *ROOT_AND_DISTANCE_PARAM_PRESENTATIONS,
    )
    definitions = (
        (r"\fn{p}(\x)", r"\x^{-\param{alpha} - 1} e^{-1/\x}"),
        (r"\tmp{u}", HALF_LINE_POSITION_LATEX),
    )
    expression = r"\fn{p}(\tmp{u}) - \fn{p}(\param{r})"
    interval = INTERVAL_AROUND_ROOT_LATEX
    summary = (
        r"The inverse gamma density, a skewed bell that is flat at the support's end and has a power tail, shifted "
        r"down by its value at the root."
    )
    notes = (
        r"$\fn{p}$ is the density of the inverse gamma distribution without its normalizing constant $1 / "
        r"\Gamma(\param{alpha})$.",
        ROOT_MOVES_BY_C_NOTE,
        log_density_ratio_note(
            r"-(\param{alpha} + 1) \ln\left(1 + \frac{\Delta}{\param{r}}\right) + \frac{\Delta}{\param{r} \tmp{u}}"
        ),
        SHIFTS_OR_STRETCHES_X_NOTE,
        SHIFTS_OR_STRETCHES_X_OFFSET_NOTE,
        SUPPORT_END_NOTE,
        r"$\fn{p}$ is flat to all orders at the support's end: its value and all its derivatives tend to 0.",
        r"Named case on the axis of $\param{alpha}$: the Lévy density at $\param{alpha} = 1/2$, up to a scale of $\x$.",
    )
    effect_of_c = ShiftsOrStretchesX()
