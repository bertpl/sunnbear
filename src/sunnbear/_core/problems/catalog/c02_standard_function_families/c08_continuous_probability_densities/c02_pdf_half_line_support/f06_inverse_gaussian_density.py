"""This formula is the inverse Gaussian density minus its value at the root, ``p(y) - p(r)``."""

import math

from sunnbear._core.problems.catalog.c02_standard_function_families.distribution_formula_helpers import (
    DENSITY_PARAM_CONDITIONS,
    INTERVAL_AROUND_ROOT_LATEX,
    ROOT_AND_DISTANCE_PARAM_NAMES,
    ROOT_AND_DISTANCE_PARAM_PRESENTATIONS,
    SHIFTS_OR_STRETCHES_X_LOG_DENSITY_RATIO_NOTE,
    SHIFTS_OR_STRETCHES_X_NOTE,
    SHIFTS_OR_STRETCHES_X_OFFSET_NOTE,
    SUPPORT_END_NOTE,
    SUPPORT_END_PARAM_CONDITIONS,
    density_difference,
    density_difference_off_support,
    interval_around_root,
    is_distribution_param_tuple_valid,
)
from sunnbear._core.problems.catalog.c02_standard_function_families.shift_or_stretch_helpers import (
    HALF_LINE_POSITION_LATEX,
    shifted_or_stretched_position_and_offsets,
)
from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamAxis, ParamNotation, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsOrStretchesX
from sunnbear._core.utils.math_functions import inverse_gaussian_log_density, inverse_gaussian_log_density_ratio

from .helpers import (
    EASIER_WHEN_INTERVAL_STARTS_INSIDE_SUPPORT_REMARK,
    HARDER_NEAR_NORMAL_BELL_REMARK,
    half_line_recipes,
)


