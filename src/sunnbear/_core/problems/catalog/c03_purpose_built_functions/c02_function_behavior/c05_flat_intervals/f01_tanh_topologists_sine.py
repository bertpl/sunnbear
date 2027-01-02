"""This formula is the tanh of a multiple of the topologist's sine, with flat intervals that accumulate at 0."""

import math

from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamConditionsEnum,
    ParamNotation,
    ParamProductGrid,
    ParamRecipe,
    ParamRounding,
    ParamTupleValidity,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsSinePhase
from sunnbear._core.utils.math_functions import topologists_sine, topologists_sine_maximum_x


class TanhTopologistsSineParamConditions(ParamConditionsEnum):
    """`TanhTopologistsSineParamConditions` holds the conditions on the parameters of `TanhTopologistsSine`."""

    S_IS_POSITIVE = r"$\param{s} > 0$"
    K_IS_POSITIVE_INTEGER = r"$\param{k}$ is an integer of at least 1"


class TanhTopologistsSine(Formula):
    """`TanhTopologistsSine` is ``tanh(s*g)``, with ``g = topologists_sine(x, c)``.

    ``g`` is -1 at ``x = 0``. The interval is ``[0, topologists_sine_maximum_x(k)]``, which ends at the ``k``-th maximum
    of the sine, counted from the right. Because ``g`` is -1 at ``x = 0``, the function has opposite signs at the 2
    bounds: at the upper bound, ``g = sin(pi/2 - c)``, which is positive for every ``c`` between ``-pi/2`` and
    ``pi/2``.

    A larger ``k`` moves the upper bound closer to 0, so that the sine's period near the upper bound is a smaller
    fraction of the interval's width.

    At a large ``s``, ``tanh(s*g)`` rounds to 1 or -1 in float64 everywhere except close to the roots of ``g``. So the
    function has flat intervals between its roots, which accumulate at ``x = 0`` as the roots do.

    Next to a root, ``tanh(s*g)`` is about ``s*g``, so float64 does not round the function to 0 on an interval around
    the root, and it needs no ``tiny_linear_term``.

    ``c`` is the phase of the sine, so it moves every root, and the roots still accumulate at ``x = 0``.
    """

    number = (3, 2, 5, 1)
    name = "Tanh - topologist's sine"
    stable_id = "uss6pkye"
    param_names = ("s", "k")
    param_conditions = (TanhTopologistsSineParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, s: float, k: float) -> float:
        """Evaluate ``tanh(s*g)``."""
        return math.tanh(s * topologists_sine(x, c))

    def interval_bounds(self, s: float, k: float) -> tuple[float, float]:
        """Return the interval from 0 to the ``k``-th maximum of the sine, counted from the right."""
        return (0.0, topologists_sine_maximum_x(k))

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 1 recipe: a log-spaced range of ``s``, combined with a log-spaced range of ``k``.

        ``s`` stops at 10^8, because at a larger ``s`` the test problems differ little from each other.
        """
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("s", 1.0, 8.0, 0.05, ParamNotation.POW10),
                    ParamAxis("k", 0.0, 9.0, 0.25, ParamNotation.POW2, ParamRounding.NEAREST_INTEGER),
                ),
                n_tuples=300,
                summary=(
                    "The function is nearly flat between its roots, and crosses them steeply to almost vertically. "
                    "Steeper crossings are harder."
                ),
            ),
        )

    def check_param_tuple_validity(self, s: float, k: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = TanhTopologistsSineParamConditions
        if not s > 0.0:
            return ParamTupleValidity.new_invalid(conditions.S_IS_POSITIVE)
        elif not (k >= 1.0 and k == int(k)):
            return ParamTupleValidity.new_invalid(conditions.K_IS_POSITIVE_INTEGER)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        # at the 1st maximum, x = 2/pi, the sine's argument is pi/2 - c: at c = pi/3, g = sin(pi/6) = 1/2
        FormulaTestCase.value(
            params={"s": 2.0, "k": 1.0}, x=2.0 / math.pi, c=math.pi / 3.0, expected=math.tanh(1.0), rtol=1e-14
        ),
        # and at c = -pi/6, g = sin(2*pi/3) = sqrt(3)/2
        FormulaTestCase.value(
            params={"s": 2.0, "k": 1.0},
            x=2.0 / math.pi,
            c=-math.pi / 6.0,
            expected=math.tanh(math.sqrt(3.0)),
            rtol=1e-14,
        ),
        FormulaTestCase.value(params={"s": 1.0, "k": 4.0}, x=0.0, c=0.4, expected=-math.tanh(1.0), rtol=1e-14),
        FormulaTestCase.invalid(params={"s": 0.0, "k": 1.0}),
        FormulaTestCase.invalid(params={"s": 10.0, "k": 0.0}),
        FormulaTestCase.invalid(params={"s": 10.0, "k": 1.5}),
        FormulaTestCase.interval_bounds(params={"s": 10.0, "k": 3.0}, expected=(0.0, 2.0 / (9.0 * math.pi))),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class TanhTopologistsSinePresentation(FormulaPresentation, formula=TanhTopologistsSine):
    """This class declares what a reader sees of `TanhTopologistsSine`."""

    param_presentations = (
        ParamPresentation("s", latex_symbol="s", meaning="The steepness of the tanh."),
        ParamPresentation(
            "k",
            latex_symbol="k",
            meaning="The index of the sine's maximum at which the interval ends, counted from the right.",
        ),
    )
    definitions = ((r"\tmp{g}", r"\topologistssine{\x}{\c}"),)
    expression = r"\tanh(\param{s} \tmp{g})"
    interval = r"\left[0, \frac{1}{\left(2 \param{k} - \frac{3}{2}\right) \pi}\right]"
    summary = (
        r"The tanh of a multiple of the topologist's sine $\sin(1/\x)$: at a large $\param{s}$, the function is flat "
        r"at $\pm 1$ between its roots, and these flat intervals accumulate at $\x = 0$."
    )
    notes = (
        r"The flat intervals come from rounding: at a large $\param{s}$, $\tanh(\param{s} \tmp{g})$ rounds to $\pm 1$ "
        r"in float64 everywhere except close to the roots of $\tmp{g}$.",
        r"A larger $\param{k}$ moves the upper bound closer to 0, so that the sine's period near the upper bound is a "
        r"smaller fraction of the interval's width. At $\c = 0$, $\tmp{g}$ is 1 at the upper bound for every "
        r"$\param{k}$.",
        r"This formula builds on the test problem “Ill-behaved function 10” of Oliveira and Takahashi (2021), which "
        r"shifts the same sine along $\x$ and uses the interval $[0, 2]$; no $\param{k}$ gives that interval.",
        r"Next to a root, $f$ is about $\param{s} \tmp{g}$, so float64 does not round it to 0 on an interval around "
        "the root, and it needs no tiny linear term.",
    )
    effect_of_c = ShiftsSinePhase()
