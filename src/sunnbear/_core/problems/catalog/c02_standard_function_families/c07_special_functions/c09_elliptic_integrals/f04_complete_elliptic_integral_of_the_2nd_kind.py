"""This formula is the complete elliptic integral of the 2nd kind minus its value at the root, ``E(u) - E(1 - d)``."""

import math

from sunnbear._core.problems.catalog.c02_standard_function_families.shift_or_stretch_helpers import (
    distance_from_one_and_offset_from_root,
    shifts_or_stretches_x_note,
)
from sunnbear._core.problems.catalog.presentation_notes import root_moves_by_c_note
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
from sunnbear._core.utils.math_functions import complete_elliptic_integral_second_kind_difference

from .helpers import (
    COMPLEMENTARY_PARAMETER_AND_OFFSET_NOTE,
    E_AT_ONE_HALF,
    POSITION_IN_DOMAIN_UP_TO_1_LATEX,
)


class CompleteEllipticIntegralOfTheSecondKindParamConditions(ParamConditionsEnum):
    """This enum holds the conditions on the parameters of `CompleteEllipticIntegralOfTheSecondKind`."""

    ROOT_LIES_LEFT_OF_UPPER_BOUND = r"$\param{d} > 0$, so that the root lies left of the upper bound"
    ROOT_LIES_RIGHT_OF_LOWER_BOUND = r"$\param{a} < 1 - \param{d}$, so that the root lies right of the lower bound"


