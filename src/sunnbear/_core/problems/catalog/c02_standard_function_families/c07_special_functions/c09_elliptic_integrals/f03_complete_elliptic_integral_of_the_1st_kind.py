"""This formula is the complete elliptic integral of the 1st kind minus its value at the root, ``K(u) - K(1 - d)``."""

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
from sunnbear._core.utils.math_functions import complete_elliptic_integral_first_kind_difference

from .helpers import (
    COMPLEMENTARY_PARAMETER_AND_OFFSET_NOTE,
    POSITION_IN_DOMAIN_UP_TO_1_LATEX,
)

# For a root closer to the singularity at 1 than this, the range of c is too narrow for a valid test problem.
_LOWEST_D = 2.0**-20
# `_LOWEST_D2` is the distance from 1 to the next float below it. A smaller `d2` can round the upper bound to 1, where
# the function is infinite.
_LOWEST_D2 = 2.0**-53
# This is K(1/2), the value of the integral at the root for d = 1/2.
_K_AT_ONE_HALF = math.gamma(0.25) ** 2 / (4.0 * math.sqrt(math.pi))


class CompleteEllipticIntegralOfTheFirstKindParamConditions(ParamConditionsEnum):
    """This enum holds the conditions on the parameters of `CompleteEllipticIntegralOfTheFirstKind`."""

    ROOT_IS_AWAY_FROM_SINGULARITY = (
        r"$\param{d} \ge 2^{-20}$, so that the root lies away from the singularity at 1, and the upper bound fits "
        f"between them, {c_range_too_narrow_reason()}"
    )
    UPPER_BOUND_LIES_BETWEEN_ROOT_AND_SINGULARITY = (
        r"$2^{-53} \le \param{d2} < \param{d}$, so that the root lies left of the upper bound, and the upper bound is "
        r"not rounded to 1, where $\fn{K}$ is infinite"
    )
    ROOT_LIES_RIGHT_OF_LOWER_BOUND = r"$\param{a} < 1 - \param{d}$, so that the root lies right of the lower bound"


