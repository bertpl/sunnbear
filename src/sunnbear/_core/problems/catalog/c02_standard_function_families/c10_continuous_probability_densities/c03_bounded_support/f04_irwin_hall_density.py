"""This formula is the Irwin-Hall density minus its value at the root, ``p(y) - p(r)``."""

import math

import numba
import numpy as np

from sunnbear._core.problems.catalog.c02_standard_function_families.c10_continuous_probability_densities.helpers import (  # noqa: E501
    DENSITY_PARAM_CONDITIONS,
    DOMAIN_AWARE_NOTE,
    DOMAIN_AWARE_OFFSET_NOTE,
    SUPPORT_END_NOTE,
    SUPPORT_END_PARAM_CONDITIONS,
    domain_aware_position_and_offsets,
    is_density_param_tuple_valid,
)
from sunnbear._core.problems.core import (
    EffectOfC,
    Formula,
    FormulaParam,
    FormulaPresentation,
    FormulaTestCase,
    ParamAxis,
    ParamNotation,
    ParamRecipe,
)

from .helpers import (
    ROOT_AND_DISTANCE_PARAMS_IN_TWO_ENDED_SUPPORT,
    interval_in_two_ended_support,
    interval_in_two_ended_support_latex,
    position_in_two_ended_support_latex,
    two_ended_recipe,
)


