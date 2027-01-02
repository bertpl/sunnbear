"""This formula is the Irwin-Hall density minus its value at the root, ``p(u) - p(r)``."""

import math

from sunnbear._core.problems.catalog.c02_standard_function_families.distribution_formula_helpers import (
    ROOT_AND_DISTANCE_PARAM_NAMES,
    ROOT_AND_DISTANCE_PARAM_PRESENTATIONS_IN_TWO_ENDED_SUPPORT,
    ROOT_MOVES_BY_C_NOTE,
    SHIFTS_OR_STRETCHES_X_NOTE,
    SHIFTS_OR_STRETCHES_X_OFFSET_NOTE,
    SUPPORT_END_NOTE,
    DensityParamConditions,
    DensitySupportEndParamConditions,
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
from sunnbear._core.utils.math_functions import (
    irwin_hall_density,
    irwin_hall_density_difference,
    irwin_hall_log_density,
)

from .helpers import EASIER_WHEN_INTERVAL_STARTS_INSIDE_SUPPORT_REMARK, two_ended_recipe


class IrwinHallDensityParamConditions(ParamConditionsEnum):
    """`IrwinHallDensityParamConditions` holds the conditions on the parameters of `IrwinHallDensity`."""

    N_IS_INTEGER_OF_AT_LEAST_2 = r"$\param{n} \ge 2$ is an integer"
    R_IS_BETWEEN_0_AND_N = r"$0 < \param{r} < \param{n}$"


class IrwinHallDensity(Formula):
    """`IrwinHallDensity` is ``p(u) - p(r)``, with ``p = M_n``, the Irwin-Hall density on ``[0, n]``.

    ``M_n`` is the density of the sum of ``n`` independent random variables uniform on ``[0, 1]``. It is a polynomial
    of degree ``n - 1`` between each 2 consecutive integers; those integers are its knots, where its ``(n - 1)``th
    derivative jumps.

    With ``u`` and ``offset = u - r`` from `shifted_or_stretched_position_and_offsets`, the formula computes
    ``M_n(u) - M_n(r)`` by `irwin_hall_density_difference`, which keeps full precision next to the root. The
    category's docstring describes the form and the other parameters.
    """

    number = (2, 8, 3, 4)
    name = "Irwin-Hall density"
    stable_id = "e2km949j"
    param_names = ("n", *ROOT_AND_DISTANCE_PARAM_NAMES)
    param_conditions = (IrwinHallDensityParamConditions, DensityParamConditions, DensitySupportEndParamConditions)

    @staticmethod
    def parametrized_fun(x: float, c: float, n: float, r: float, d1: float, d2: float) -> float:
        """Evaluate ``p(u) - p(r)`` by `irwin_hall_density_difference`.

        At or past an end of the support, it evaluates ``p(u) - p(r)`` from ``p = 0``.
        """
        u, distance_to_upper_end, offset = shifted_or_stretched_position_and_offsets(x, c, r, n)
        if 0.0 < u < math.inf and distance_to_upper_end > 0.0:
            return irwin_hall_density_difference(u, offset, r, int(n))
        else:
            # p is 0 at both ends for n >= 2, and past them. u is inf where x - c, or the lower end's position on the
            # x-axis, overflows; u then lies past or at the upper end
            return -irwin_hall_density(r, int(n))

    def interval_bounds(self, n: float, r: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[r - d1*r, r + d2*(n - r)]``."""
        return interval_in_two_ended_support(r, d1, d2, n)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the 3 recipes: the lower bound on the lower end, inside the support, and the root at a knot."""
        n_axis = ParamAxis("n", 2.0, 32.0, 1.0)
        r_axis = ParamAxis("r", -2.48, 1.17, 0.05, ParamNotation.POW10)
        return (
            two_ended_recipe(
                shape_axes=(n_axis,),
                r_axis=r_axis,
                is_bound_at_lower_end=True,
                n_tuples=100,
                remark="The flatter the density is there, the harder the test problems.",
            ),
            two_ended_recipe(
                shape_axes=(n_axis,),
                r_axis=r_axis,
                is_bound_at_lower_end=False,
                n_tuples=100,
                remark=EASIER_WHEN_INTERVAL_STARTS_INSIDE_SUPPORT_REMARK,
            ),
            two_ended_recipe(
                shape_axes=(ParamAxis("n", 3.0, 8.0, 1.0),),
                r_axis=ParamAxis("r", 1.0, 3.0, 1.0),
                is_bound_at_lower_end=False,
                n_tuples=100,
                summary_start="The root lies at a knot, where 2 of the density's polynomial pieces meet.",
                remark="These are among the easiest test problems of this formula.",
            ),
        )

    def check_param_tuple_validity(self, n: float, r: float, d1: float, d2: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = IrwinHallDensityParamConditions
        if not (n >= 2.0 and n == math.floor(n)):
            return ParamTupleValidity.new_invalid(conditions.N_IS_INTEGER_OF_AT_LEAST_2)
        elif not 0.0 < r < n:
            return ParamTupleValidity.new_invalid(conditions.R_IS_BETWEEN_0_AND_N)
        else:
            return check_distribution_param_tuple_validity(
                self._compiled_formula(),
                (n, r, d1, d2),
                interval=self.interval_bounds(n, r, d1, d2),
                # M_n(r) underflows to 0 for a small r at a large n; its log is then -inf, so the check that p(r) is
                # at least 2^-1000 rejects the tuple
                log_density_at_root=irwin_hall_log_density(r, int(n)),
                support=(0.0, n),
            )

    test_cases = (
        # the root, on the knot at 1, at c = 0.1
        FormulaTestCase.value(params={"n": 3.0, "r": 1.0, "d1": 0.5, "d2": 0.4}, x=1.1, c=0.1, expected=0.0),
        # p(0.75) - p(1) = 0.75^2/2 - 1/2, at c = 1, where u = x*r/(r + c) = 1.5*1/2; p(u) = u^2/2 on [0, 1]
        FormulaTestCase.value(
            params={"n": 3.0, "r": 1.0, "d1": 0.5, "d2": 0.4}, x=1.5, c=1.0, expected=-0.21875, rtol=1e-13
        ),
        # p(2.2) - p(1) = (3 - 2.2)^2/2 - 1/2, at c = -0.5, where u = 3 - (3 - x)*(3 - r)/(3 - r - c) = 3 - 1*2/2.5, at
        # x = 2; p(u) = (3 - u)^2/2 on [2, 3]
        FormulaTestCase.value(
            params={"n": 3.0, "r": 1.0, "d1": 0.5, "d2": 0.4}, x=2.0, c=-0.5, expected=0.32 - 0.5, rtol=1e-13
        ),
        FormulaTestCase.invalid(params={"n": 2.5, "r": 1.0, "d1": 0.5, "d2": 0.4}),  # n not an integer
        FormulaTestCase.invalid(params={"n": 3.0, "r": 3.0, "d1": 0.5, "d2": 0.5}),  # r on the upper end
        FormulaTestCase.invalid(params={"n": 3.0, "r": 1.0, "d1": 0.5, "d2": 0.9}),  # the 2nd root, at 2, inside
        FormulaTestCase.invalid(params={"n": 32.0, "r": 1e-9, "d1": 0.5, "d2": 0.5}),  # the level, below 2^-1000
        FormulaTestCase.invalid(params={"n": 32.0, "r": 1e-12, "d1": 0.5, "d2": 0.5}),  # M_n(r) underflows to 0
        FormulaTestCase.invalid(params={"n": 3.0, "r": 1.0, "d1": 0.0, "d2": 0.4}),  # d1 <= 0
        # the lower bound lies outside the support
        FormulaTestCase.invalid(params={"n": 3.0, "r": 1.0, "d1": 2.0, "d2": 0.4}),
        # f is about -10^-303 at the lower bound, closer to 0 than 2^-1000
        FormulaTestCase.invalid(params={"n": 3.0, "r": 1e-150, "d1": 0.001, "d2": 0.5}),
        FormulaTestCase.interval_bounds(params={"n": 3.0, "r": 1.0, "d1": 1.0, "d2": 1.0}, expected=(0.0, 3.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class IrwinHallDensityPresentation(FormulaPresentation, formula=IrwinHallDensity):
    """This class declares what a reader sees of `IrwinHallDensity`."""

    param_presentations = (
        ParamPresentation(
            "n",
            latex_symbol="n",
            meaning=(
                r"The number of uniform random variables summed, an integer: $\fn{p}$ is a polynomial of degree "
                r"$\param{n} - 1$ between each 2 consecutive integers, its knots."
            ),
        ),
        *ROOT_AND_DISTANCE_PARAM_PRESENTATIONS_IN_TWO_ENDED_SUPPORT,
    )
    definitions = (
        (
            r"\fn{p}(\x)",
            r"\frac{1}{(\param{n} - 1)!} \sum_{k=0}^{\lfloor \x \rfloor} (-1)^k \binom{\param{n}}{k} "
            r"(\x - k)^{\param{n} - 1}",
        ),
        (r"\tmp{u}", position_in_two_ended_domain_latex(r"\param{n}")),
    )
    expression = r"\fn{p}(\tmp{u}) - \fn{p}(\param{r})"
    interval = interval_in_two_ended_support_latex(r"\param{n}")
    summary = (
        r"The Irwin-Hall density on $[0, \param{n}]$, a polynomial between each 2 consecutive integers, shifted "
        r"down by its value at the root."
    )
    notes = (
        r"$\fn{p}$ is the Irwin-Hall density, of the sum of $\param{n}$ independent random variables uniform on $[0, "
        r"1]$.",
        ROOT_MOVES_BY_C_NOTE,
        r"The sum that defines $\fn{p}$ cancels badly as $\param{n}$ grows. The code evaluates $\fn{p}$ by the "
        r"B-spline recursion $M_m(\x) = (\x M_{m - 1}(\x) + (m - \x) M_{m - 1}(\x - 1)) / (m - 1)$, from $M_1$, the "
        r"indicator of $[0, 1)$, up to $\fn{p} = M_{\param{n}}$; the recursion's terms are all positive.",
        SHIFTS_OR_STRETCHES_X_NOTE,
        SHIFTS_OR_STRETCHES_X_OFFSET_NOTE,
        r"Where $|\Delta| \le 1$, the code computes the difference of the 2 values of $\fn{p}$ by a recursion of the "
        r"differences of $M_m$, whose terms are all multiples of $\Delta$, so that the difference keeps full precision "
        r"next to the root; further out, the code subtracts the 2 values.",
        SUPPORT_END_NOTE,
        r"$\fn{p}$ is 0 at both ends of its support, for $\param{n} \ge 2$.",
        r"The exponents of $\param{r}$ on its logarithmic axis are offset from the multiples of 0.05, so that the axis "
        r"holds neither of the knots 1 and 10; a separate recipe puts the root on a knot.",
        r"The knots are visible in the graph of $\fn{p}$ only for $\param{n} \le 3$; for a larger $\param{n}$, "
        r"$\fn{p}$ is a smooth bell, and $\param{n}$ changes mainly its lower tail, the power $\x^{\param{n} - 1} / "
        r"(\param{n} - 1)!$.",
        r"The triangle density, at $\param{n} = 2$, gives no valid test problem, because the function is a straight "
        r"line on each of the recipes' intervals there. The uniform density, at $\param{n} = 1$, is left out, because "
        r"it is constant. The Bates density, of the mean of the $\param{n}$ uniform random variables, is this density "
        r"on a scaled x-axis.",
    )
    effect_of_c = ShiftsOrStretchesX()
