"""This formula is the complete elliptic integral of the 3rd kind minus its value at the root, ``Pi(u) - Pi(1 - d)``."""

import math

from sunnbear._core.problems.catalog.c02_standard_function_families.shift_or_stretch_helpers import (
    distance_from_one_and_offset_from_root,
    shifts_or_stretches_x_note,
)
from sunnbear._core.problems.catalog.presentation_notes import c_range_too_narrow_reason, root_moves_by_c_note
from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamConditionsEnum,
    ParamNotation,
    ParamProductGrid,
    ParamRecipe,
    ParamTupleValidity,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsOrStretchesX
from sunnbear._core.utils.math_functions import complete_elliptic_integral_third_kind_difference

from .helpers import (
    COMPLEMENTARY_PARAMETER_AND_OFFSET_NOTE,
    E_AT_ONE_HALF,
    POSITION_IN_DOMAIN_UP_TO_1_LATEX,
)

# `complete_elliptic_integral_third_kind_difference` is verified for `n1` up to this value; above it, the function
# returns NaN.
_HIGHEST_N1 = 1e100
# For a smaller `n1`, the range of c gets too narrow for a valid test problem if the upper bound lies extremely close
# to 1.
_LOWEST_N1 = 2.0**-30
# For a root closer to the singularity at 1 than this, the range of c is too narrow for a valid test problem.
_LOWEST_D = 2.0**-20
# `_LOWEST_D2` is the distance from 1 to the next float below it. A smaller `d2` can round the upper bound to 1, where
# the function is infinite.
_LOWEST_D2 = 2.0**-53
# `complete_elliptic_integral_third_kind_difference` also returns NaN for an `m1` outside the range from 10^-100 to
# 10^100. The formula passes `1 - u` as `m1`, with `u` the value of `m` that it computes from `x` and `c`. For
# every `c` that leaves the root in the interval, `1 - u` lies between `d*d2/(1 - a)` and `1 - a + d`, so this limit
# keeps it between 10^-92 and 10^61.
_LOWEST_A = -1e60
# For n = m, Pi is E(m)/(1 - m), with E the complete elliptic integral of the 2nd kind (DLMF 19.6.2). This is
# E(1/2)/(1/2), the value of Pi at the root for n1 = d = 1/2.
_COMPLETE_INTEGRAL_AT_ONE_HALF = 2.0 * E_AT_ONE_HALF


class CompleteEllipticIntegralOfTheThirdKindParamConditions(ParamConditionsEnum):
    """This enum holds the conditions on the parameters of `CompleteEllipticIntegralOfTheThirdKind`."""

    N1_IS_AT_MOST_HIGHEST_VERIFIED_VALUE = (
        r"$\param{n1} \le 10^{100}$, the highest value for which the computation of $\fn{\Pi}$ is verified"
    )
    N1_IS_AWAY_FROM_0 = (
        rf"$\param{{n1}} \ge 2^{{-30}}$, {c_range_too_narrow_reason()} if the upper bound lies extremely close to 1; "
        r"at $\param{n1} = 0$, $\fn{\Pi}$ is infinite"
    )
    ROOT_IS_AWAY_FROM_SINGULARITY = (
        r"$\param{d} \ge 2^{-20}$, so that the root lies away from the singularity at 1, and the upper bound fits "
        f"between them, {c_range_too_narrow_reason()}"
    )
    UPPER_BOUND_LIES_BETWEEN_ROOT_AND_SINGULARITY = (
        r"$2^{-53} \le \param{d2} < \param{d}$, so that the root lies left of the upper bound, and the upper bound is "
        r"not rounded to 1, where $\fn{\Pi}$ is infinite"
    )
    LOWER_BOUND_LIES_LEFT_OF_ROOT_AND_IN_VERIFIED_RANGE = (
        r"$-10^{60} \le \param{a} < 1 - \param{d}$, so that the root lies right of the lower bound, and $1 - \tmp{u}$ "
        r"stays between $10^{-100}$ and $10^{100}$, the range for which the computation of $\fn{\Pi}$ is verified"
    )


