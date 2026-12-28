"""This formula is a signed power of ``u = x - c/(1 + p)`` plus a tiny linear term, so its root moves with ``c``."""

from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamConditionsEnum,
    ParamProductGrid,
    ParamRecipe,
    ParamTupleValidity,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY
from sunnbear._core.utils.math_functions import TINY_LINEAR_TERM_SLOPE, signed_power, tiny_linear_term

from .helpers import FINE_LOG10_POWER_STEP, power_axis


class SignedPower1ParamConditions(ParamConditionsEnum):
    """`SignedPower1ParamConditions` holds the conditions on the parameters of `SignedPower1`."""

    P_IS_POSITIVE = r"$\param{p} > 0$"


class SignedPower1(Formula):
    """`SignedPower1` is ``sign(u)*abs(u)^p + TINY_LINEAR_TERM_SLOPE*u`` with ``u = x - c/(1 + p)``, on ``[-1, 1]``.

    The signed power ``sign(u)*abs(u)^p`` extends the power ``u^p`` to a negative ``u`` for a ``p`` that is not an
    integer. It is increasing, and odd-symmetric about its root ``u = 0``:

    - below ``p = 1``, its slope at the root is infinite, as for a square root;
    - at ``p = 1``, it is the line ``u``;
    - above ``p = 1``, it is flat at the root.

    ``p`` is the power, any value above 0.

    ``c`` shifts x, so the root lies at ``x = c/(1 + p)``, and the function has the same form around its root for
    every ``c``.

    The shift is ``c/(1 + p)``, not ``c``, so that the values at the bounds, ``(1 - c/(1 + p))^p`` and
    ``-(1 + c/(1 + p))^p``, stay about ``exp(-c)`` and ``-exp(c)`` for every large ``p``. The calibrated range of ``c``
    then does not shrink as ``p`` grows.

    The linear term keeps the function from being exactly 0 around its root. For a large ``p``, ``abs(u)^p`` underflows
    to 0 in float64 on an interval around the root.

    Without the term, the test problem would not satisfy the benchmark suite inclusion conditions, because the
    conditions require bisection to spend a fixed number of evaluations, and bisection stops early where a midpoint
    lands on an exact 0 of f.

    With the term, f is exactly 0 only within about 5e-48 of the root, where the term underflows too.

    The larger ``p`` is, the larger the part of the interval around the root where the power is below
    ``TINY_LINEAR_TERM_SLOPE*abs(u)``. On that part the function is about the line ``TINY_LINEAR_TERM_SLOPE*u``, and
    the power dominates only next to the bounds.
    """

    number = (2, 3, 1)
    name = "Signed power 1"
    stable_id = "v9k377y9"
    param_names = ("p",)
    param_conditions = (SignedPower1ParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, p: float) -> float:
        """Evaluate ``sign(u)*abs(u)^p + TINY_LINEAR_TERM_SLOPE*u`` at ``u = x - c/(1 + p)``."""
        u = x - c / (1.0 + p)
        return signed_power(u, p) + tiny_linear_term(u)

    def interval_bounds(self, p: float) -> tuple[float, float]:
        """Return the interval ``[-1, 1]``, which every parameter tuple shares."""
        return (-1.0, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the recipe that sweeps ``p`` from 10^-6 to 10^6.

        At the low end the function is close to the step ``sign(u)``. At the high end the power exceeds the linear
        term only in a narrow strip at each bound.

        ``log10(p)`` runs in steps of `FINE_LOG10_POWER_STEP`, because the benchmark suites pick this formula's
        candidates far more often than a random draw within each difficulty bin would.
        """
        return (
            ParamProductGrid(
                axes=(power_axis(-6.0, 6.0, log10_power_step=FINE_LOG10_POWER_STEP),),
                summary=(
                    "From almost a jump, through nearly a straight line, to nearly flat except next to the bounds. "
                    "Moderately flat roots are the hardest, and the flattest ones the easiest."
                ),
            ),
        )

    def check_param_tuple_validity(self, p: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = SignedPower1ParamConditions
        if not p > 0.0:
            return ParamTupleValidity.new_invalid(conditions.P_IS_POSITIVE)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"p": 2.0}, x=0.5, c=0.0, expected=0.25),
        FormulaTestCase.value(params={"p": 0.5}, x=-0.25, c=0.0, expected=-0.5),  # the sign of u
        FormulaTestCase.value(params={"p": 3.0}, x=1.0, c=2.0, expected=0.125),  # u = 1 - 2/4
        FormulaTestCase.value(params={"p": 3.0}, x=0.5, c=2.0, expected=0.0),  # the root, at x = c/(1 + p)
        # 0.5^2000 underflows to 0, so only the linear term is left
        FormulaTestCase.value(
            params={"p": 2000.0}, x=0.5, c=0.0, expected=0.5 * TINY_LINEAR_TERM_SLOPE, rtol=1e-12, atol=0.0
        ),
        FormulaTestCase.invalid(params={"p": 0.0}),
        FormulaTestCase.invalid(params={"p": -2.0}),
        FormulaTestCase.interval_bounds(params={"p": 2.0}, expected=(-1.0, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class SignedPower1Presentation(FormulaPresentation, formula=SignedPower1):
    """This class declares what a reader sees of `SignedPower1`."""

    param_presentations = (ParamPresentation("p", latex_symbol="p"),)
    definitions = ((r"\tmp{u}", r"\x - \frac{\c}{1 + \param{p}}"),)
    expression = r"\signedpower{\tmp{u}}{\param{p}} + \tinylinearterm{\tmp{u}}"
    interval = "[-1, 1]"
    summary = (
        r"A signed power, with an infinite slope at its root for $\param{p} < 1$ and a zero slope for "
        r"$\param{p} > 1$."
    )
    notes = (
        r"Next to the root, $\signedpower{\tmp{u}}{\param{p}}$ underflows to 0 for a large $\param{p}$, so the "
        r"function is $\tinylinearterm{\tmp{u}}$ alone there.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=lambda p: 1.0 / (1.0 + p))
