"""This formula is the beta density minus its value at the root, ``p(u) - p(r)``."""

import math

from sunnbear._core.problems.catalog.c02_standard_function_families.distribution_formula_helpers import (
    ROOT_AND_DISTANCE_PARAM_NAMES,
    ROOT_AND_DISTANCE_PARAM_PRESENTATIONS_IN_TWO_ENDED_SUPPORT,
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
    interval_in_two_ended_support,
    interval_in_two_ended_support_latex,
    log_density_ratio_note,
    power_limit_at_end,
)
from sunnbear._core.problems.catalog.c02_standard_function_families.shift_or_stretch_helpers import (
    position_in_two_ended_domain_latex,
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
from sunnbear._core.utils.math_functions import beta_log_density, beta_log_density_ratio

from .helpers import two_ended_recipe


class BetaDensityParamConditions(ParamConditionsEnum):
    """`BetaDensityParamConditions` holds the conditions on the parameters of `BetaDensity`."""

    ALPHA_AND_BETA_ARE_POSITIVE = r"$\param{alpha} > 0$ and $\param{beta} > 0$"


class BetaDensity(Formula):
    """`BetaDensity` is ``p(u) - p(r)``, with ``p(u) = u^(alpha - 1)*(1 - u)^(beta - 1)``, the beta density.

    The support is ``[0, 1]``. ``alpha`` and ``beta`` set the behavior at the lower and the upper end: a pole where the
    parameter is below 1, a zero where it is above 1. The category's docstring describes the form and the other
    parameters.
    """

    number = (2, 8, 3, 1)
    name = "Beta density"
    stable_id = "iyu92kl6"
    param_names = ("alpha", "beta", *ROOT_AND_DISTANCE_PARAM_NAMES)
    param_conditions = (
        BetaDensityParamConditions,
        DensityParamConditions,
        DensitySupportEndParamConditions,
        DensityPoleParamConditions,
    )

    @staticmethod
    def parametrized_fun(x: float, c: float, alpha: float, beta: float, r: float, d1: float, d2: float) -> float:
        """Evaluate ``p(u) - p(r)`` as ``p(r)*expm1(D)``, and at or past a support end from the limit of ``p``."""
        u, distance_to_upper_end, offset = shifted_or_stretched_position_and_offsets(x, c, r, 1.0)
        log_density_at_root = beta_log_density(r, 1.0 - r, alpha, beta)
        if 0.0 < u < math.inf and distance_to_upper_end > 0.0:
            return density_difference(
                log_density_at_root,
                beta_log_density(u, distance_to_upper_end, alpha, beta),
                beta_log_density_ratio(u, distance_to_upper_end, offset, r, alpha, beta),
            )
        elif u == 0.0:
            return density_difference_off_support(True, power_limit_at_end(alpha - 1.0), log_density_at_root)
        elif distance_to_upper_end == 0.0:
            return density_difference_off_support(True, power_limit_at_end(beta - 1.0), log_density_at_root)
        else:
            return density_difference_off_support(False, 0.0, log_density_at_root)

    def interval_bounds(self, alpha: float, beta: float, r: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[r - d1*r, r + d2*(1 - r)]``."""
        return interval_in_two_ended_support(r, d1, d2, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 5 recipes: 1 with the lower bound on the lower end, 1 with it inside the support, and 3 named cases.

        With the bound on the lower end, ``alpha`` starts at 1, so that the density has no pole on the bound.
        """
        r_axis = ParamAxis("r", -4.0, -0.3, 0.05, ParamNotation.POW10)
        shape_axes = (
            ParamAxis("alpha", -0.5, 1.5, 0.05, ParamNotation.POW10),
            ParamAxis("beta", -0.5, 1.5, 0.05, ParamNotation.POW10),
        )
        named_cases = (
            (0.5, 0.5, 100, "The arcsine density", "It has a pole at each end."),
            (1.5, 1.5, 100, "The Wigner semicircle", "Its slope is infinite at each end."),
            (2.0, 4.0, 100, "The PERT density with its mode at 1/4", "It is 0 at each end."),
        )
        return (
            two_ended_recipe(
                shape_axes=(ParamAxis("alpha", 0.0, 1.5, 0.05, ParamNotation.POW10), shape_axes[1]),
                r_axis=r_axis,
                is_bound_at_lower_end=True,
                n_tuples=100,
                remark="Densities with a pole there are left out, because the pole would lie on the bound.",
            ),
            two_ended_recipe(
                shape_axes=shape_axes,
                r_axis=r_axis,
                is_bound_at_lower_end=False,
                n_tuples=200,
                remark="That also allows densities with a pole at the support's lower end.",
            ),
            *(
                two_ended_recipe(
                    shape_axes=(ParamAxis("alpha", alpha, alpha, 1.0), ParamAxis("beta", beta, beta, 1.0)),
                    r_axis=r_axis,
                    is_bound_at_lower_end=False,
                    n_tuples=n_tuples,
                    summary_start=f"{name}, a well-known case that no other recipe contains.",
                    remark=remark,
                )
                for alpha, beta, n_tuples, name, remark in named_cases
            ),
        )

    def check_param_tuple_validity(
        self, alpha: float, beta: float, r: float, d1: float, d2: float
    ) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = BetaDensityParamConditions
        if not (alpha > 0.0 and beta > 0.0):
            return ParamTupleValidity.new_invalid(conditions.ALPHA_AND_BETA_ARE_POSITIVE)
        else:
            return check_distribution_param_tuple_validity(
                self._compiled_formula(),
                (alpha, beta, r, d1, d2),
                interval=self.interval_bounds(alpha, beta, r, d1, d2),
                log_density_at_root=beta_log_density(r, 1.0 - r, alpha, beta),
                support=(0.0, 1.0),
                has_pole_at_lower_end=alpha < 1.0,
                has_pole_at_upper_end=beta < 1.0,
            )

    test_cases = (
        # the root, at c = 0.1
        FormulaTestCase.value(
            params={"alpha": 2.0, "beta": 4.0, "r": 0.5, "d1": 0.5, "d2": 0.5}, x=0.6, c=0.1, expected=0.0
        ),
        # p(0.5) - p(0.6), at c = 0.2, where u = x*r/(r + c) = x*0.6/0.8 = 0.5; p(u) = u*(1 - u)^3
        FormulaTestCase.value(
            params={"alpha": 2.0, "beta": 4.0, "r": 0.6, "d1": 0.5, "d2": 0.5},
            x=0.8 * 0.5 / 0.6,
            c=0.2,
            expected=0.5 * 0.5**3 - 0.6 * 0.4**3,
            rtol=1e-13,
        ),
        # p(0.6) - p(0.5), at c = -0.25, where u = 1 - (1 - x)*(1 - r)/(1 - r - c) = 1 - (1 - x)*0.5/0.75, at x = 0.4
        FormulaTestCase.value(
            params={"alpha": 2.0, "beta": 4.0, "r": 0.5, "d1": 0.5, "d2": 0.5},
            x=0.4,
            c=-0.25,
            expected=0.6 * 0.4**3 - 0.5 * 0.5**3,
            rtol=1e-13,
        ),
        FormulaTestCase.invalid(params={"alpha": -1.0, "beta": 2.0, "r": 0.5, "d1": 0.5, "d2": 0.5}),  # alpha <= 0
        FormulaTestCase.invalid(params={"alpha": 0.5, "beta": 2.0, "r": 0.1, "d1": 1.0, "d2": 0.5}),  # pole on a
        FormulaTestCase.invalid(params={"alpha": 2.0, "beta": 0.5, "r": 0.9, "d1": 0.1, "d2": 1.0}),  # pole on b
        FormulaTestCase.invalid(params={"alpha": 2.0, "beta": 4.0, "r": 0.1, "d1": 0.5, "d2": 0.9}),  # 2nd root inside
        FormulaTestCase.invalid(params={"alpha": 30.0, "beta": 30.0, "r": 1e-12, "d1": 0.5, "d2": 0.01}),  # the level
        FormulaTestCase.invalid(params={"alpha": 2.0, "beta": 4.0, "r": 0.5, "d1": 0.0, "d2": 0.5}),  # d1 <= 0
        # the lower bound lies outside the support
        FormulaTestCase.invalid(params={"alpha": 2.0, "beta": 4.0, "r": 0.5, "d1": 2.0, "d2": 0.5}),
        # f is about -5*10^-302 at the lower bound, closer to 0 than 2^-1000
        FormulaTestCase.invalid(params={"alpha": 2.0, "beta": 4.0, "r": 1e-301, "d1": 0.5, "d2": 0.5}),
        FormulaTestCase.interval_bounds(
            params={"alpha": 2.0, "beta": 4.0, "r": 0.4, "d1": 1.0, "d2": 1.0}, expected=(0.0, 1.0)
        ),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class BetaDensityPresentation(FormulaPresentation, formula=BetaDensity):
    """This class declares what a reader sees of `BetaDensity`."""

    param_presentations = (
        ParamPresentation(
            "alpha",
            latex_symbol=r"\alpha",
            meaning=r"The exponent at the support's lower end: a pole there for $\param{alpha} < 1$, a zero above 1.",
        ),
        ParamPresentation(
            "beta",
            latex_symbol=r"\beta",
            meaning=r"The exponent at the support's upper end: a pole there for $\param{beta} < 1$, a zero above 1.",
        ),
        *ROOT_AND_DISTANCE_PARAM_PRESENTATIONS_IN_TWO_ENDED_SUPPORT,
    )
    definitions = (
        (r"\fn{p}(\x)", r"\x^{\param{alpha} - 1} (1 - \x)^{\param{beta} - 1}"),
        (r"\tmp{u}", position_in_two_ended_domain_latex("1")),
    )
    expression = r"\fn{p}(\tmp{u}) - \fn{p}(\param{r})"
    interval = interval_in_two_ended_support_latex("1")
    summary = (
        r"The beta density on $[0, 1]$, with a pole, a finite value or a zero at each end, shifted down by its "
        r"value at the root."
    )
    notes = (
        r"$\fn{p}$ is the density of the beta distribution without its normalizing constant $1 / "
        r"\mathrm{B}(\param{alpha}, \param{beta})$.",
        ROOT_MOVES_BY_C_NOTE,
        log_density_ratio_note(
            r"(\param{alpha} - 1) \ln\left(1 + \frac{\Delta}{\param{r}}\right) + (\param{beta} - 1) \ln\left(1 - "
            r"\frac{\Delta}{1 - \param{r}}\right)"
        ),
        SHIFTS_OR_STRETCHES_X_NOTE,
        SHIFTS_OR_STRETCHES_X_OFFSET_NOTE,
        SUPPORT_END_NOTE,
        r"$\param{d2} = 1$, the last value of its axis, puts the upper bound on the support's upper end; a tuple with "
        r"a pole there is invalid.",
        r"The root lies in the lower half of the support: swapping $\param{alpha}$ and $\param{beta}$ gives the mirror "
        r"images in the upper half.",
        r"The named cases below have a recipe of their own, because the logarithmic axes of the exponents miss them "
        r"and they add test problems of the lowest difficulty.",
        r"The arcsine density, at $\param{alpha} = \param{beta} = 1/2$, has a pole at each end.",
        r"The Wigner semicircle, at $\param{alpha} = \param{beta} = 3/2$, has an infinite slope at each end.",
        r"The PERT density with its mode at 1/4 lies at $\param{alpha} = 2$ and $\param{beta} = 4$; the symmetric PERT "
        r"density, at $\param{alpha} = \param{beta} = 3$, is not a named case.",
    )
    effect_of_c = ShiftsOrStretchesX()