class IrwinHallDensity(Formula):
    """`IrwinHallDensity` is ``p(y) - p(r)``, with ``p = M_n``, the Irwin-Hall density on ``[0, n]``.

    ``M_n`` is the density of the sum of ``n`` independent random variables uniform on ``[0, 1]``. It is a polynomial
    of degree ``n - 1`` between each 2 consecutive integers; those integers are its knots, where its ``(n - 1)``th
    derivative jumps.

    The textbook sum ``sum((-1)^k*C(n, k)*(y - k)^(n - 1))/(n - 1)!`` cancels badly as ``n`` grows, so the formula
    evaluates ``M_n`` by the B-spline recursion of `_irwin_hall_density`, whose terms are all positive, and the
    difference next to the root by the recursion of differences of `_irwin_hall_density_difference`. The category's
    docstring describes the form and the other parameters.
    """

    number = (2, 10, 3, 4)
    name = "Irwin-Hall density"
    params = (
        FormulaParam(
            "n",
            latex_symbol="n",
            meaning=(
                r"The number of uniform random variables summed, an integer: $\fn{p}$ is a polynomial of degree "
                r"$\param{n} - 1$ between each 2 consecutive integers, its knots."
            ),
        ),
        *ROOT_AND_DISTANCE_PARAMS_IN_TWO_ENDED_SUPPORT,
    )
    presentation = FormulaPresentation(
        definitions=(
            (
                r"\fn{p}(\x)",
                r"\frac{1}{(\param{n} - 1)!} \sum_{k=0}^{\lfloor \x \rfloor} (-1)^k \binom{\param{n}}{k} "
                r"(\x - k)^{\param{n} - 1}",
            ),
            (r"\tmp{y}", position_in_two_ended_support_latex(r"\param{n}")),
            (r"\tmp{u}", r"\tmp{y} - \param{r}"),
        ),
        expression=r"\fn{p}(\tmp{y}) - \fn{p}(\param{r})",
        interval=interval_in_two_ended_support_latex(r"\param{n}"),
        summary=(
            r"The Irwin-Hall density on $[0, \param{n}]$, a polynomial between each 2 consecutive integers, shifted "
            r"down by its value at the root."
        ),
        notes=(
            r"$\fn{p}$ is the Irwin-Hall density, of the sum of $\param{n}$ independent random variables uniform on "
            r"$[0, 1]$.",
            r"The sum that defines $\fn{p}$ cancels badly as $\param{n}$ grows. The code evaluates $\fn{p}$ by the "
            r"B-spline recursion $M_m(\x) = (\x M_{m - 1}(\x) + (m - \x) M_{m - 1}(\x - 1)) / (m - 1)$, from "
            r"$M_1$, the indicator of $[0, 1)$, up to $\fn{p} = M_{\param{n}}$; the recursion's terms are all "
            r"positive.",
            r"Where $|\tmp{u}| \le 1$, the code computes the difference of the 2 values of $\fn{p}$ by a recursion of "
            r"the differences of $M_m$, whose terms are all multiples of $\tmp{u}$, so that the difference keeps full "
            r"precision next to the root; further out, the code subtracts the 2 values.",
            DOMAIN_AWARE_NOTE,
            DOMAIN_AWARE_OFFSET_NOTE,
            SUPPORT_END_NOTE,
            r"$\fn{p}$ is 0 at both ends of its support, for $\param{n} \ge 2$.",
            r"The exponents of $\param{r}$ on its logarithmic axis are offset from the multiples of 0.05, so that the "
            r"axis holds neither of the knots 1 and 10; a separate recipe puts the root on a knot.",
            r"The knots are visible in the graph of $\fn{p}$ only for $\param{n} \le 3$; for a larger $\param{n}$, "
            r"$\fn{p}$ is a smooth bell, and $\param{n}$ changes mainly its lower tail, the power "
            r"$\x^{\param{n} - 1} / (\param{n} - 1)!$.",
            r"Named case: the triangle density at $\param{n} = 2$. The uniform density, at $\param{n} = 1$, is left "
            r"out, because it is constant. The Bates density, of the mean of the $\param{n}$ uniform random variables, "
            r"is this density on a scaled x-axis.",
        ),
        param_conditions=(
            r"$\param{n} \ge 2$ is an integer",
            r"$0 < \param{r} < \param{n}$",
            *DENSITY_PARAM_CONDITIONS,
            *SUPPORT_END_PARAM_CONDITIONS,
        ),
    )
    effect_of_c = EffectOfC.SHIFTS_X_DOMAIN_AWARE

    @staticmethod
    def parametrized_fun(x: float, c: float, n: float, r: float, d1: float, d2: float) -> float:
        """Evaluate ``p(y) - p(r)`` by `_irwin_hall_density_difference`.

        At or past an end of the support, it evaluates ``p(y) - p(r)`` from ``p = 0``.
        """
        y, distance_to_upper_end, u = domain_aware_position_and_offsets(x, c, r, n)
        if 0.0 < y < math.inf and distance_to_upper_end > 0.0:
            return _irwin_hall_density_difference(int(n), y, r, u)
        else:
            # p is 0 at both ends for n >= 2, and past them. y is inf where x - c, or the lower end's position on the
            # x-axis, overflows; y then lies past or at the upper end
            return -_irwin_hall_density(int(n), r)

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
                summary_start=r"The lower bound on the support's lower end, $\param{d1} = 1$",
            ),
            two_ended_recipe(
                shape_axes=(n_axis,),
                r_axis=r_axis,
                is_bound_at_lower_end=False,
                n_tuples=100,
                summary_start=r"The lower bound inside the support, $\param{d1} < 1$",
            ),
            two_ended_recipe(
                shape_axes=(ParamAxis("n", 3.0, 8.0, 1.0),),
                r_axis=ParamAxis("r", 1.0, 3.0, 1.0),
                is_bound_at_lower_end=False,
                n_tuples=100,
                summary_start=r"The root at a knot, an integer $\param{r}$, with the lower bound inside the support",
            ),
        )

    def is_param_tuple_valid(self, n: float, r: float, d1: float, d2: float) -> bool:
        """Check the parameter conditions listed in the presentation's `param_conditions`."""
        if not (n >= 2.0 and n == math.floor(n) and 0.0 < r < n):
            return False
        else:
            density_at_root = _irwin_hall_density(int(n), r)
            # M_n(r) underflows to 0 for a small r at a large n; its log is then -inf, below the level 2^-1000.
            if density_at_root > 0.0:
                log_density_at_root = math.log(density_at_root)
            else:
                log_density_at_root = -math.inf
            return is_density_param_tuple_valid(
                self._compiled_formula(),
                (n, r, d1, d2),
                interval=self.interval_bounds(n, r, d1, d2),
                log_density_at_root=log_density_at_root,
                support=(0.0, n),
            )

    test_cases = (
        # the root, on the knot at 1, at c = 0.1
        FormulaTestCase.value(params={"n": 3.0, "r": 1.0, "d1": 0.5, "d2": 0.4}, x=1.1, c=0.1, expected=0.0),
        # p(0.75) - p(1) = 0.75^2/2 - 1/2, at c = 1, where y = x*r/(r + c) = 1.5*1/2; p(y) = y^2/2 on [0, 1]
        FormulaTestCase.value(
            params={"n": 3.0, "r": 1.0, "d1": 0.5, "d2": 0.4}, x=1.5, c=1.0, expected=-0.21875, rtol=1e-13
        ),
        # p(2.2) - p(1) = (3 - 2.2)^2/2 - 1/2, at c = -0.5, where y = 3 - (3 - x)*(3 - r)/(3 - r - c) = 3 - 1*2/2.5, at
        # x = 2; p(y) = (3 - y)^2/2 on [2, 3]
        FormulaTestCase.value(
            params={"n": 3.0, "r": 1.0, "d1": 0.5, "d2": 0.4}, x=2.0, c=-0.5, expected=0.32 - 0.5, rtol=1e-13
        ),
        FormulaTestCase.invalid(params={"n": 2.5, "r": 1.0, "d1": 0.5, "d2": 0.4}),  # n not an integer
        FormulaTestCase.invalid(params={"n": 3.0, "r": 3.0, "d1": 0.5, "d2": 0.5}),  # r on the upper end
        FormulaTestCase.invalid(params={"n": 3.0, "r": 1.0, "d1": 0.5, "d2": 0.9}),  # the 2nd root, at 2, inside
        FormulaTestCase.invalid(params={"n": 32.0, "r": 1e-9, "d1": 0.5, "d2": 0.5}),  # the level, below 2^-1000
        FormulaTestCase.invalid(params={"n": 32.0, "r": 1e-12, "d1": 0.5, "d2": 0.5}),  # M_n(r) underflows to 0
        FormulaTestCase.interval_bounds(params={"n": 3.0, "r": 1.0, "d1": 1.0, "d2": 1.0}, expected=(0.0, 3.0)),
    )


