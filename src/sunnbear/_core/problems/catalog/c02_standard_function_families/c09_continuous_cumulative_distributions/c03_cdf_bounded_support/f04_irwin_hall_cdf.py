"""This formula is the Irwin-Hall CDF minus its value at the root, ``F(u) - F(r)``."""

import math

from sunnbear._core.problems.catalog.c02_standard_function_families.distribution_formula_helpers import (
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
from sunnbear._core.utils.math_functions import irwin_hall_cdf_difference, irwin_hall_log_density

from .helpers import TwoEndedRecipeKind


class IrwinHallCDFParamConditions(ParamConditionsEnum):
    """`IrwinHallCDFParamConditions` holds the conditions on the parameters of `IrwinHallCDF`."""

    N_IS_INTEGER_OF_AT_LEAST_2 = r"$\param{n} \ge 2$ is an integer"
    ROOT_LIES_IN_LOWER_HALF_OF_SUPPORT = r"$0 < \param{r} \le \param{n} / 2$"


class IrwinHallCDF(Formula):
    """`IrwinHallCDF` is ``F(u) - F(r)``, with ``F`` the CDF of the Irwin-Hall distribution on ``[0, n]``.

    The distribution is that of the sum of ``n`` independent random variables uniform on ``[0, 1]``. ``F`` is a
    polynomial of degree ``n`` between each 2 consecutive integers; these integers are the knots of ``F``.

    The category's docstring describes the form and the other parameters.
    """

    number = (2, 9, 3, 4)
    name = "Irwin-Hall CDF"
    stable_id = "ltlzcab2"
    param_names = ("n", *ROOT_AND_DISTANCE_PARAM_NAMES)
    param_conditions = (IrwinHallCDFParamConditions, CDFParamConditions, CDFSupportEndParamConditions)

    @staticmethod
    def parametrized_fun(x: float, c: float, n: float, r: float, d1: float, d2: float) -> float:
        """Evaluate ``F(u) - F(r)`` with `irwin_hall_cdf_difference`, ``u`` the position of ``x`` on the support."""
        u, distance_to_upper_end, offset = shifted_or_stretched_position_and_offsets(x, c, r, n)
        return irwin_hall_cdf_difference(u, distance_to_upper_end, offset, r, int(n))

    def interval_bounds(self, n: float, r: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[r - d1*r, r + d2*(n - r)]``."""
        return interval_in_two_ended_support(r, d1, d2, n)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the body, tail and step recipes.

        The body recipe's exponents of ``r`` are offset from the multiples of 0.05, so that the axis holds neither of
        the knots 1 and 10.
        """
        n_axis = ParamAxis("n", 2.0, 32.0, 1.0)
        return (
            TwoEndedRecipeKind.BODY.recipe(
                shape_axes=(n_axis,),
                r_axis=ParamAxis("r", -0.48, 1.17, 0.05, ParamNotation.POW10),
                n_tuples=75,
            ),
            TwoEndedRecipeKind.TAIL.recipe(
                shape_axes=(n_axis,),
                r_axis=ParamAxis("r", -2.48, -0.53, 0.05, ParamNotation.POW10),
                n_tuples=150,
            ),
            TwoEndedRecipeKind.STEP.recipe(
                shape_axes=(ParamAxis("n", 40.0, 256.0, 8.0),),
                r_axis=ParamAxis("r", 1.2, 2.1, 0.05, ParamNotation.POW10),
                n_tuples=150,
            ),
        )

    def check_param_tuple_validity(self, n: float, r: float, d1: float, d2: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = IrwinHallCDFParamConditions
        if not (n >= 2.0 and n == math.floor(n)):
            return ParamTupleValidity.new_invalid(conditions.N_IS_INTEGER_OF_AT_LEAST_2)
        elif not 0.0 < r <= 0.5 * n:
            return ParamTupleValidity.new_invalid(conditions.ROOT_LIES_IN_LOWER_HALF_OF_SUPPORT)
        else:
            return check_distribution_param_tuple_validity(
                self._compiled_formula(),
                (n, r, d1, d2),
                interval=self.interval_bounds(n, r, d1, d2),
                is_cdf=True,
                # M_n, the density, is normalized; M_n(r) underflows to 0 for a small r at a large n, and its log is
                # then -inf, so the check that the density at the root is at least 2^-1000 rejects the tuple
                log_density_at_root=irwin_hall_log_density(r, int(n)),
                support=(0.0, n),
            )

    # At n = 2, F(u) = u^2/2 on [0, 1] and 1 - (2 - u)^2/2 on [1, 2], so F(0.5) = 1/8.
    test_cases = (
        # the root, on the knot at 1, at c = 0.1
        FormulaTestCase.value(params={"n": 3.0, "r": 1.0, "d1": 0.5, "d2": 0.4}, x=1.1, c=0.1, expected=0.0),
        # F(1.5) - F(0.5) = 7/8 - 1/8
        FormulaTestCase.value(params={"n": 2.0, "r": 0.5, "d1": 0.5, "d2": 0.5}, x=1.5, c=0.0, expected=0.75),
        # F(1) - F(0.5) = 1/2 - 1/8, at c = 0.5, where u = x*r/(r + c) = 2*0.5/1
        FormulaTestCase.value(params={"n": 2.0, "r": 0.5, "d1": 0.5, "d2": 0.5}, x=2.0, c=0.5, expected=0.375),
        # F(1.25) - F(0.5) = 1 - 0.75^2/2 - 1/8, at c = -0.5, where u = 2 - (2 - x)*(2 - r)/(2 - r - c) = 2 - 1*1.5/2,
        # at x = 1
        FormulaTestCase.value(
            params={"n": 2.0, "r": 0.5, "d1": 0.5, "d2": 0.5}, x=1.0, c=-0.5, expected=0.59375, rtol=1e-14
        ),
        # past the support's ends: -F(0.5) and 1 - F(0.5)
        FormulaTestCase.value(params={"n": 2.0, "r": 0.5, "d1": 0.5, "d2": 0.5}, x=-1.0, c=0.0, expected=-0.125),
        FormulaTestCase.value(params={"n": 2.0, "r": 0.5, "d1": 0.5, "d2": 0.5}, x=3.0, c=0.0, expected=0.875),
        FormulaTestCase.invalid(params={"n": 2.5, "r": 1.0, "d1": 0.5, "d2": 0.4}),  # n not an integer
        FormulaTestCase.invalid(params={"n": 2.0, "r": 1.5, "d1": 0.5, "d2": 0.5}),  # r above n/2
        FormulaTestCase.invalid(params={"n": 32.0, "r": 1e-9, "d1": 0.5, "d2": 0.5}),  # the density, below 2^-1000
        FormulaTestCase.invalid(params={"n": 3.0, "r": 1.0, "d1": 0.0, "d2": 0.4}),  # d1 <= 0
        # the lower bound rounds to the root
        FormulaTestCase.invalid(params={"n": 3.0, "r": 1.0, "d1": 1e-20, "d2": 0.4}),
        # the lower bound lies outside the support
        FormulaTestCase.invalid(params={"n": 3.0, "r": 1.0, "d1": 2.0, "d2": 0.4}),
        # f is about -4*10^-303 at the lower bound, closer to 0 than 2^-1000
        FormulaTestCase.invalid(params={"n": 2.0, "r": 1e-151, "d1": 0.5, "d2": 0.5}),
        FormulaTestCase.interval_bounds(params={"n": 3.0, "r": 1.0, "d1": 1.0, "d2": 1.0}, expected=(0.0, 3.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class IrwinHallCDFPresentation(FormulaPresentation, formula=IrwinHallCDF):
    """This class declares what a reader sees of `IrwinHallCDF`."""

    param_presentations = (
        ParamPresentation(
            "n",
            latex_symbol="n",
            meaning=(
                r"The number of uniform random variables summed, an integer: $\fn{F}$ is a polynomial of degree "
                r"$\param{n}$ between each 2 consecutive integers, the knots of $\fn{F}$."
            ),
        ),
        *ROOT_AND_DISTANCE_PARAM_PRESENTATIONS_IN_TWO_ENDED_SUPPORT,
    )
    definitions = (
        (
            r"\fn{F}(\x)",
            r"\frac{1}{\param{n}!} \sum_{k=0}^{\lfloor \x \rfloor} (-1)^k \binom{\param{n}}{k} "
            r"(\x - k)^{\param{n}}",
        ),
        (r"\tmp{u}", position_in_two_ended_domain_latex(r"\param{n}")),
    )
    expression = r"\fn{F}(\tmp{u}) - \fn{F}(\param{r})"
    interval = interval_in_two_ended_support_latex(r"\param{n}")
    summary = (
        r"The Irwin-Hall CDF on $[0, \param{n}]$, a polynomial between each 2 consecutive integers, shifted down "
        r"by its value at the root."
    )
    notes = (
        r"$\fn{F}$ is the CDF of the Irwin-Hall distribution, of the sum of $\param{n}$ independent random variables "
        r"uniform on $[0, 1]$.",
        ROOT_MOVES_BY_C_NOTE,
        r"The sum that defines $\fn{F}$ cancels badly as $\param{n}$ grows. The code evaluates $\fn{F}$ as $\sum_{k "
        r"\ge 0} M_{\param{n} + 1}(\x - k)$, with $M_m$ the cardinal B-spline of order $m$, by the recursion $M_m(\x) "
        r"= (\x M_{m - 1}(\x) + (m - \x) M_{m - 1}(\x - 1)) / (m - 1)$, whose terms are all positive.",
        SHIFTS_OR_STRETCHES_X_NOTE,
        SHIFTS_OR_STRETCHES_X_OFFSET_NOTE,
        r"Where $|\Delta| \le 1$, the code computes $f$ by a recursion of the differences of $M_m$, whose terms are "
        r"all multiples of $\Delta$, so that $f$ keeps full precision next to the root; further out, the code "
        r"subtracts the 2 values of $\fn{F}$.",
        CDF_SUPPORT_END_NOTE,
        r"The root lies in the lower half of the support, $\param{r} \le \param{n} / 2$: a root in the upper half "
        r"gives the mirror images of the same test problems.",
        r"The uniform CDF, at $\param{n} = 1$, is left out, because it is a straight line.",
    )
    effect_of_c = ShiftsOrStretchesX()
