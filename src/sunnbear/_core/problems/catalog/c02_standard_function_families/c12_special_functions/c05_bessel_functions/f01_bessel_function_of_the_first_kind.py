"""This formula is the Bessel function of the first kind minus its value at the root, ``J_nu(x - c) - J_nu(r)``."""

from sunnbear._core.problems.catalog.c02_standard_function_families.formula_helpers import (
    offset_from_root,
    offset_from_root_note,
)
from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamNotation,
    ParamProductGrid,
    ParamRecipe,
    ParamSubsetGrid,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY
from sunnbear._core.utils.math_functions import bessel_jv_difference, bessel_jv_of_sum

from .bessel_function_zeros_and_extrema import BESSEL_J_EXTREMA, BESSEL_J_ZEROS

# The tables hold the orders nu = 0, 1/4, ..., 20, and the zeros and extrema up to the index `_LARGEST_ZERO_INDEX` + 1.
_ORDERS_PER_UNIT = 4.0
_LARGEST_ORDER = 20.0
_LARGEST_ZERO_INDEX = 16.0


class BesselFunctionOfTheFirstKind(Formula):
    """`BesselFunctionOfTheFirstKind` is ``J_nu(x - c) - J_nu(r)`` on the interval ``[j - d1, j + d2]``.

    ``J_nu`` is the Bessel function of the first kind of the real order ``nu``. It starts as ``(x/2)^nu/Gamma(nu + 1)``
    at ``x = 0``, flat for a large order, rises to its first maximum about ``nu`` from 0, and then oscillates, with an
    amplitude that shrinks as ``sqrt(2/(pi*x))``, and zeros whose spacing falls toward ``pi``.

    - ``nu`` is the order, a multiple of 1/4 from 0 to 20.
    - ``m`` picks the zero ``j = j_(nu,m)``, the ``m``-th positive zero of ``J_nu``, from `BESSEL_J_ZEROS`.
    - ``d`` is the root's offset from the zero, at ``c = 0``: ``r = j + d``. At ``d = 0`` the root is the zero, and
      otherwise a crossing of the level ``J_nu(r)``.
    - ``d1`` and ``d2`` are the distances from the zero to the lower and the upper bound.

    A tuple is valid only when the interval holds 1 root at ``c = 0``:

    - at ``d = 0``, the interval lies between the zeros next to ``j``, and above 0, so that it may hold the extrema on
      either side of ``j``; for ``m = 1``, its lower bound may lie in the flat start of a large order;
    - otherwise, the interval holds the root and lies between the 2 extrema around ``j``, from `BESSEL_J_EXTREMA`,
      where ``J_nu`` is monotonic.

    ``c`` shifts x, so the root lies at ``x = r + c``.

    The formula computes ``J_nu(r + u) - J_nu(r)`` with `bessel_jv_difference`, where ``u = x - c - r``; next to the
    root, `bessel_jv_difference` sums the Taylor series of ``J_nu`` about ``r``, from its first term
    ``J_nu'(r)*u`` on, so that the difference does not cancel. At ``d = 0``, ``J_nu(r)`` is 0, and the formula computes
    ``J_nu(r + u)`` with `bessel_jv_of_sum`, with ``r`` the float64 nearest to the zero: ``J_nu(r)`` plus the same
    series next to the root, so that the sign of the formula is right also closer to the zero than the spacing of the
    floats there.

    References:
        - NIST Digital Library of Mathematical Functions, §10.2 for the definition, and §10.21 for the zeros.
          https://dlmf.nist.gov/10.2
    """

    number = (2, 12, 5, 1)
    name = "Bessel function of the first kind"
    param_names = ("nu", "m", "d", "d1", "d2")

    @staticmethod
    def parametrized_fun(x: float, c: float, nu: float, m: float, d: float, d1: float, d2: float) -> float:
        """Evaluate ``J_nu(r + u)`` at ``d = 0``, and otherwise ``J_nu(r + u) - J_nu(r)``, at ``u = x - c - r``."""
        r = BESSEL_J_ZEROS[int(_ORDERS_PER_UNIT * nu), int(m) - 1] + d
        if d == 0.0:
            return bessel_jv_of_sum(nu, offset_from_root(x, c, r), r)
        else:
            return bessel_jv_difference(nu, offset_from_root(x, c, r), r)

    def interval_bounds(self, nu: float, m: float, d: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[j - d1, j + d2]``, with ``j`` the ``m``-th positive zero of ``J_nu``."""
        zero = float(BESSEL_J_ZEROS[int(_ORDERS_PER_UNIT * nu), int(m) - 1])
        return (zero - d1, zero + d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 3 recipes: intervals around a zero, around the first zero from the flat start, and level crossings.

        The orders ``nu`` run from 0 to 20 in steps of 1.25, so that they hold integer, half-integer and quarter-integer
        orders; the zeros ``m`` are 1, 2, 4, 8 and 16, from the first zero, next to the start of ``J_nu``, to zeros
        whose spacing is close to ``pi``.

        - The zeros: ``d = 0``, with ``d1`` and ``d2`` from 1/16, where ``J_nu`` on the interval is close to a line,
          to 2, where the interval holds the extrema on both sides of the zero.
        - The first zero from the flat start: ``m = 1`` and ``d = 0``, for the orders from 2.5 up, with the lower
          bound from 4 to 24 below the zero, deep in the flat start ``(x/2)^nu/Gamma(nu + 1)`` of a large order.
        - The level crossings: ``d`` from -1.1 to 1.1, with ``d1`` and ``d2`` up to 1.5, about the distance from
          a zero to the extrema next to it.
        """
        return (
            ParamSubsetGrid(
                axes=(
                    ParamAxis("nu", 0.0, 20.0, 1.25),
                    ParamAxis("m", 0.0, 4.0, 1.0, ParamNotation.POW2),
                    ParamAxis("d", 0.0, 0.0, 1.0),
                    ParamAxis("d1", -4.0, 1.0, 1.0, ParamNotation.POW2),
                    ParamAxis("d2", -4.0, 1.0, 1.0, ParamNotation.POW2),
                ),
                n_tuples=130,
                summary=(
                    r"The zeros: $\param{d} = 0$, with $\param{d1}$ and $\param{d2}$ from $2^{-4}$ to 2, for "
                    r"$\param{nu}$ from 0 to 20 and $\param{m}$ from 1 to 16."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("nu", 2.5, 20.0, 1.25),
                    ParamAxis("m", 1.0, 1.0, 1.0),
                    ParamAxis("d", 0.0, 0.0, 1.0),
                    ParamAxis("d1", 4.0, 24.0, 2.0),
                    ParamAxis("d2", -1.0, 1.0, 2.0, ParamNotation.POW2),
                ),
                summary=(
                    r"The first zero from the flat start: $\param{m} = 1$ and $\param{d} = 0$, with $\param{d1}$ from "
                    r"4 to 24 and $\param{d2}$ at $\frac{1}{2}$ and 2, for $\param{nu}$ from 2.5 to 20."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("nu", 0.0, 20.0, 1.25),
                    ParamAxis("m", 0.0, 4.0, 1.0, ParamNotation.POW2),
                    ParamAxis("d", -1.1, 1.1, 0.2),
                    ParamAxis("d1", 0.5, 1.5, 0.5),
                    ParamAxis("d2", 0.5, 1.5, 0.5),
                ),
                n_tuples=130,
                summary=(
                    r"The level crossings: $\param{d}$ from $-1.1$ to 1.1, with $\param{d1}$ and $\param{d2}$ "
                    r"from $\frac{1}{2}$ to 1.5, for $\param{nu}$ from 0 to 20 and $\param{m}$ from 1 to 16."
                ),
            ),
        )

    def is_param_tuple_valid(self, nu: float, m: float, d: float, d1: float, d2: float) -> bool:
        """Check the parameter conditions listed in the presentation's `param_conditions`."""
        is_order_in_table = 0.0 <= nu <= _LARGEST_ORDER and _ORDERS_PER_UNIT * nu == round(_ORDERS_PER_UNIT * nu)
        is_index_in_table = 1.0 <= m <= _LARGEST_ZERO_INDEX and m == round(m)
        if not (is_order_in_table and is_index_in_table and d1 > 0.0 and d2 > 0.0):
            return False
        else:
            i_order = int(_ORDERS_PER_UNIT * nu)
            i_zero = int(m) - 1
            lower, upper = self.interval_bounds(nu, m, d, d1, d2)
            if d == 0.0:
                if i_zero == 0:
                    previous_zero = 0.0
                else:
                    previous_zero = float(BESSEL_J_ZEROS[i_order, i_zero - 1])
                return previous_zero < lower and upper < BESSEL_J_ZEROS[i_order, i_zero + 1]
            else:
                is_root_inside = -d1 < d < d2
                return (
                    is_root_inside
                    and BESSEL_J_EXTREMA[i_order, i_zero] <= lower
                    and upper <= (BESSEL_J_EXTREMA[i_order, i_zero + 1])
                )

    test_cases = (
        FormulaTestCase.value(
            params={"nu": 0.0, "m": 1.0, "d": 0.0, "d1": 1.0, "d2": 1.0}, x=2.404825557695773, c=0.0, expected=0.0
        ),
        FormulaTestCase.value(
            params={"nu": 0.0, "m": 1.0, "d": 0.0, "d1": 1.0, "d2": 1.0}, x=2.654825557695773, c=0.25, expected=0.0
        ),
        # J_0(j - 1), with j = 2.404825557695773 the first zero of J_0
        FormulaTestCase.value(
            params={"nu": 0.0, "m": 1.0, "d": 0.0, "d1": 1.0, "d2": 1.0},
            x=1.404825557695773,
            c=0.0,
            expected=0.5642378349655173,
        ),
        # the root next to the second zero of J_2.5, j = 9.095011330476355, at r = j + 0.25
        FormulaTestCase.value(
            params={"nu": 2.5, "m": 2.0, "d": 0.25, "d1": 1.0, "d2": 1.0}, x=9.345011330476355, c=0.0, expected=0.0
        ),
        # J_2.5(j + 0.5) - J_2.5(j + 0.25)
        FormulaTestCase.value(
            params={"nu": 2.5, "m": 2.0, "d": 0.25, "d1": 1.0, "d2": 1.0},
            x=9.595011330476355,
            c=0.0,
            expected=0.05814777634287519,
        ),
        FormulaTestCase.invalid(params={"nu": 0.1, "m": 1.0, "d": 0.0, "d1": 1.0, "d2": 1.0}),  # not in the tables
        FormulaTestCase.invalid(params={"nu": 20.25, "m": 1.0, "d": 0.0, "d1": 1.0, "d2": 1.0}),  # not in the tables
        FormulaTestCase.invalid(params={"nu": 1.0, "m": 17.0, "d": 0.0, "d1": 1.0, "d2": 1.0}),  # not in the tables
        FormulaTestCase.invalid(params={"nu": 1.0, "m": 1.5, "d": 0.0, "d1": 1.0, "d2": 1.0}),
        FormulaTestCase.invalid(params={"nu": 1.0, "m": 1.0, "d": 0.0, "d1": 0.0, "d2": 1.0}),  # the root on a bound
        FormulaTestCase.invalid(params={"nu": 0.0, "m": 1.0, "d": 0.0, "d1": 2.5, "d2": 1.0}),  # the bound below 0
        FormulaTestCase.invalid(params={"nu": 0.0, "m": 2.0, "d": 0.0, "d1": 1.0, "d2": 3.5}),  # the next zero inside
        FormulaTestCase.invalid(params={"nu": 0.0, "m": 1.0, "d": 1.0, "d1": 1.0, "d2": 1.0}),  # the root on a bound
        FormulaTestCase.invalid(params={"nu": 0.0, "m": 1.0, "d": 0.5, "d1": 1.0, "d2": 1.5}),  # past the extremum
        FormulaTestCase.interval_bounds(
            params={"nu": 1.0, "m": 1.0, "d": 0.0, "d1": 1.0, "d2": 0.5},
            expected=(2.8317059702075125, 4.3317059702075125),
        ),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class BesselFunctionOfTheFirstKindPresentation(FormulaPresentation, formula=BesselFunctionOfTheFirstKind):
    """This class declares what a reader sees of `BesselFunctionOfTheFirstKind`."""

    param_presentations = (
        ParamPresentation("nu", latex_symbol=r"\nu", meaning=r"The order of $J_{\param{nu}}$."),
        ParamPresentation(
            "m",
            latex_symbol="m",
            meaning=r"The index of the zero $j_{\param{nu},\param{m}}$, the $\param{m}$-th positive zero of "
            r"$J_{\param{nu}}$.",
        ),
        ParamPresentation(
            "d", latex_symbol="d", meaning=r"The root's offset from the zero $j_{\param{nu},\param{m}}$, at $\c = 0$."
        ),
        ParamPresentation("d1", latex_symbol="d_1", meaning="The distance from the zero to the lower bound."),
        ParamPresentation("d2", latex_symbol="d_2", meaning="The distance from the zero to the upper bound."),
    )
    definitions = (
        (r"\tmp{r}", r"j_{\param{nu},\param{m}} + \param{d}"),
        (r"\tmp{u}", r"\x - \c - \tmp{r}"),
    )
    expression = r"J_{\param{nu}}(\tmp{r} + \tmp{u}) - J_{\param{nu}}(\tmp{r})"
    interval = r"[j_{\param{nu},\param{m}} - \param{d1}, j_{\param{nu},\param{m}} + \param{d2}]"
    summary = (
        "The Bessel function of the first kind of a real order minus a level, with 1 root: at a zero, from the first "
        "zero after the flat start of a large order to zeros about pi apart, or a crossing of a level next to a zero."
    )
    notes = (
        r"$J_{\param{nu}}$ is the Bessel function of the first kind of order $\param{nu}$, and "
        r"$j_{\param{nu},\param{m}}$ its $\param{m}$-th positive zero, which mpmath computed at 40 digits.",
        offset_from_root_note(r"\tmp{r}"),
        r"Next to the root, the formula sums the Taylor series of $J_{\param{nu}}$ about $\tmp{r}$, from its term in "
        r"$\tmp{u}$ on, so that it keeps full precision there. At $\param{d} = 0$, $J_{\param{nu}}(\tmp{r})$ is 0, and "
        r"the formula computes $J_{\param{nu}}(\tmp{r} + \tmp{u})$ alone, from the value at the zero rounded to 16 "
        r"digits plus the same series.",
    )
    param_conditions = (
        r"$\param{nu}$ is a multiple of $\frac{1}{4}$ from 0 to 20, and $\param{m}$ an integer from 1 to 16",
        r"$\param{d1} > 0$ and $\param{d2} > 0$",
        r"for $\param{d} = 0$, the interval lies above 0 and between the zeros $j_{\param{nu},\param{m}-1}$ and "
        r"$j_{\param{nu},\param{m}+1}$",
        r"for $\param{d} \ne 0$, the interval holds the root and lies between the extrema of $J_{\param{nu}}$ next to "
        r"$j_{\param{nu},\param{m}}$, where $J_{\param{nu}}$ is monotonic",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
