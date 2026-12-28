"""This formula is the tanh of a signed power of ``u = x - c``: it is flat at its root, and flat again far from it."""

import math

from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamConditionsEnum,
    ParamNotation,
    ParamRecipe,
    ParamSubsetGrid,
    ParamTupleValidity,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY
from sunnbear._core.utils.math_functions import (
    HIGHEST_N_DECADES_OF_FUNCTION_VALUES,
    TINY_LINEAR_TERM_SLOPE,
    signed_power,
    tiny_linear_term,
)


class SignedPowerTanhParamConditions(ParamConditionsEnum):
    """`SignedPowerTanhParamConditions` holds the conditions on the parameters of `SignedPowerTanh`."""

    P_IS_ABOVE_1 = r"$\param{p} > 1$"
    B_IS_POSITIVE = r"$\param{b} > 0$"
    POWER_IS_FINITE = (
        r"$(2 \, \param{b})^{\param{p}} \le 10^{300}$, so that $|\tmp{u}|^{\param{p}}$ stays finite on the interval"
    )


class SignedPowerTanh(Formula):
    """`SignedPowerTanh` is ``tanh(sign(u)*abs(u)^p) + TINY_LINEAR_TERM_SLOPE*u`` with ``u = x - c``, on ``[-b, b]``.

    The function is flat around its root, because the power ``p`` lies above 1. Between a
    distance of about 1 left of the root and about 1 right of it, the function increases from nearly -1 to nearly 1.
    Farther out, it is flat again: these parts are its 2 flat ends.

    ``b`` sets how much of the 2 flat ends the interval holds: at ``b = 1`` and ``c = 0``, the interval's bounds lie
    where the flat ends start.

    ``c`` shifts x, so the root lies at ``x = c``.

    The linear term keeps the function from being exactly 0 next to its root, where ``abs(u)^p`` underflows for a large
    ``p``, as `SignedPower1` explains for the same term.
    """

    number = (3, 1, 4, 1)
    name = "Signed-power tanh"
    stable_id = "cbya9qj8"
    param_names = ("p", "b")
    param_conditions = (SignedPowerTanhParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, p: float, b: float) -> float:
        """Evaluate the tanh of the signed power of ``x - c``, plus the linear term; ``b`` only sets the interval."""
        u = x - c
        return math.tanh(signed_power(u, p)) + tiny_linear_term(u)

    def interval_bounds(self, p: float, b: float) -> tuple[float, float]:
        """Return the interval ``[-b, b]``."""
        return (-b, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 2 recipes: 1 that sweeps both parameters widely, and 1 at large powers with shorter flat ends.

        The recipe at large powers holds the hardest test problems: up to a power of about 20, a test problem is harder
        with a flatter root, and easier with longer flat ends.
        """
        return (
            ParamSubsetGrid(
                axes=(
                    ParamAxis("p", 1.0, 5.0, 0.25, ParamNotation.POW2),
                    ParamAxis("b", 0.0, 6.0, 0.25, ParamNotation.POW10),
                ),
                n_tuples=100,
                summary=(
                    "A moderately to very flat root, between flat ends from barely present to extremely long. Test "
                    "problems get harder with a flatter root, and easier with longer flat ends."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("p", 3.0, 5.0, 0.1, ParamNotation.POW2),
                    ParamAxis("b", 0.0, 2.0, 0.1, ParamNotation.POW10),
                ),
                n_tuples=70,
                summary=(
                    "A very flat root, between flat ends that are at most moderately long. This gives the hardest test "
                    "problems of this formula."
                ),
            ),
        )

    def check_param_tuple_validity(self, p: float, b: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = SignedPowerTanhParamConditions
        if not p > 1.0:
            return ParamTupleValidity.new_invalid(conditions.P_IS_ABOVE_1)
        elif not b > 0.0:
            return ParamTupleValidity.new_invalid(conditions.B_IS_POSITIVE)

        # While the root lies on the interval, ``abs(u)`` is at most ``2*b``. The limit of ``abs(u)^p`` comes from
        # `HIGHEST_N_DECADES_OF_FUNCTION_VALUES`, for the size of a value, so that it does not overflow.
        if not p * math.log10(2.0 * b) <= HIGHEST_N_DECADES_OF_FUNCTION_VALUES:
            return ParamTupleValidity.new_invalid(conditions.POWER_IS_FINITE)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"p": 3.0, "b": 4.0}, x=0.5, c=0.0, expected=math.tanh(0.125), rtol=1e-14),
        FormulaTestCase.value(params={"p": 3.0, "b": 4.0}, x=-1.0, c=0.0, expected=-math.tanh(1.0), rtol=1e-14),
        FormulaTestCase.value(params={"p": 3.0, "b": 4.0}, x=4.0, c=0.0, expected=1.0),  # on a flat end
        FormulaTestCase.value(params={"p": 3.0, "b": 4.0}, x=0.5, c=0.5, expected=0.0),  # the root
        FormulaTestCase.value(params={"p": 2.5, "b": 4.0}, x=-0.75, c=0.25, expected=-math.tanh(1.0), rtol=1e-14),
        # 0.5^2000 underflows to 0, so only the linear term is left
        FormulaTestCase.value(
            params={"p": 2000.0, "b": 0.5},
            x=0.5,
            c=0.0,
            expected=0.5 * TINY_LINEAR_TERM_SLOPE,
            rtol=1e-12,
            atol=0.0,
        ),
        FormulaTestCase.invalid(params={"p": 1.0, "b": 1.0}),  # not flat at the root
        FormulaTestCase.invalid(params={"p": 2.0, "b": 0.0}),  # an empty interval
        FormulaTestCase.invalid(params={"p": 100.0, "b": 1e6}),  # abs(u)^p reaches (2*10^6)^100
        FormulaTestCase.interval_bounds(params={"p": 2.0, "b": 10.0}, expected=(-10.0, 10.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class SignedPowerTanhPresentation(FormulaPresentation, formula=SignedPowerTanh):
    """This class declares what a reader sees of `SignedPowerTanh`."""

    param_presentations = (
        ParamPresentation("p", latex_symbol="p"),
        ParamPresentation("b", latex_symbol="b"),
    )
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"\tanh\left(\signedpower{\tmp{u}}{\param{p}}\right) + \tinylinearterm{\tmp{u}}"
    interval = r"[-\param{b}, \param{b}]"
    summary = (
        "The hyperbolic tangent of a signed power: the curve rises between 2 flat ends, and has a flat root in the "
        "middle of that rise."
    )
    notes = (
        r"The flat ends start at about $|\tmp{u}| = 1$, so $\param{b}$ sets how much of them the interval holds.",
        r"Next to the root, $\signedpower{\tmp{u}}{\param{p}}$ underflows to 0 for a large $\param{p}$, so the "
        r"function is $\tinylinearterm{\tmp{u}}$ alone there.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