class CompleteEllipticIntegralOfTheSecondKind(Formula):
    """`CompleteEllipticIntegralOfTheSecondKind` is ``E(u) - E(1 - d)`` on the interval ``[a, 1]``.

    ``E(m)`` is the integral of ``sqrt(1 - m*sin(t)^2)`` over ``t`` from 0 to ``pi/2``, as a function of its parameter
    ``m <= 1``. It always falls:

    - far to the left, it is about ``sqrt(-m)``;
    - at ``m = 0``, it is ``pi/2``;
    - at ``m = 1``, where it ends, it is 1 and its slope is infinite.

    The parameters are:

    - ``d`` is the distance from the root to the end of the domain at 1, at ``c = 0``. For ``d > 1``, the root is
      negative. The formula takes ``d``, not the root, because a root extremely close to 1 would be rounded.
    - ``a`` is the lower bound of the interval.

    ``c`` moves the root to ``x = 1 - d + c``. ``u`` is x, shifted for ``c >= 0`` and stretched about 1 for ``c < 0``,
    so that the end of the domain never moves into the interval.

    To compute the difference, the formula takes ``1 - u``, not ``u``, because ``u`` would be rounded next to 1. It uses
    `complete_elliptic_integral_second_kind_difference`, which integrates the derivative of ``E`` next to the root,
    because subtracting 2 values of ``E`` would lose precision there.

    References:
        - NIST Digital Library of Mathematical Functions, §19.2(ii), equation 19.2.8 for the definition, where the
          modulus ``k`` is ``sqrt(m)``. https://dlmf.nist.gov/19.2
    """

    number = (2, 7, 9, 4)
    name = "Complete elliptic integral of the 2nd kind"
    stable_id = "q8zpco6l"
    param_names = ("d", "a")
    param_conditions = (CompleteEllipticIntegralOfTheSecondKindParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, d: float, a: float) -> float:
        """Evaluate ``E(u) - E(1 - d)`` from ``1 - u`` and its offset from ``d``."""
        # The root 1 - d lies left of 1, so its signed distance from 1 is -d. The difference function takes 1 - u and
        # its offset from d, which are the negatives of the 2 results.
        u_minus_1, offset = distance_from_one_and_offset_from_root(x, c, -d)
        return complete_elliptic_integral_second_kind_difference(-u_minus_1, -offset, d)

    def interval_bounds(self, d: float, a: float) -> tuple[float, float]:
        """Return the interval ``[a, 1]``."""
        return (a, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 2 recipes: roots next to the end of the domain, and negative roots on the slow fall.

        - Next to the end of the domain: ``d`` from 2^-20 to 1/2, with ``a`` from 0 to 1/2.
        - On the slow fall: ``d`` from 2 to 2^30, with ``a`` from -4 down to -2^40.

        Both recipes hold few test problems, because all of them are easy: neither a wider interval nor a root closer to
        1 makes them harder.
        """
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("d", -20.0, -1.0, 0.5, ParamNotation.POW2),
                    ParamAxis("a", 0.0, 0.5, 0.1),
                ),
                n_tuples=58,
                summary="The root lies close to the end of the function at 1, where its slope is infinite.",
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("d", 1.0, 30.0, 0.5, ParamNotation.POW2),
                    ParamAxis("a", 2.0, 40.0, 0.5, ParamNotation.NEG_POW2),
                ),
                n_tuples=175,
                summary="The root is negative, on the slow fall toward 0, and the interval reaches far to the left.",
            ),
        )

    def check_param_tuple_validity(self, d: float, a: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = CompleteEllipticIntegralOfTheSecondKindParamConditions
        if not d > 0.0:
            return ParamTupleValidity.new_invalid(conditions.ROOT_LIES_LEFT_OF_UPPER_BOUND)
        elif not a < 1.0 - d:
            return ParamTupleValidity.new_invalid(conditions.ROOT_LIES_RIGHT_OF_LOWER_BOUND)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"d": 0.5, "a": -2.0}, x=0.5, c=0.0, expected=0.0),
        FormulaTestCase.value(params={"d": 0.5, "a": -2.0}, x=0.75, c=0.25, expected=0.0),
        FormulaTestCase.value(params={"d": 0.5, "a": -2.0}, x=0.25, c=-0.25, expected=0.0),
        # E(1) = 1, at the end of the domain
        FormulaTestCase.value(params={"d": 0.5, "a": -2.0}, x=1.0, c=0.0, expected=1.0 - E_AT_ONE_HALF, rtol=1e-14),
        # E(0) = pi/2
        FormulaTestCase.value(
            params={"d": 0.5, "a": -2.0}, x=0.0, c=0.0, expected=0.5 * math.pi - E_AT_ONE_HALF, rtol=1e-14
        ),
        # c = 1/4 shifts x, so x = 1/4 is u = 0
        FormulaTestCase.value(
            params={"d": 0.5, "a": -2.0}, x=0.25, c=0.25, expected=0.5 * math.pi - E_AT_ONE_HALF, rtol=1e-14
        ),
        # c = -1/2 stretches x about 1 by the factor 1/2, so x = -1 is u = 0
        FormulaTestCase.value(
            params={"d": 0.5, "a": -2.0}, x=-1.0, c=-0.5, expected=0.5 * math.pi - E_AT_ONE_HALF, rtol=1e-14
        ),
        FormulaTestCase.invalid(params={"d": 0.0, "a": 0.0}),  # the root on the upper bound
        FormulaTestCase.invalid(params={"d": 0.5, "a": 0.5}),  # the root on the lower bound
        FormulaTestCase.interval_bounds(params={"d": 4.0, "a": -16.0}, expected=(-16.0, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class CompleteEllipticIntegralOfTheSecondKindPresentation(
    FormulaPresentation, formula=CompleteEllipticIntegralOfTheSecondKind
):
    """This class declares what a reader sees of `CompleteEllipticIntegralOfTheSecondKind`."""

    param_presentations = (
        ParamPresentation(
            "d",
            latex_symbol="d",
            meaning=r"The distance from the root to the end of the domain at 1, where the slope is infinite, at "
            r"$\c = 0$. For $\param{d} > 1$, the root is negative.",
        ),
        ParamPresentation("a", latex_symbol="a"),
    )
    definitions = (
        (r"\fn{E}(\x)", r"\int_0^{\frac{\pi}{2}} \sqrt{1 - \x \sin^2(t)} \, dt"),
        (r"\tmp{r}", r"1 - \param{d}"),
        (r"\tmp{u}", POSITION_IN_DOMAIN_UP_TO_1_LATEX),
    )
    expression = r"\fn{E}(\tmp{u}) - \fn{E}(\tmp{r})"
    interval = r"[\param{a}, 1]"
    summary = (
        "The complete elliptic integral of the 2nd kind minus a level, with 1 root, as a function of its parameter. "
        "The function falls slowly over the negative values of its parameter, down to the value 1 at the end of its "
        "domain, where its slope is infinite."
    )
    notes = (
        r"$\fn{E}$ gives the perimeter of an ellipse, where $\x$ grows as the ellipse gets narrower. The argument of "
        r"$\fn{E}$ is the parameter $m$, not the modulus $k = \sqrt{m}$, which some texts use.",
        root_moves_by_c_note(r"1 - \param{d}"),
        shifts_or_stretches_x_note(),
        r"The formula takes $\param{d}$, not the root $\tmp{r}$, because a root extremely close to 1 would be rounded.",
        COMPLEMENTARY_PARAMETER_AND_OFFSET_NOTE,
        r"Next to the root, the formula computes $f$ as the integral of the derivative of $\fn{E}$ from the root, so "
        r"that it never subtracts 2 nearly equal values of $\fn{E}$.",
    )
    effect_of_c = ShiftsOrStretchesX()