class CompleteEllipticIntegralOfTheFirstKind(Formula):
    """`CompleteEllipticIntegralOfTheFirstKind` is ``K(u) - K(1 - d)`` on the interval ``[a, 1 - d2]``.

    ``K(m)`` is the integral of ``1/sqrt(1 - m*sin(t)^2)`` over ``t`` from 0 to ``pi/2``, as a function of its parameter
    ``m < 1``. It always rises:

    - far to the left, it is close to 0;
    - at ``m = 0``, it is ``pi/2``;
    - at ``m = 1``, it goes to infinity, but only as a logarithm of ``1/(1 - m)``.

    The parameters are:

    - ``d`` is the distance from the root to the singularity at 1, at ``c = 0``, and at least 2^-20. For ``d > 1``, the
      root is negative. The formula takes ``d``, not the root, because a root extremely close to 1 would be rounded.
    - ``d2`` is the distance from the upper bound to the singularity.
    - ``a`` is the lower bound of the interval.

    ``c`` moves the root to ``x = 1 - d + c``. ``u`` is x, shifted for ``c >= 0`` and stretched about 1 for ``c < 0``,
    so that the singularity never comes closer to the upper bound.

    To compute the difference, the formula takes ``1 - u``, not ``u``, because ``u`` would be rounded next to 1. It uses
    `complete_elliptic_integral_first_kind_difference`, which integrates the derivative of ``K`` next to the root,
    because subtracting 2 values of ``K`` would lose precision there.

    References:
        - NIST Digital Library of Mathematical Functions, §19.2(ii), equation 19.2.8 for the definition, where the
          modulus ``k`` is ``sqrt(m)``. https://dlmf.nist.gov/19.2
    """

    number = (2, 7, 9, 3)
    name = "Complete elliptic integral of the 1st kind"
    stable_id = "og14r4e6"
    param_names = ("d", "d2", "a")
    param_conditions = (CompleteEllipticIntegralOfTheFirstKindParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, d: float, d2: float, a: float) -> float:
        """Evaluate ``K(u) - K(1 - d)`` from ``1 - u`` and its offset from ``d``."""
        # The root 1 - d lies left of 1, so its signed distance from 1 is -d. The difference function takes 1 - u and
        # its offset from d, which are the negatives of the 2 results.
        u_minus_1, offset = distance_from_one_and_offset_from_root(x, c, -d)
        return complete_elliptic_integral_first_kind_difference(-u_minus_1, -offset, d)

    def interval_bounds(self, d: float, d2: float, a: float) -> tuple[float, float]:
        """Return the interval ``[a, 1 - d2]``."""
        return (a, 1.0 - d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 3 recipes: roots next to the singularity on a short and a long interval, and roots on the slow rise.

        - Next to the singularity, on a short interval: ``d`` from 2^-20 to 2, with ``d2`` from 2^-50 to 1/4. The
          lower bound, from 0 to 1, hardly changes the difficulty.
        - Next to the singularity, on a long interval: the same ranges of ``d`` and ``d2``, with ``a`` from -4 down to
          -2^40.
        - On the slow rise: ``d`` from 2 to 2^30 and ``d2`` from 2^-20 to 1, with ``a`` from -4 down to -2^60. The
          difficulty depends mostly on how far ``a`` lies to the left. From a ``d`` of about 2^25 on, it falls as ``d``
          grows.
        """
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("d", -20.0, 1.0, 0.25, ParamNotation.POW2),
                    ParamAxis("d2", -50.0, -2.0, 0.5, ParamNotation.POW2),
                    ParamAxis("a", 0.0, 1.0, 0.1),
                ),
                n_tuples=230,
                summary=(
                    "The root lies left of the singularity at 1, in some test problems extremely close to it. The "
                    "closer, the harder the test problems."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("d", -20.0, 1.0, 0.5, ParamNotation.POW2),
                    ParamAxis("d2", -50.0, -2.0, 0.5, ParamNotation.POW2),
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
                    ParamAxis("d", 1.0, 30.0, 0.25, ParamNotation.POW2),
                    ParamAxis("d2", -20.0, 0.0, 0.5, ParamNotation.POW2),
                    ParamAxis("a", 2.0, 60.0, 0.5, ParamNotation.NEG_POW2),
                ),
                n_tuples=230,
                summary=(
                    "The root is negative, on the slow rise toward 0, and the interval reaches extremely far to the "
                    "left. The further it reaches, the harder the test problems. A root even further to the left would "
                    "be easier to find."
                ),
            ),
        )

    def check_param_tuple_validity(self, d: float, d2: float, a: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = CompleteEllipticIntegralOfTheFirstKindParamConditions
        if not d >= _LOWEST_D:
            return ParamTupleValidity.new_invalid(conditions.ROOT_IS_AWAY_FROM_SINGULARITY)
        elif not _LOWEST_D2 <= d2 < d:
            return ParamTupleValidity.new_invalid(conditions.UPPER_BOUND_LIES_BETWEEN_ROOT_AND_SINGULARITY)
        elif not a < 1.0 - d:
            return ParamTupleValidity.new_invalid(conditions.ROOT_LIES_RIGHT_OF_LOWER_BOUND)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"d": 0.5, "d2": 0.125, "a": -2.0}, x=0.5, c=0.0, expected=0.0),
        FormulaTestCase.value(params={"d": 0.5, "d2": 0.125, "a": -2.0}, x=0.75, c=0.25, expected=0.0),
        FormulaTestCase.value(params={"d": 0.5, "d2": 0.125, "a": -2.0}, x=0.25, c=-0.25, expected=0.0),
        # K(0) = pi/2
        FormulaTestCase.value(
            params={"d": 0.5, "d2": 0.125, "a": -2.0},
            x=0.0,
            c=0.0,
            expected=0.5 * math.pi - _K_AT_ONE_HALF,
            rtol=1e-14,
        ),
        # c = 1/4 shifts x, so x = 1/4 is u = 0
        FormulaTestCase.value(
            params={"d": 0.5, "d2": 0.125, "a": -2.0},
            x=0.25,
            c=0.25,
            expected=0.5 * math.pi - _K_AT_ONE_HALF,
            rtol=1e-14,
        ),
        # c = -1/2 stretches x about 1 by the factor 1/2, so x = -1 is u = 0
        FormulaTestCase.value(
            params={"d": 0.5, "d2": 0.125, "a": -2.0},
            x=-1.0,
            c=-0.5,
            expected=0.5 * math.pi - _K_AT_ONE_HALF,
            rtol=1e-14,
        ),
        FormulaTestCase.invalid(params={"d": 2.0**-21, "d2": 2.0**-50, "a": 0.0}),  # the root too close to 1
        FormulaTestCase.invalid(params={"d": 0.5, "d2": 0.5, "a": 0.0}),  # the root on the upper bound
        FormulaTestCase.invalid(params={"d": 0.5, "d2": 0.0, "a": 0.0}),  # the upper bound on the singularity
        FormulaTestCase.invalid(params={"d": 0.5, "d2": 2.0**-54, "a": 0.0}),  # the upper bound rounded to 1
        FormulaTestCase.invalid(params={"d": 0.5, "d2": 0.125, "a": 0.5}),  # the root on the lower bound
        FormulaTestCase.interval_bounds(params={"d": 4.0, "d2": 0.125, "a": -16.0}, expected=(-16.0, 0.875)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class CompleteEllipticIntegralOfTheFirstKindPresentation(
    FormulaPresentation, formula=CompleteEllipticIntegralOfTheFirstKind
):
    """This class declares what a reader sees of `CompleteEllipticIntegralOfTheFirstKind`."""

    param_presentations = (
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
        (r"\fn{K}(\x)", r"\int_0^{\frac{\pi}{2}} \frac{1}{\sqrt{1 - \x \sin^2(t)}} \, dt"),
        (r"\tmp{r}", r"1 - \param{d}"),
        (r"\tmp{u}", POSITION_IN_DOMAIN_UP_TO_1_LATEX),
    )
    expression = r"\fn{K}(\tmp{u}) - \fn{K}(\tmp{r})"
    interval = r"[\param{a}, 1 - \param{d2}]"
    summary = (
        "The complete elliptic integral of the 1st kind minus a level, with 1 root, as a function of its parameter. "
        "The function rises slowly over the negative values of its parameter, and goes to infinity at the end of its "
        "domain, as slowly as a logarithm."
    )
    notes = (
        r"$\fn{K}$ gives the period of a pendulum, where $\x$ grows with the size of the swing. The argument of "
        r"$\fn{K}$ is the parameter $m$, not the modulus $k = \sqrt{m}$, which some texts use.",
        root_moves_by_c_note(r"1 - \param{d}"),
        shifts_or_stretches_x_note(),
        r"The formula takes $\param{d}$, not the root $\tmp{r}$, because a root extremely close to 1 would be rounded.",
        COMPLEMENTARY_PARAMETER_AND_OFFSET_NOTE,
        r"Next to the root, the formula computes $f$ as the integral of the derivative of $\fn{K}$ from the root, so "
        r"that it never subtracts 2 nearly equal values of $\fn{K}$.",
    )
    effect_of_c = ShiftsOrStretchesX()
