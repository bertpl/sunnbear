"""This formula is the associated Legendre polynomial, scaled by a constant, ``N*P_l^m((x - c)/(1 + abs(c)))``."""

import math

from sunnbear._core.problems.catalog.c02_standard_function_families.shift_or_stretch_helpers import (
    shifts_or_stretches_x_note,
)
from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamConditionsEnum,
    ParamNotation,
    ParamRecipe,
    ParamRounding,
    ParamSubsetGrid,
    ParamTupleValidity,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsOrStretchesX
from sunnbear._core.utils.math_functions import HIGHEST_N_DECADES_OF_FUNCTION_VALUES

# With ``u = (x - c)/(1 + abs(c))``, f has the factor ``(1 - u^2)^(m/2)``. On the interval ``[-1 + d1, 1 - d2]`` at
# ``c = 0``, that factor is at least ``min(d1, d2)^(m/2)``.
#
# Some solvers square the function's values, and the square of a much smaller value would underflow to 0. A parameter
# tuple is therefore valid only if the decimal logarithm of ``min(d1, d2)^(m/2)`` is at least minus half of
# `HIGHEST_N_DECADES_OF_FUNCTION_VALUES`.
_LOWEST_LOG10_OF_DISTANCE_POWER = -0.5 * HIGHEST_N_DECADES_OF_FUNCTION_VALUES


class AssociatedLegendrePolynomialParamConditions(ParamConditionsEnum):
    """This enum holds the conditions on the parameters of `AssociatedLegendrePolynomial`."""

    N_IS_ODD_AND_POSITIVE = (
        r"$\param{n}$ is an odd integer of at least 1, because for an even $\param{n}$ the function has the same sign "
        r"next to both ends of the domain"
    )
    M_IS_POSITIVE_INTEGER = (
        r"$\param{m}$ is an integer of at least 1, so that the function fades to 0 at both ends of the domain"
    )
    BOUNDS_LIE_INSIDE_DOMAIN = (
        r"$0 < \param{d1} < 1$ and $0 < \param{d2} < 1$, so that both bounds lie inside the domain, on either side of "
        r"the middle root"
    )
    FUNCTION_VALUES_ARE_SQUARABLE = (
        r"$\min(\param{d1}, \param{d2})^{\param{m}/2} \ge 10^{-150}$, because some solvers square the function's "
        r"values, and the square of a much smaller value would underflow to 0; this power is a lower limit of the "
        r"factor $(1 - \tmp{u}^2)^{\param{m}/2}$ of $f$ on the interval, for $\c = 0$"
    )
    BOUNDS_HAVE_OPPOSITE_SIGNS = (
        r"$f$ has opposite signs at the 2 bounds, for $\c = 0$, so that the interval holds an odd number of roots"
    )


