"""This formula is the signed power of the topologist's sine ``g = sin(1/x - c)``, whose roots accumulate at 0."""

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
from sunnbear._core.utils.math_functions import (
    signed_power,
    tiny_linear_term,
    topologists_sine,
    topologists_sine_maximum_x,
)


class SignedPowerTopologistsSineParamConditions(ParamConditionsEnum):
    """This enum holds the conditions on the parameters of `SignedPowerTopologistsSine`."""

    P_IS_POSITIVE_AND_NOT_1 = (
        r"$\param{p} > 0$ and $\param{p} \ne 1$, because $\param{p} = 1$ gives the plain topologist's sine"
    )
    K_IS_POSITIVE_INTEGER = r"$\param{k}$ is an integer of at least 1"


class SignedPowerTopologistsSine(Formula):
    """`SignedPowerTopologistsSine` is the `signed_power` of ``g`` with the power ``p``, plus a tiny linear term.

    ``g`` is ``topologists_sine(x, c)``, which is ``sin(1/x - c)`` for ``x >= 1e-300`` and -1 below it. The interval is
    ``[0, topologists_sine_maximum_x(k)]``, which ends at the ``k``-th maximum of the sine, counted from the right. The
    value -1 at ``x = 0`` gives the lower bound the sign opposite to the upper bound, where ``g = sin(pi/2 - c)`` is
    positive for every ``c`` between ``-pi/2`` and ``pi/2``.

    The roots of ``g`` accumulate at ``x = 0``. The power makes each of them steep below ``p = 1`` and flat above it.

    A larger ``k`` moves the upper bound closer to 0, so that the sine's period near the upper bound is a smaller
    fraction of the interval's width. At ``c = 0``, ``g`` is 1 at the upper bound for every ``k``.

    The linear term ``TINY_LINEAR_TERM_SLOPE*g`` keeps the function from being exactly 0 next to its flat roots, where a
    large power of ``abs(g)`` underflows, as `SignedPower1` explains for the same term.

    ``c`` is the phase of the sine, so it moves every root, and the roots still accumulate at ``x = 0``.
    """

    number = (3, 1, 2, 5)
    name = "Signed power - topologist's sine"
    stable_id = "ovv4vx8n"
    param_names = ("p", "k")
    param_conditions = (SignedPowerTopologistsSineParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, p: float, k: float) -> float:
        """Evaluate the signed power of ``g`` with the power ``p``, plus the tiny linear term."""
        g = topologists_sine(x, c)
        return signed_power(g, p) + tiny_linear_term(g)

    def interval_bounds(self, p: float, k: float) -> tuple[float, float]:
        """Return the interval from 0 to the ``k``-th maximum of the sine, counted from the right."""
        return (0.0, topologists_sine_maximum_x(k))

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 4 recipes: steep roots and flat roots, each with ``p`` far from 1 and with ``p`` close to 1.

        Each recipe combines its range of ``p`` with the same range of ``k``. Close to ``p = 1``, the difficulty
        changes fastest, so the 2 recipes there take linear steps of ``p``; farther away, the difficulty levels off, and
        the steps grow with ``p``.

        ``p`` starts at 2^-4, because at a smaller ``p`` the test problems hardly get harder, and stops at 2^5, because
        at a larger one they get easier.
        """
        k_axis = ParamAxis("k", 0.0, 9.0, 0.25, ParamNotation.POW2, ParamRounding.NEAREST_INTEGER)
        return (
            ParamProductGrid(
                axes=(ParamAxis("p", -4.0, -1.0, 0.1, ParamNotation.POW2), k_axis),
                n_tuples=100,
                summary="Very steep roots. The difficulty levels off toward the steepest ones.",
            ),
            ParamProductGrid(
                axes=(ParamAxis("p", 0.5, 1.0, 0.01), k_axis),
                n_tuples=100,
                summary=(
                    "Moderately steep roots, up to almost the plain topologist's sine. The closer to it, the easier "
                    "the test problems."
                ),
            ),
            ParamProductGrid(
                axes=(ParamAxis("p", 1.0, 2.0, 0.02), k_axis),
                n_tuples=100,
                summary="Slightly to moderately flat roots. The difficulty rises fastest here.",
            ),
            ParamProductGrid(
                axes=(ParamAxis("p", 1.0, 5.0, 0.1, ParamNotation.POW2), k_axis),
                n_tuples=100,
                summary=(
                    "Moderately to very flat roots, up to the hardest test problems of this formula. The difficulty "
                    "levels off toward the flattest ones."
                ),
            ),
        )

    def check_param_tuple_validity(self, p: float, k: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = SignedPowerTopologistsSineParamConditions
        if not (p > 0.0 and p != 1.0):
            return ParamTupleValidity.new_invalid(conditions.P_IS_POSITIVE_AND_NOT_1)
        elif not (k >= 1.0 and k == int(k)):
            return ParamTupleValidity.new_invalid(conditions.K_IS_POSITIVE_INTEGER)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        # at the 1st maximum, x = 2/pi, the sine's argument is pi/2 - c: at c = pi/3, g = sin(pi/6) = 1/2
        FormulaTestCase.value(params={"p": 2.0, "k": 1.0}, x=2.0 / math.pi, c=math.pi / 3.0, expected=0.25, rtol=1e-14),
        # and at c = -pi/6, g = sin(2*pi/3) = sqrt(3)/2
        FormulaTestCase.value(
            params={"p": 2.0, "k": 1.0}, x=2.0 / math.pi, c=-math.pi / 6.0, expected=0.75, rtol=1e-14
        ),
        # at the 2nd maximum, x = 2/(5*pi), the sine's argument is 5*pi/2 - c: at c = pi/3, g = sin(13*pi/6) = 1/2
        FormulaTestCase.value(
            params={"p": 0.5, "k": 2.0}, x=2.0 / (5.0 * math.pi), c=math.pi / 3.0, expected=math.sqrt(0.5), rtol=1e-14
        ),
        FormulaTestCase.value(params={"p": 3.0, "k": 4.0}, x=0.0, c=0.4, expected=-1.0, rtol=1e-14),
        FormulaTestCase.invalid(params={"p": 1.0, "k": 1.0}),
        FormulaTestCase.invalid(params={"p": 0.0, "k": 1.0}),
        FormulaTestCase.invalid(params={"p": 2.0, "k": 0.0}),
        FormulaTestCase.invalid(params={"p": 2.0, "k": 1.5}),
        FormulaTestCase.interval_bounds(params={"p": 2.0, "k": 1.0}, expected=(0.0, 2.0 / math.pi)),
        FormulaTestCase.interval_bounds(params={"p": 2.0, "k": 3.0}, expected=(0.0, 2.0 / (9.0 * math.pi))),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class SignedPowerTopologistsSinePresentation(FormulaPresentation, formula=SignedPowerTopologistsSine):
    """This class declares what a reader sees of `SignedPowerTopologistsSine`."""

    param_presentations = (
        ParamPresentation("p", latex_symbol="p", meaning="The power of the sine."),
        ParamPresentation(
            "k",
            latex_symbol="k",
            meaning="The index of the sine's maximum at which the interval ends, counted from the right.",
        ),
    )
    definitions = ((r"\tmp{g}", r"\topologistssine{\x}{\c}"),)
    expression = r"\signedpower{\tmp{g}}{\param{p}} + \tinylinearterm{\tmp{g}}"
    interval = r"\left[0, \frac{1}{\left(2 \param{k} - \frac{3}{2}\right) \pi}\right]"
    summary = (
        r"The topologist's sine $\sin(1/\x)$ raised to a power, with its sign kept: its roots accumulate at $\x = 0$, "
        r"and are steep below $\param{p} = 1$ and flat above it."
    )
    notes = (
        r"A larger $\param{k}$ moves the upper bound closer to 0, so that the sine's period near the upper bound is a "
        r"smaller fraction of the interval's width. At $\c = 0$, $\tmp{g}$ is 1 at the upper bound for every "
        r"$\param{k}$.",
        r"This formula builds on the test problem “Ill-behaved function 10” of Oliveira and Takahashi (2021), which "
        r"shifts the same sine along $\x$ and uses the interval $[0, 2]$; no $\param{k}$ gives that interval.",
        r"Next to a flat root, a large power of $|\tmp{g}|$ underflows to 0, so the function is "
        r"$\tinylinearterm{\tmp{g}}$ alone there.",
    )
    effect_of_c = ShiftsSinePhase()