class CompleteEllipticIntegralOfTheThirdKind(Formula):
    """`CompleteEllipticIntegralOfTheThirdKind` is ``Pi(u) - Pi(1 - d)`` on the interval ``[a, 1 - d2]``.

    ``Pi(m)`` is the integral of ``1/((1 - n*sin(t)^2)*sqrt(1 - m*sin(t)^2))`` over ``t`` from 0 to ``pi/2``, as a
    function of its parameter ``m < 1``, for a fixed ``n = 1 - n1``. It always rises:

    - far to the left, it is close to 0;
    - at ``m = 0``, it is ``pi/(2*sqrt(n1))``;
    - at ``m = 1``, it goes to infinity, but only as a logarithm of ``1/(1 - m)``. For ``n1`` close to 0, it first grows
      as ``1/sqrt(1 - m)``, until ``1 - m`` is about ``n1``.

    The parameters are:

    - ``n1`` is the distance from ``n`` to 1, where the function is infinite, and at least 2^-30. The formula takes
      ``n1``, not ``n``, because an ``n`` extremely close to 1 would be rounded.
    - ``d`` is the distance from the root to the singularity at ``m = 1``, at ``c = 0``, and at least 2^-20. For
      ``d > 1``, the root is negative. The formula takes ``d``, not the root, because a root extremely close to 1 would
      be rounded.
    - ``d2`` is the distance from the upper bound to the singularity.
    - ``a`` is the lower bound of the interval.

    ``c`` moves the root to ``x = 1 - d + c``. ``u`` is x, shifted for ``c >= 0`` and stretched about 1 for ``c < 0``,
    so that the singularity never comes closer to the upper bound.

    To compute the difference, the formula takes ``1 - u``, not ``u``, because ``u`` would be rounded next to 1. It uses
    `complete_elliptic_integral_third_kind_difference`, which computes the difference as ``u - (1 - d)`` times the
    integral of a positive function, because subtracting 2 values of ``Pi`` would lose precision next to the root.

    References:
        - NIST Digital Library of Mathematical Functions, §19.2(ii), equations 19.2.7 and 19.2.8 for the definition,
          where ``alpha^2`` is ``n``, and the modulus ``k`` is ``sqrt(m)``. https://dlmf.nist.gov/19.2
    """

    number = (2, 7, 9, 6)
    name = "Complete elliptic integral of the 3rd kind"
    stable_id = "lfp0m1qv"
    param_names = ("n1", "d", "d2", "a")
    param_conditions = (CompleteEllipticIntegralOfTheThirdKindParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, n1: float, d: float, d2: float, a: float) -> float:
        """Evaluate ``Pi(u) - Pi(1 - d)`` from ``1 - u`` and its offset from ``d``."""
        # The root 1 - d lies left of 1, so its signed distance from 1 is -d. The difference function takes 1 - u and
        # its offset from d, which are the negatives of the 2 results.
        u_minus_1, offset = distance_from_one_and_offset_from_root(x, c, -d)
        return complete_elliptic_integral_third_kind_difference(-u_minus_1, -offset, d, n1)

    def interval_bounds(self, n1: float, d: float, d2: float, a: float) -> tuple[float, float]:
        """Return the interval ``[a, 1 - d2]``."""
        return (a, 1.0 - d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 3 recipes: 2 with a root next to the singularity, and 1 with a negative root on the slow rise.

        - Next to the singularity: ``d`` from 2^-20 to 2 and ``d2`` from 2^-50 to 2^-4, with ``n1`` from 2^-30 to 1/4.
          The lower bound, from 0 to 1, lies close to the root.
        - A singularity and a long slow rise: the same values of ``d`` and ``d2``, with ``n1`` from 2^-30 to 1 and ``a``
          from -4 down to -2^40.
        - On the slow rise: ``d`` from 2 to 2^30 and ``d2 = 1/2``, with ``n1`` from 2^-30 to 2^20 and ``a`` from -4 down
          to -2^60. The difficulty depends mostly on how far ``a`` lies to the left. The difficulty falls as ``n1``
          grows above 1, and as ``d`` grows above about 2^25.
        """
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("n1", -30.0, -2.0, 1.0, ParamNotation.POW2),
                    ParamAxis("d", -20.0, 1.0, 0.5, ParamNotation.POW2),
                    ParamAxis("d2", -50.0, -4.0, 1.0, ParamNotation.POW2),
                    ParamAxis("a", 0.0, 1.0, 0.1),
                ),
                n_tuples=130,
                summary=(
                    "The root lies left of the singularity at 1, up to extremely close to it, and the interval ends "
                    "closer still. The closer the root, the harder the test problems."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("n1", -30.0, 0.0, 1.0, ParamNotation.POW2),
                    ParamAxis("d", -20.0, 1.0, 0.5, ParamNotation.POW2),
                    ParamAxis("d2", -50.0, -4.0, 1.0, ParamNotation.POW2),
                    ParamAxis("a", 2.0, 40.0, 0.5, ParamNotation.NEG_POW2),
                ),
                n_tuples=130,
                summary=(
                    "The root lies left of the singularity at 1, up to extremely close to it, and the interval reaches "
                    "far to the left, over the slow rise. The further it reaches, the harder the test problems."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("n1", -30.0, 20.0, 1.0, ParamNotation.POW2),
                    ParamAxis("d", 1.0, 30.0, 0.5, ParamNotation.POW2),
                    ParamAxis("d2", 0.5, 0.5, 1.0),
                    ParamAxis("a", 2.0, 60.0, 1.0, ParamNotation.NEG_POW2),
                ),
                n_tuples=130,
                summary=(
                    "The root is negative, on the slow rise, and the interval reaches up to extremely far to the left. "
                    "The further it reaches, the harder the test problems. A larger $n_1$ makes them easier, and a "
                    "root even further to the left would be easier to find."
                ),
            ),
        )

    def check_param_tuple_validity(self, n1: float, d: float, d2: float, a: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = CompleteEllipticIntegralOfTheThirdKindParamConditions
        if not n1 <= _HIGHEST_N1:
            return ParamTupleValidity.new_invalid(conditions.N1_IS_AT_MOST_HIGHEST_VERIFIED_VALUE)
        elif not n1 >= _LOWEST_N1:
            return ParamTupleValidity.new_invalid(conditions.N1_IS_AWAY_FROM_0)
        elif not d >= _LOWEST_D:
            return ParamTupleValidity.new_invalid(conditions.ROOT_IS_AWAY_FROM_SINGULARITY)
        elif not _LOWEST_D2 <= d2 < d:
            return ParamTupleValidity.new_invalid(conditions.UPPER_BOUND_LIES_BETWEEN_ROOT_AND_SINGULARITY)
        elif not _LOWEST_A <= a < 1.0 - d:
            return ParamTupleValidity.new_invalid(conditions.LOWER_BOUND_LIES_LEFT_OF_ROOT_AND_IN_VERIFIED_RANGE)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"n1": 0.5, "d": 0.5, "d2": 0.125, "a": -2.0}, x=0.5, c=0.0, expected=0.0),
        FormulaTestCase.value(params={"n1": 0.5, "d": 0.5, "d2": 0.125, "a": -2.0}, x=0.75, c=0.25, expected=0.0),
        FormulaTestCase.value(params={"n1": 0.5, "d": 0.5, "d2": 0.125, "a": -2.0}, x=0.25, c=-0.25, expected=0.0),
        # Pi(0) = pi/(2*sqrt(n1))
        FormulaTestCase.value(
            params={"n1": 0.5, "d": 0.5, "d2": 0.125, "a": -2.0},
            x=0.0,
            c=0.0,
            expected=math.pi / math.sqrt(2.0) - _COMPLETE_INTEGRAL_AT_ONE_HALF,
            rtol=1e-14,
        ),
        # c = 1/4 shifts x, so x = 1/4 is u = 0
        FormulaTestCase.value(
            params={"n1": 0.5, "d": 0.5, "d2": 0.125, "a": -2.0},
            x=0.25,
            c=0.25,
            expected=math.pi / math.sqrt(2.0) - _COMPLETE_INTEGRAL_AT_ONE_HALF,
            rtol=1e-14,
        ),
        # c = -1/2 stretches x about 1 by the factor 1/2, so x = -1 is u = 0
        FormulaTestCase.value(
            params={"n1": 0.5, "d": 0.5, "d2": 0.125, "a": -2.0},
            x=-1.0,
            c=-0.5,
            expected=math.pi / math.sqrt(2.0) - _COMPLETE_INTEGRAL_AT_ONE_HALF,
            rtol=1e-14,
        ),
        FormulaTestCase.invalid(params={"n1": 2.0**-31, "d": 0.5, "d2": 0.125, "a": 0.0}),
        FormulaTestCase.invalid(params={"n1": 1e101, "d": 0.5, "d2": 0.125, "a": 0.0}),
        FormulaTestCase.invalid(params={"n1": 0.5, "d": 2.0**-21, "d2": 2.0**-50, "a": 0.0}),  # the root too close to 1
        FormulaTestCase.invalid(params={"n1": 0.5, "d": 0.5, "d2": 0.5, "a": 0.0}),  # the root on the upper bound
        FormulaTestCase.invalid(
            params={"n1": 0.5, "d": 0.5, "d2": 0.0, "a": 0.0}
        ),  # the upper bound on the singularity
        FormulaTestCase.invalid(params={"n1": 0.5, "d": 0.5, "d2": 2.0**-54, "a": 0.0}),  # the upper bound rounded to 1
        FormulaTestCase.invalid(params={"n1": 0.5, "d": 0.5, "d2": 0.125, "a": 0.5}),  # the root on the lower bound
        FormulaTestCase.invalid(params={"n1": 0.5, "d": 0.5, "d2": 0.125, "a": -1e61}),
        FormulaTestCase.interval_bounds(params={"n1": 0.5, "d": 4.0, "d2": 0.125, "a": -16.0}, expected=(-16.0, 0.875)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class CompleteEllipticIntegralOfTheThirdKindPresentation(
    FormulaPresentation, formula=CompleteEllipticIntegralOfTheThirdKind
):
    """This class declares what a reader sees of `CompleteEllipticIntegralOfTheThirdKind`."""

    param_presentations = (
        ParamPresentation(
            "n1",
            latex_symbol="n_1",
            meaning=r"The distance $1 - n$ from the usual parameter $n$ of the integral to 1, where the function is "
            r"infinite. The closer $1 - n$ is to 0, the steeper the function near $\x = 1$.",
        ),
        ParamPresentation(
            "d",
            latex_symbol="d",
            meaning=r"The distance from the root to the singularity at 1, at $\c = 0$. For $\param{d} > 1$, the root "
            "is negative.",
        ),
        ParamPresentation(
            "d2", latex_symbol="d_2", meaning="The distance from the upper bound to the singularity at 1."
        ),
        ParamPresentation("a", latex_symbol="a"),
    )
    definitions = (
        (
            r"\fn{\Pi}(\x)",
            r"\int_0^{\frac{\pi}{2}} \frac{1}{\left(\cos^2(t) + \param{n1} \sin^2(t)\right) "
            r"\sqrt{1 - \x \sin^2(t)}} \, dt",
        ),
        (r"\tmp{r}", r"1 - \param{d}"),
        (r"\tmp{u}", POSITION_IN_DOMAIN_UP_TO_1_LATEX),
    )
    expression = r"\fn{\Pi}(\tmp{u}) - \fn{\Pi}(\tmp{r})"
    interval = r"[\param{a}, 1 - \param{d2}]"
    summary = (
        "The complete elliptic integral of the 3rd kind minus a level, with 1 root, as a function of its parameter "
        "$m$. The function rises slowly over the negative values of its parameter, and goes to infinity at the end of "
        "its domain, as slowly as a logarithm."
    )
    notes = (
        r"$\fn{\Pi}$ is the complete elliptic integral of the 3rd kind with the parameters $n = 1 - \param{n1}$ and "
        r"$m = \x$, whose integrand is usually written as "
        r"$\frac{1}{\left(1 - n \sin^2(t)\right) \sqrt{1 - m \sin^2(t)}}$. Some texts use the modulus $k = \sqrt{m}$ "
        r"instead of $m$.",
        r"For $\param{n1}$ close to 0, $\fn{\Pi}$ grows as $\frac{1}{\sqrt{1 - \x}}$ until $1 - \x$ is about "
        r"$\param{n1}$. Only from there on does it grow as slowly as a logarithm.",
        root_moves_by_c_note(r"1 - \param{d}"),
        shifts_or_stretches_x_note(),
        r"The formula takes $\param{n1}$ and $\param{d}$, not $n$ and the root $\tmp{r}$, because values extremely "
        r"close to 1 would be rounded.",
        COMPLEMENTARY_PARAMETER_AND_OFFSET_NOTE,
        r"The formula computes $f$ as the product of the offset $\tmp{u} - \tmp{r}$ and the integral of a positive "
        r"function, so that it never subtracts 2 nearly equal values of $\fn{\Pi}$.",
    )
    effect_of_c = ShiftsOrStretchesX()