class InverseGaussianDensity(Formula):
    """`InverseGaussianDensity` is ``p(y) - p(r)``, with ``p(y) = y^(-3/2)*exp(-lambda*(y - 1)^2/(2*y))``.

    ``p`` is the inverse Gaussian density with mean 1, flat to all orders at the support's end. ``lambda_`` is the
    shape: a small value puts the mode next to the support's end, with a long tail; a large value gives a nearly normal
    bell around 1. The category's docstring describes the form and the other parameters.
    """

    number = (2, 8, 2, 6)
    name = "Inverse Gaussian density"
    stable_id = "vqw2arx2"
    param_names = ("lambda_", *ROOT_AND_DISTANCE_PARAM_NAMES)

    @staticmethod
    def parametrized_fun(x: float, c: float, lambda_: float, r: float, d1: float, d2: float) -> float:
        """Evaluate ``p(y) - p(r)`` as ``p(r)*expm1(D)``, and at or past the support's end from the limit of ``p``."""
        y, _, u = shifted_or_stretched_position_and_offsets(x, c, r, math.inf)
        log_density_at_root = inverse_gaussian_log_density(r, lambda_)
        if 0.0 < y < math.inf:
            return density_difference(
                log_density_at_root,
                inverse_gaussian_log_density(y, lambda_),
                inverse_gaussian_log_density_ratio(y, u, r, lambda_),
            )
        else:
            # p is flat to all orders at the end, so its limit there is 0; p also tends to 0 at y = inf, which y
            # reaches when x - c overflows
            return density_difference_off_support(y == 0.0, 0.0, log_density_at_root)

    def interval_bounds(self, lambda_: float, r: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[r - d1*r, r + d2*r]``."""
        return interval_around_root(r, d1, d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 2 recipes: 1 with the lower bound at the support's end, and 1 with it inside the support."""
        lambda_axis = ParamAxis("lambda_", -1.5, 2.0, 0.02, ParamNotation.POW10)
        return half_line_recipes(
            shape_axes_at_end=(lambda_axis,),
            shape_axes_inside=(lambda_axis,),
            n_tuples_at_end=400,
            n_tuples_inside=200,
            remark_at_end=HARDER_NEAR_NORMAL_BELL_REMARK,
            remark_inside=EASIER_WHEN_INTERVAL_STARTS_INSIDE_SUPPORT_REMARK,
        )

    def is_param_tuple_valid(self, lambda_: float, r: float, d1: float, d2: float) -> bool:
        """Check the parameter conditions listed in the presentation's `param_conditions`."""
        if not lambda_ > 0.0:
            return False
        else:
            return is_distribution_param_tuple_valid(
                self._compiled_formula(),
                (lambda_, r, d1, d2),
                interval=self.interval_bounds(lambda_, r, d1, d2),
                log_density_at_root=inverse_gaussian_log_density(r, lambda_),
                support=(0.0, math.inf),
            )

    test_cases = (
        # the root
        FormulaTestCase.value(params={"lambda_": 1.0, "r": 1.5, "d1": 0.5, "d2": 1.0}, x=2.0, c=0.5, expected=0.0),
        # p(2) - p(1) = 2^(-3/2)*e^(-1/4) - 1, at c = 1, where y = x*r/(r + c) = 4/2
        FormulaTestCase.value(
            params={"lambda_": 1.0, "r": 1.0, "d1": 0.5, "d2": 1.0},
            x=4.0,
            c=1.0,
            expected=2.0**-1.5 * math.exp(-0.25) - 1.0,
            rtol=1e-14,
        ),
        # p(3) - p(1) = 3^(-3/2)*e^(-2/3) - 1, at c = -1, where y = x - c
        FormulaTestCase.value(
            params={"lambda_": 1.0, "r": 1.0, "d1": 0.5, "d2": 3.0},
            x=2.0,
            c=-1.0,
            expected=3.0**-1.5 * math.exp(-2.0 / 3.0) - 1.0,
            rtol=1e-14,
        ),
        # the 2nd root, near 1.4, inside
        FormulaTestCase.invalid(params={"lambda_": -1.0, "r": 1.0, "d1": 0.5, "d2": 0.5}),  # lambda_ <= 0
        FormulaTestCase.invalid(params={"lambda_": 1.0, "r": 0.1, "d1": 0.5, "d2": 20.0}),
        # the level, near e^-5000, below 2^-1000
        FormulaTestCase.invalid(params={"lambda_": 10.0, "r": 1000.0, "d1": 0.1, "d2": 0.1}),
        FormulaTestCase.interval_bounds(params={"lambda_": 1.0, "r": 1.0, "d1": 1.0, "d2": 1.5}, expected=(0.0, 2.5)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class InverseGaussianDensityPresentation(FormulaPresentation, formula=InverseGaussianDensity):
    """This class declares what a reader sees of `InverseGaussianDensity`."""

    param_presentations = (
        ParamPresentation(
            "lambda_",
            latex_symbol=r"\lambda",
            meaning=(
                "The shape, with the mean at 1: the mode next to the support's end and a long tail for a small value, "
                "a nearly normal bell for a large one."
            ),
        ),
        *ROOT_AND_DISTANCE_PARAM_PRESENTATIONS,
    )
    definitions = (
        (r"\fn{p}(\x)", r"\x^{-3/2} e^{-\param{lambda_} (\x - 1)^2 / (2 \x)}"),
        (r"\tmp{y}", HALF_LINE_POSITION_LATEX),
        (r"\tmp{u}", r"\tmp{y} - \param{r}"),
        (
            r"\tmp{D}",
            r"-\frac{3}{2} \ln\left(1 + \frac{\tmp{u}}{\param{r}}\right) - \frac{\param{lambda_}}{2} \tmp{u} "
            r"\left(1 - \frac{1}{\param{r} \tmp{y}}\right)",
        ),
    )
    expression = r"\fn{p}(\param{r}) \left(e^{\tmp{D}} - 1\right)"
    interval = INTERVAL_AROUND_ROOT_LATEX
    summary = (
        r"The inverse Gaussian density, a bell that is flat at the support's end and skewed with a long tail or "
        r"nearly normal by its shape, shifted down by its value at the root."
    )
    notes = (
        r"$\fn{p}$ is the density of the inverse Gaussian distribution with mean 1, without its normalizing "
        r"constant $\sqrt{\param{lambda_} / (2 \pi)}$.",
        SHIFTS_OR_STRETCHES_X_LOG_DENSITY_RATIO_NOTE,
        SHIFTS_OR_STRETCHES_X_NOTE,
        SHIFTS_OR_STRETCHES_X_OFFSET_NOTE,
        SUPPORT_END_NOTE,
        r"The 2nd term of $\tmp{D}$ is $-\param{lambda_} / 2$ times "
        r"$(\tmp{y} - 1)^2 / \tmp{y} - (\param{r} - 1)^2 / \param{r}$, written as a multiple of $\tmp{u}$: next "
        r"to the root, the 2 quotients are nearly equal, and the form of $\tmp{D}$ keeps full precision.",
        r"$\fn{p}$ is flat to all orders at the support's end: its value and all its derivatives tend to 0.",
    )
    param_conditions = (r"$\param{lambda_} > 0$", *DENSITY_PARAM_CONDITIONS, *SUPPORT_END_PARAM_CONDITIONS)
    effect_of_c = ShiftsOrStretchesX()