# ==================================================================================================
#  Helpers
# ==================================================================================================
# These functions are module-level, because numba cannot compile methods.
@numba.njit
def _irwin_hall_density(n: int, y: float) -> float:
    """Return the Irwin-Hall density ``M_n(y)`` by the B-spline recursion, whose terms are all positive.

    ``M_n`` is the cardinal B-spline of order ``n``: ``M_1`` is the indicator of ``[0, 1)``, and
    ``M_m(z) = (z*M_(m-1)(z) + (m - z)*M_(m-1)(z - 1))/(m - 1)``.
    """
    values = np.zeros(n + 2)
    for k in range(n + 1):
        if 0.0 <= y - k < 1.0:
            values[k] = 1.0
    # values[k] holds M at y - k; each order m updates it in place, in increasing k, so that values[k + 1] still holds
    # M_(m-1)
    for m in range(2, n + 1):
        for k in range(n + 1):
            z = y - k
            values[k] = (z * values[k] + (m - z) * values[k + 1]) / (m - 1)
    return values[0]


@numba.njit
def _irwin_hall_density_difference(n: int, y: float, r: float, u: float) -> float:
    """Return ``M_n(y) - M_n(r)``, with ``M_n`` the Irwin-Hall density of `_irwin_hall_density` and ``u = y - r``.

    For ``|u| <= 1`` the difference ``Delta_m(z) = M_m(z + u) - M_m(z)`` follows the recursion of ``M_m`` with 1 more
    term:

        Delta_m(z) = (z*Delta_(m-1)(z) + (m - z)*Delta_(m-1)(z - 1) + u*(M_(m-1)(z + u) - M_(m-1)(z + u - 1)))/(m - 1)

    Every term is a multiple of ``u``, so the difference keeps full precision next to the root. For a larger ``|u|``
    that recursion's terms grow far beyond the difference, and the function subtracts the 2 values of ``M_n``.

    The sign of ``u``, not the value of ``y``, decides on which side of a knot ``y`` lies when the recursion sets up
    ``M_1``: next to a root on a knot, ``y`` can round onto the knot while ``u`` is not 0, and the side of ``y`` must
    agree with the sign of ``u``.
    """
    if abs(u) > 1.0:
        return _irwin_hall_density(n, y) - _irwin_hall_density(n, r)
    else:
        values_at_y = np.zeros(n + 2)
        differences = np.zeros(n + 2)
        for k in range(n + 1):
            if k - r <= u < k + 1 - r:
                values_at_y[k] = 1.0
                differences[k] = 1.0
            if 0.0 <= r - k < 1.0:
                differences[k] -= 1.0
        for m in range(2, n + 1):
            for k in range(n + 1):
                z = r - k
                differences[k] = (
                    z * differences[k] + (m - z) * differences[k + 1] + u * (values_at_y[k] - values_at_y[k + 1])
                ) / (m - 1)
                z_at_y = y - k
                values_at_y[k] = (z_at_y * values_at_y[k] + (m - z_at_y) * values_at_y[k + 1]) / (m - 1)
        return differences[0]