class AssociatedLegendrePolynomial(Formula):
    """`AssociatedLegendrePolynomial` is ``N*P_l^m(u)`` at ``u = (x - c)/(1 + abs(c))``, on ``[-1 + d1, 1 - d2]``.

    ``P_l^m(u)``, of degree ``l`` and order ``m``, is ``(-1)^m*(1 - u^2)^(m/2)`` times the ``m``-th derivative of the
    Legendre polynomial ``P_l(u)``. Its domain is ``[-1, 1]``, where it has ``l - m`` roots between the 2 ends and is 0
    at both ends.

    For an odd ``m``, ``P_l^m(u)`` is not a polynomial in the strict sense, because of the square root.

    ``N = (-1)^m*sqrt((2*l + 1)*(l - m)!/(2*(l + m)!))`` scales the function so that the area under its square, over the
    whole domain, is 1. It also removes the sign ``(-1)^m``. Without ``N``, the values would overflow for a high order.

    - ``n`` is the number of roots inside the domain, an odd integer. The degree is ``l = m + n``.
    - ``m`` is the order, an integer of at least 1. The higher it is, the flatter the function next to both ends of the
      domain.
    - ``d1`` is the distance from the lower end of the domain to the lower bound, above 0 and below 1.
    - ``d2`` is the distance from the upper bound to the upper end of the domain, above 0 and below 1.

    A tuple is valid only when f has opposite signs at the 2 bounds. An interval that cuts off some of the ``n`` roots
    is therefore valid if it holds an odd number of them.

    ``c`` stretches x about -1 where it is positive, and about 1 where it is negative, and so moves the middle root from
    0 to ``c``.

    A shift of x by ``c`` could move an end of the domain into the interval, and beyond the domain the function takes
    the square root of a negative number for an odd ``m``.

    References:
        - NIST Digital Library of Mathematical Functions, §14.6(i), for the definition, where the function is called the
          Ferrers function of the first kind. https://dlmf.nist.gov/14.6
        - NIST Digital Library of Mathematical Functions, §14.17(iii), for the area under the square of the function.
          https://dlmf.nist.gov/14.17
        - NIST Digital Library of Mathematical Functions, §14.10, for the recurrence. https://dlmf.nist.gov/14.10
    """

    number = (2, 1, 2, 11)
    name = "Associated Legendre polynomial"
    stable_id = "tajcqnkn"
    param_names = ("n", "m", "d1", "d2")
    param_conditions = (AssociatedLegendrePolynomialParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, n: float, m: float, d1: float, d2: float) -> float:
        """Evaluate ``N*P_l^m(u)`` with a recurrence over the degree, which takes ``n`` steps from ``m`` to ``l``.

        No step overflows, while a recurrence of ``P_k^m`` itself would overflow for a high order.
        """
        # --- u and 1 - u^2 ----------------------
        # 1 - u^2 is the product of 1 + u and 1 - u. Next to an end of the domain, 1 of these 2 factors is small, and
        # is computed there from the exact difference between x and that end.
        stretch_factor = 1.0 / (1.0 + abs(c))
        u = (x - c) * stretch_factor
        if c > 0.0:
            one_plus_u = (1.0 + x) * stretch_factor
            one_minus_u = (1.0 - x + 2.0 * c) * stretch_factor
        else:
            one_plus_u = (1.0 + x - 2.0 * c) * stretch_factor
            one_minus_u = (1.0 - x) * stretch_factor
        one_minus_square_of_u = one_plus_u * one_minus_u

        # --- F_m(u) -----------------------------
        # F_k(u) is N*P_k^m(u) with the N of degree k. The recurrence below starts from F_(m-1)(u) = 0 and F_m(u).
        #
        # F_m(u) is F_m(0)*(1 - u^2)^(m/2), and the square of F_m(0) is (m + 1/2) times the product over i = 1..m of
        # (2*i - 1)/(2*i)
        square_of_f_m_at_0 = m + 0.5
        for i in range(1, int(m) + 1):
            square_of_f_m_at_0 *= (2 * i - 1) / (2 * i)
        value_previous = 0.0
        value = math.sqrt(square_of_f_m_at_0) * one_minus_square_of_u ** (0.5 * m)

        # --- recurrence from F_m(u) to F_l(u) ---
        # F_k(u) = v_k*(u*F_(k-1)(u) - F_(k-2)(u)/v_(k-1)), with v_k = sqrt((4*k^2 - 1)/(k^2 - m^2)), which follows from
        # the recurrence of P_k^m
        for i in range(1, int(n) + 1):
            k = m + i
            v = math.sqrt((2.0 * k - 1.0) * (2.0 * k + 1.0) / ((k - m) * (k + m)))
            # at the first step, where v_(k-1) is infinite, its reciprocal is computed as exactly 0
            reciprocal_of_previous_v = math.sqrt((k - 1.0 - m) * (k - 1.0 + m) / ((2.0 * k - 3.0) * (2.0 * k - 1.0)))
            value_previous, value = value, v * (u * value - reciprocal_of_previous_v * value_previous)
        return value

    def interval_bounds(self, n: float, m: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[-1 + d1, 1 - d2]``."""
        return (-1.0 + d1, 1.0 - d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 3 recipes: 1 root at low orders, many roots at low orders, and high orders.

        - 1 root: ``m`` from 1 to 50, and both distances from 2^-40 to 1/2.
        - Many roots: ``n`` from 3 to 1025, ``m`` from 1 to 50, and both distances from 2^-40 to 2^-4.
        - High orders: ``n`` from 3 to 65, ``m`` from 32 to 4096, and both distances from 0 to 1.

        `check_param_tuple_validity` drops the tuples with a distance of 0 or 1, those whose interval holds an even
        number of roots, and those whose bounds lie too close to an end of the domain for their order.
        """
        return (
            ParamSubsetGrid(
                axes=(
                    ParamAxis("n", 1.0, 1.0, 1.0),
                    ParamAxis("m", 1.0, 50.0, 1.0),
                    ParamAxis("d1", -40.0, -1.0, 0.5, ParamNotation.POW2),
                    ParamAxis("d2", -40.0, -1.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=180,
                summary=(
                    "The root lies in the middle, between 2 waves that fade to 0 at both ends of the domain. The "
                    "higher the order, the flatter these ends and the harder the test problems."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("n", 1.0, 10.0, 0.25, ParamNotation.POW2, ParamRounding.NEAREST_ODD_INTEGER),
                    ParamAxis("m", 1.0, 50.0, 1.0),
                    ParamAxis("d1", -40.0, -4.0, 0.5, ParamNotation.POW2),
                    ParamAxis("d2", -40.0, -4.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=230,
                summary=(
                    "The interval holds from a few to about 1000 roots, on waves that fade to 0 at both ends of the "
                    "domain. Test problems get harder with a higher order. Test problems with more roots are left out, "
                    "because each root adds to the time that a function value takes."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("n", 1.0, 6.0, 0.25, ParamNotation.POW2, ParamRounding.NEAREST_ODD_INTEGER),
                    ParamAxis("m", 5.0, 12.0, 0.25, ParamNotation.POW2, ParamRounding.NEAREST_INTEGER),
                    ParamAxis("d1", 0.0, 1.0, 0.05),
                    ParamAxis("d2", 0.0, 1.0, 0.05),
                ),
                n_tuples=470,
                summary=(
                    "The high order squeezes the waves toward the middle, in some test problems so strongly that the "
                    "rest of the interval is nearly flat. The closer the bounds to the ends of the domain, the harder "
                    "the test problems."
                ),
            ),
        )

    def check_param_tuple_validity(self, n: float, m: float, d1: float, d2: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = AssociatedLegendrePolynomialParamConditions
        if not (n >= 1.0 and n % 2.0 == 1.0):
            return ParamTupleValidity.new_invalid(conditions.N_IS_ODD_AND_POSITIVE)
        elif not (m >= 1.0 and m == math.floor(m)):
            return ParamTupleValidity.new_invalid(conditions.M_IS_POSITIVE_INTEGER)
        elif not (0.0 < d1 < 1.0 and 0.0 < d2 < 1.0):
            return ParamTupleValidity.new_invalid(conditions.BOUNDS_LIE_INSIDE_DOMAIN)
        elif not 0.5 * m * math.log10(min(d1, d2)) >= _LOWEST_LOG10_OF_DISTANCE_POWER:
            return ParamTupleValidity.new_invalid(conditions.FUNCTION_VALUES_ARE_SQUARABLE)
        elif not self._has_opposite_signs_at_bounds(n, m, d1, d2):
            return ParamTupleValidity.new_invalid(conditions.BOUNDS_HAVE_OPPOSITE_SIGNS)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        # N*P_2^1(u) = sqrt(15)/2*u*sqrt(1 - u^2)
        FormulaTestCase.value(
            params={"n": 1.0, "m": 1.0, "d1": 0.25, "d2": 0.125}, x=0.6, c=0.0, expected=0.24 * math.sqrt(15.0)
        ),
        FormulaTestCase.value(
            params={"n": 1.0, "m": 1.0, "d1": 0.25, "d2": 0.125}, x=-0.6, c=0.0, expected=-0.24 * math.sqrt(15.0)
        ),
        # c = 1/8 stretches x about -1, so x = 0.8 is u = 0.6
        FormulaTestCase.value(
            params={"n": 1.0, "m": 1.0, "d1": 0.25, "d2": 0.125}, x=0.8, c=0.125, expected=0.24 * math.sqrt(15.0)
        ),
        # c = -1/8 stretches x about 1, so x = 0.55 is u = 0.6
        FormulaTestCase.value(
            params={"n": 1.0, "m": 1.0, "d1": 0.25, "d2": 0.125}, x=0.55, c=-0.125, expected=0.24 * math.sqrt(15.0)
        ),
        # c moves the middle root to x = c
        FormulaTestCase.value(params={"n": 1.0, "m": 1.0, "d1": 0.25, "d2": 0.125}, x=0.125, c=0.125, expected=0.0),
        # an even order: N*P_3^2(u) = sqrt(105)/4*u*(1 - u^2)
        FormulaTestCase.value(
            params={"n": 1.0, "m": 2.0, "d1": 0.25, "d2": 0.125}, x=0.6, c=0.0, expected=0.096 * math.sqrt(105.0)
        ),
        # 3 roots: N*P_4^1(u) = sqrt(9/40)*5/2*(7*u^3 - 3*u)*sqrt(1 - u^2)
        FormulaTestCase.value(
            params={"n": 3.0, "m": 1.0, "d1": 0.25, "d2": 0.125}, x=0.6, c=0.0, expected=-0.576 * math.sqrt(0.225)
        ),
        FormulaTestCase.invalid(params={"n": 2.0, "m": 1.0, "d1": 0.25, "d2": 0.125}),  # an even number of roots
        FormulaTestCase.invalid(params={"n": 1.5, "m": 1.0, "d1": 0.25, "d2": 0.125}),
        FormulaTestCase.invalid(params={"n": -1.0, "m": 1.0, "d1": 0.25, "d2": 0.125}),
        FormulaTestCase.invalid(params={"n": 1.0, "m": 0.0, "d1": 0.25, "d2": 0.125}),
        FormulaTestCase.invalid(params={"n": 1.0, "m": 1.5, "d1": 0.25, "d2": 0.125}),
        FormulaTestCase.invalid(params={"n": 1.0, "m": 1.0, "d1": 0.0, "d2": 0.125}),  # a bound on an end of the domain
        FormulaTestCase.invalid(params={"n": 1.0, "m": 1.0, "d1": 0.25, "d2": 0.0}),
        FormulaTestCase.invalid(params={"n": 1.0, "m": 1.0, "d1": 1.0, "d2": 0.125}),  # the middle root on a bound
        FormulaTestCase.invalid(params={"n": 1.0, "m": 1.0, "d1": 0.25, "d2": 1.0}),
        FormulaTestCase.invalid(params={"n": 1.0, "m": 1000.0, "d1": 0.25, "d2": 0.125}),  # f too small at a bound
        # the upper bound cuts off the highest of the 3 roots, sqrt(3/7)
        FormulaTestCase.invalid(params={"n": 3.0, "m": 1.0, "d1": 0.25, "d2": 0.5}),
        FormulaTestCase.interval_bounds(params={"n": 1.0, "m": 1.0, "d1": 0.25, "d2": 0.125}, expected=(-0.75, 0.875)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class AssociatedLegendrePolynomialPresentation(FormulaPresentation, formula=AssociatedLegendrePolynomial):
    """This class declares what a reader sees of `AssociatedLegendrePolynomial`."""

    param_presentations = (
        ParamPresentation(
            "n",
            latex_symbol="n",
            meaning="The number of roots between -1 and 1, the 2 ends of the function's domain. It is odd.",
        ),
        ParamPresentation(
            "m",
            latex_symbol="m",
            meaning="The order. The higher it is, the flatter the function next to both ends of the domain.",
        ),
        ParamPresentation(
            "d1",
            latex_symbol="d_1",
            meaning="The distance from the lower end of the domain, at -1, to the lower bound of the interval.",
        ),
        ParamPresentation(
            "d2",
            latex_symbol="d_2",
            meaning="The distance from the upper bound of the interval to the upper end of the domain, at 1.",
        ),
    )
    definitions = (
        (r"\tmp{u}", r"\frac{\x - \c}{1 + |\c|}"),
        (r"\tmp{\ell}", r"\param{m} + \param{n}"),
        (
            r"\tmp{N}",
            r"(-1)^{\param{m}} \sqrt{\frac{(2 \tmp{\ell} + 1) (\tmp{\ell} - \param{m})!}"
            r"{2 (\tmp{\ell} + \param{m})!}}",
        ),
    )
    expression = r"\tmp{N} P_{\tmp{\ell}}^{\param{m}}(\tmp{u})"
    interval = r"[-1 + \param{d1}, 1 - \param{d2}]"
    summary = (
        "The associated Legendre polynomial, which describes the angular part of the hydrogen atom's orbitals. Its "
        "roots lie on waves that fade to 0 at both ends of its domain. The higher the order, the flatter these ends."
    )
    notes = (
        r"$P_{\tmp{\ell}}^{\param{m}}$ is the associated Legendre polynomial of degree $\tmp{\ell}$ and order "
        r"$\param{m}$, which is defined for $\x$ from -1 to 1 as $$P_{\tmp{\ell}}^{\param{m}}(\x) = (-1)^{\param{m}} "
        r"(1 - \x^2)^{\param{m}/2} \frac{d^{\param{m}}}{d\x^{\param{m}}} P_{\tmp{\ell}}(\x),$$ with $P_{\tmp{\ell}}$ "
        r"the Legendre polynomial. For an odd $\param{m}$, it is not a polynomial in the strict sense, because of the "
        r"square root.",
        r"The constant $\tmp{N}$ scales the function so that the area under its square, over the whole domain, is 1. "
        r"It also removes the sign $(-1)^{\param{m}}$. Without $\tmp{N}$, the values would overflow for a high order.",
        r"The middle root lies at $\x = \c$, and any other roots lie symmetrically around it.",
        shifts_or_stretches_x_note(),
        r"$\x$ is stretched about -1 for $\c > 0$ and about 1 for $\c < 0$, so it is stretched for every $\c$ except "
        r"0. A shift could move an end of the domain into the interval, and beyond the domain the function takes the "
        r"square root of a negative number for an odd $\param{m}$.",
        r"$1 - \tmp{u}^2$ is computed as the product of $1 + \tmp{u}$ and $1 - \tmp{u}$. Next to an end of the "
        r"domain, where $f$ is close to 0, 1 of these 2 factors is small, and it is computed from the exact distance "
        r"of $\x$ to that end. The product therefore keeps full precision there.",
    )
    effect_of_c = ShiftsOrStretchesX()
