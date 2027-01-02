"""This formula is the beta CDF minus its value at the root, ``F(u) - F(r)``."""

from sunnbear._core.problems.catalog.c02_standard_function_families.distribution_formula_helpers import (
    CDF_DIFFERENCE_NOTE,
    CDF_SUPPORT_END_NOTE,
    ROOT_AND_DISTANCE_PARAM_NAMES,
    ROOT_AND_DISTANCE_PARAM_PRESENTATIONS_IN_TWO_ENDED_SUPPORT,
    ROOT_MOVES_BY_C_NOTE,
    SHIFTS_OR_STRETCHES_X_NOTE,
    SHIFTS_OR_STRETCHES_X_OFFSET_NOTE,
    CDFParamConditions,
    CDFSupportEndParamConditions,
    check_distribution_param_tuple_validity,
    interval_in_two_ended_support,
    interval_in_two_ended_support_latex,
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
from sunnbear._core.utils.math_functions import beta_cdf_difference, beta_log_normalized_density

from .helpers import TwoEndedRecipeKind


class BetaCDFParamConditions(ParamConditionsEnum):
    """`BetaCDFParamConditions` holds the conditions on the parameters of `BetaCDF`."""

    ALPHA_AND_BETA_ARE_POSITIVE = r"$\param{alpha} > 0$ and $\param{beta} > 0$"
    R_IS_BETWEEN_0_AND_1 = r"$0 < \param{r} < 1$"


class BetaCDF(Formula):
    """`BetaCDF` is ``F(u) - F(r)``, with ``F(u) = I_u(alpha, beta)``, the CDF of the beta distribution on ``[0, 1]``.

    ``I`` is the regularized incomplete beta function. The category's docstring describes the form and the other
    parameters.
    """

    number = (2, 9, 3, 1)
    name = "Beta CDF"
    stable_id = "k15etkvk"
    param_names = ("alpha", "beta", *ROOT_AND_DISTANCE_PARAM_NAMES)
    param_conditions = (BetaCDFParamConditions, CDFParamConditions, CDFSupportEndParamConditions)

    @staticmethod
    def parametrized_fun(x: float, c: float, alpha: float, beta: float, r: float, d1: float, d2: float) -> float:
        """Evaluate ``F(u) - F(r)`` with `beta_cdf_difference`, ``u`` the position of ``x`` on the support."""
        u, distance_to_upper_end, offset = shifted_or_stretched_position_and_offsets(x, c, r, 1.0)
        return beta_cdf_difference(u, distance_to_upper_end, offset, r, alpha, beta)

    def interval_bounds(self, alpha: float, beta: float, r: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[r - d1*r, r + d2*(1 - r)]``."""
        return interval_in_two_ended_support(r, d1, d2, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the body, tail and step recipes.

        The body recipe's ``alpha`` and ``beta`` start above 1, because at ``alpha = beta = 1`` the CDF is a
        straight line.
        """
        return (
            TwoEndedRecipeKind.BODY.recipe(
                shape_axes=(
                    ParamAxis("alpha", 0.05, 1.0, 0.05, ParamNotation.POW10),
                    ParamAxis("beta", 0.05, 1.0, 0.05, ParamNotation.POW10),
                ),
                r_axis=ParamAxis("r", -1.3, -0.3, 0.05, ParamNotation.POW10),
                n_tuples=75,
            ),
            TwoEndedRecipeKind.TAIL.recipe(
                shape_axes=(
                    ParamAxis("alpha", -1.0, 2.0, 0.05, ParamNotation.POW10),
                    ParamAxis("beta", -1.0, 1.5, 0.05, ParamNotation.POW10),
                ),
                r_axis=ParamAxis("r", -4.0, -1.35, 0.05, ParamNotation.POW10),
                n_tuples=150,
            ),
            TwoEndedRecipeKind.STEP.recipe(
                shape_axes=(
                    ParamAxis("alpha", 1.55, 2.5, 0.05, ParamNotation.POW10),
                    ParamAxis("beta", 1.55, 2.5, 0.05, ParamNotation.POW10),
                ),
                r_axis=ParamAxis("r", -1.3, -0.3, 0.05, ParamNotation.POW10),
                n_tuples=150,
            ),
        )

    def check_param_tuple_validity(
        self, alpha: float, beta: float, r: float, d1: float, d2: float
    ) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = BetaCDFParamConditions
        if not (alpha > 0.0 and beta > 0.0):
            return ParamTupleValidity.new_invalid(conditions.ALPHA_AND_BETA_ARE_POSITIVE)
        elif not 0.0 < r < 1.0:
            return ParamTupleValidity.new_invalid(conditions.R_IS_BETWEEN_0_AND_1)
        else:
            return check_distribution_param_tuple_validity(
                self._compiled_formula(),
                (alpha, beta, r, d1, d2),
                interval=self.interval_bounds(alpha, beta, r, d1, d2),
                is_cdf=True,
                log_density_at_root=beta_log_normalized_density(r, 1.0 - r, alpha, beta),
                support=(0.0, 1.0),
            )

    test_cases = (
        # the root, at c = 0.1
        FormulaTestCase.value(
            params={"alpha": 2.0, "beta": 4.0, "r": 0.5, "d1": 0.5, "d2": 0.5}, x=0.6, c=0.1, expected=0.0
        ),
        # F(0.5) - F(0.25) at alpha = beta = 1, the uniform CDF, at c = 0.25, where u = x*r/(r + c) = 1*0.25/0.5
        FormulaTestCase.value(
            params={"alpha": 1.0, "beta": 1.0, "r": 0.25, "d1": 0.5, "d2": 0.5}, x=1.0, c=0.25, expected=0.25
        ),
        # F(0.75) - F(0.5) = 0.75^2 - 0.5^2 at alpha = 2 and beta = 1, where F(u) = u^2, at c = -0.25, where
        # u = 1 - (1 - x)*(1 - r)/(1 - r - c) = 1 - (1 - x)*0.5/0.75, at x = 0.625
        FormulaTestCase.value(
            params={"alpha": 2.0, "beta": 1.0, "r": 0.5, "d1": 0.5, "d2": 0.5},
            x=0.625,
            c=-0.25,
            expected=0.3125,
            rtol=1e-14,
        ),
        # past the support's ends: -F(0.5) and 1 - F(0.5), with F(0.5) = 1/4
        FormulaTestCase.value(
            params={"alpha": 2.0, "beta": 1.0, "r": 0.5, "d1": 0.5, "d2": 0.5}, x=-0.5, c=0.0, expected=-0.25
        ),
        FormulaTestCase.value(
            params={"alpha": 2.0, "beta": 1.0, "r": 0.5, "d1": 0.5, "d2": 0.5}, x=1.5, c=0.0, expected=0.75
        ),
        FormulaTestCase.invalid(params={"alpha": -1.0, "beta": 2.0, "r": 0.5, "d1": 0.5, "d2": 0.5}),  # alpha <= 0
        FormulaTestCase.invalid(params={"alpha": 2.0, "beta": 2.0, "r": 1.5, "d1": 0.5, "d2": 0.5}),  # r >= 1
        # the lower bound r - d1*r < 0
        FormulaTestCase.invalid(params={"alpha": 2.0, "beta": 2.0, "r": 0.5, "d1": 1.5, "d2": 0.5}),
        # the density at the root, about r^999*1000, below 2^-1000
        FormulaTestCase.invalid(params={"alpha": 1000.0, "beta": 1.0, "r": 0.25, "d1": 0.5, "d2": 0.5}),
        # f is about -F(r) = -r^1000 at the lower bound, closer to 0 than 2^-1000, while the density at the root is
        # large enough
        FormulaTestCase.invalid(params={"alpha": 1000.0, "beta": 1.0, "r": 0.499, "d1": 0.5, "d2": 0.5}),
        FormulaTestCase.invalid(params={"alpha": 2.0, "beta": 4.0, "r": 0.5, "d1": 0.0, "d2": 0.5}),  # d1 <= 0
        # the lower bound rounds to the root
        FormulaTestCase.invalid(params={"alpha": 2.0, "beta": 4.0, "r": 0.5, "d1": 1e-20, "d2": 0.5}),
        FormulaTestCase.interval_bounds(
            params={"alpha": 2.0, "beta": 4.0, "r": 0.4, "d1": 1.0, "d2": 1.0}, expected=(0.0, 1.0)
        ),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class BetaCDFPresentation(FormulaPresentation, formula=BetaCDF):
    """This class declares what a reader sees of `BetaCDF`."""

    param_presentations = (
        ParamPresentation(
            "alpha",
            latex_symbol=r"\alpha",
            meaning=(
                r"The exponent at the support's lower end: the CDF rises there with an infinite slope for "
                r"$\param{alpha} < 1$, with a slope of 0 for $\param{alpha} > 1$."
            ),
        ),
        ParamPresentation(
            "beta",
            latex_symbol=r"\beta",
            meaning=(
                r"The exponent at the support's upper end: the CDF reaches 1 there with an infinite slope for "
                r"$\param{beta} < 1$, with a slope of 0 for $\param{beta} > 1$."
            ),
        ),
        *ROOT_AND_DISTANCE_PARAM_PRESENTATIONS_IN_TWO_ENDED_SUPPORT,
    )
    definitions = (
        (
            r"\fn{F}(\x)",
            r"\frac{1}{\mathrm{B}(\param{alpha}, \param{beta})} \int_0^{\x} t^{\param{alpha} - 1} "
            r"(1 - t)^{\param{beta} - 1} \, dt",
        ),
        (r"\tmp{u}", position_in_two_ended_domain_latex("1")),
    )
    expression = r"\fn{F}(\tmp{u}) - \fn{F}(\param{r})"
    interval = interval_in_two_ended_support_latex("1")
    summary = (
        "The beta CDF on $[0, 1]$, whose slope at each end of the support is 0 or infinite, shifted down by its "
        "value at the root."
    )
    notes = (
        r"$\fn{F}$ is the CDF of the beta distribution, the regularized incomplete beta function, with $\mathrm{B}$ "
        r"the beta function.",
        ROOT_MOVES_BY_C_NOTE,
        CDF_DIFFERENCE_NOTE,
        SHIFTS_OR_STRETCHES_X_NOTE,
        SHIFTS_OR_STRETCHES_X_OFFSET_NOTE,
        CDF_SUPPORT_END_NOTE,
        r"The root lies in the lower half of the support: swapping $\param{alpha}$ and $\param{beta}$ gives the mirror "
        r"images in the upper half.",
        r"A bound may lie on an end of the support even where the density has a pole there, because the CDF is finite "
        r"at both ends.",
    )
    effect_of_c = ShiftsOrStretchesX()
