"""This formula is the logarithmic integral li minus its value at the root, ``li(u) - li(1 + d)``."""

import math

from sunnbear._core.problems.catalog.c02_standard_function_families.shift_or_stretch_helpers import (
    shifted_or_stretched_position_and_offsets,
    shifted_or_stretched_position_and_offsets_note,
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
from sunnbear._core.utils.math_functions import exponential_integral_ei, exponential_integral_ei_difference


class LogarithmicIntegralLiParamConditions(ParamConditionsEnum):
    """`LogarithmicIntegralLiParamConditions` holds the conditions on the parameters of `LogarithmicIntegralLi`."""

    LOWER_BOUND_LIES_BETWEEN_SINGULARITY_AND_ROOT = (
        r"$0 < \param{d1} < \param{d}$, so that the lower bound lies between the singularity and the root"
    )
    ROOT_IS_INSIDE_INTERVAL = r"$\param{b} > 1 + \param{d}$, so that the root lies inside the interval"


class LogarithmicIntegralLi(Formula):
    """`LogarithmicIntegralLi` is ``li(u) - li(1 + d)`` on ``[1 + d1, b]``, right of the singularity of ``li`` at 1.

    For ``x > 1``, ``li(x)`` is the principal value of the integral of ``1/log(t)`` over ``t`` from 0 to ``x``, which
    equals ``Ei(log(x))``, with ``Ei`` the exponential integral.

    ``li`` always rises on ``x > 1``, from minus infinity at its logarithmic singularity at 1. It crosses 0 at 1.4514,
    and for a large ``x`` it grows as ``x/log(x)``, a little slower than a line.

    - ``d`` is the distance from the singularity to the root, at ``c = 0``.
    - ``d1`` is the distance from the singularity to the lower bound, below ``d``.
    - ``b`` is the upper bound of the interval, above the root.

    ``c`` moves the root to ``x = 1 + d + c``. ``u`` is x, shifted for ``c <= 0`` and stretched about 1 for ``c > 0``,
    so that the singularity never moves into the interval; `shifted_or_stretched_position_and_offsets` computes
    ``u - 1`` from ``x - 1``.

    The formula computes the difference of ``Ei`` at ``log(u)`` and at ``log(1 + d)``:

    - Next to the root, it passes ``log(u) - log(1 + d) = log1p(offset/(1 + d))``, with ``offset = u - (1 + d)``, to
      `exponential_integral_ei_difference`, so that the difference does not cancel.
    - Further from the root, it computes ``log(u)`` as ``log1p(u - 1)``, so that the function keeps full precision next
      to the singularity.

    References:
        - NIST Digital Library of Mathematical Functions, §6.2 for the definition. https://dlmf.nist.gov/6.2
    """

    number = (2, 7, 3, 2)
    name = "Logarithmic integral li"
    stable_id = "khchez35"
    param_names = ("d", "d1", "b")
    param_conditions = (LogarithmicIntegralLiParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, d: float, d1: float, b: float) -> float:
        """Evaluate ``li(u) - li(1 + d)`` as ``Ei(log(u)) - Ei(log(1 + d))``."""
        u_minus_1, _, offset = shifted_or_stretched_position_and_offsets(x - 1.0, c, d, math.inf)
        log_of_root_at_c_0 = math.log1p(d)
        if abs(offset) < 0.5 * d:
            # next to the root, the 2 values of Ei nearly cancel, so the difference is computed from
            # log(u) - log(1 + d)
            return exponential_integral_ei_difference(math.log1p(offset / (1.0 + d)), log_of_root_at_c_0)
        else:
            # log1p(u - 1) keeps log(u) accurate next to the singularity, where log(u) is close to 0
            return exponential_integral_ei(math.log1p(u_minus_1)) - exponential_integral_ei(log_of_root_at_c_0)

    def interval_bounds(self, d: float, d1: float, b: float) -> tuple[float, float]:
        """Return the interval ``[1 + d1, b]``."""
        return (1.0 + d1, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 2 recipes: roots next to the singularity, and roots further from it.

        - Next to the singularity: ``d`` from 2^-20 to 1/2, ``d1`` from 2^-30 to 1/4, and ``b`` from 2 to 2^20.
        - Further from the singularity: ``d`` from 1 to 2^20, ``d1`` from 2^-20 to 1, and ``b`` from 4 to 2^30.

        Higher values of ``b`` are left out, because the root would lie so close to the lower bound, relative to the
        interval's width, that a solver would have almost found it from the start.
        """
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("d", -20.0, -1.0, 0.5, ParamNotation.POW2),
                    ParamAxis("d1", -30.0, -2.0, 0.5, ParamNotation.POW2),
                    ParamAxis("b", 1.0, 20.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=190,
                summary=(
                    "The root lies close to the singularity at 1, in some test problems extremely close to it. The "
                    "closer, the harder the test problems."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("d", 0.0, 20.0, 0.5, ParamNotation.POW2),
                    ParamAxis("d1", -20.0, 0.0, 0.5, ParamNotation.POW2),
                    ParamAxis("b", 2.0, 30.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=170,
                summary=(
                    "The root lies further from the singularity at 1. Most of these test problems are easy, because "
                    "the function is nearly a straight line there."
                ),
            ),
        )

    def check_param_tuple_validity(self, d: float, d1: float, b: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`.

        The rounded positions are compared, so that a tuple whose lower bound rounds to the singularity is not valid.
        """
        conditions = LogarithmicIntegralLiParamConditions
        if not 1.0 < 1.0 + d1 < 1.0 + d:
            return ParamTupleValidity.new_invalid(conditions.LOWER_BOUND_LIES_BETWEEN_SINGULARITY_AND_ROOT)
        elif not 1.0 + d < b:
            return ParamTupleValidity.new_invalid(conditions.ROOT_IS_INSIDE_INTERVAL)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"d": 1.0, "d1": 0.25, "b": 4.0}, x=2.0, c=0.0, expected=0.0),
        FormulaTestCase.value(params={"d": 1.0, "d1": 0.25, "b": 4.0}, x=2.5, c=0.5, expected=0.0),
        FormulaTestCase.value(params={"d": 1.0, "d1": 0.25, "b": 4.0}, x=1.75, c=-0.25, expected=0.0),
        # li(3) - li(2)
        FormulaTestCase.value(
            params={"d": 1.0, "d1": 0.25, "b": 4.0}, x=3.0, c=0.0, expected=1.1184248145497035, rtol=1e-14
        ),
        # li(1.5) - li(2), at offset = -d/2, from which the formula subtracts 2 values of Ei
        FormulaTestCase.value(
            params={"d": 1.0, "d1": 0.25, "b": 4.0}, x=1.5, c=0.0, expected=-0.9200987938021964, rtol=1e-14
        ),
        # li(1.25) - li(2)
        FormulaTestCase.value(
            params={"d": 1.0, "d1": 0.25, "b": 4.0}, x=1.25, c=0.0, expected=-1.7316522339433643, rtol=1e-14
        ),
        # c = 1 halves the distance of x from 1, so x = 5 gives u = 3
        FormulaTestCase.value(
            params={"d": 1.0, "d1": 0.25, "b": 8.0}, x=5.0, c=1.0, expected=1.1184248145497035, rtol=1e-14
        ),
        FormulaTestCase.invalid(params={"d": 1.0, "d1": 0.0, "b": 4.0}),  # the lower bound on the singularity
        FormulaTestCase.invalid(params={"d": 1.0, "d1": 2.0**-60, "b": 4.0}),  # the lower bound rounds to 1
        FormulaTestCase.invalid(params={"d": 1.0, "d1": 1.0, "b": 4.0}),  # the root on the lower bound
        FormulaTestCase.invalid(params={"d": 1.0, "d1": 0.25, "b": 2.0}),  # the root on the upper bound
        FormulaTestCase.interval_bounds(params={"d": 1.0, "d1": 0.25, "b": 4.0}, expected=(1.25, 4.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class LogarithmicIntegralLiPresentation(FormulaPresentation, formula=LogarithmicIntegralLi):
    """This class declares what a reader sees of `LogarithmicIntegralLi`."""

    param_presentations = (
        ParamPresentation(
            "d", latex_symbol="d", meaning=r"The distance from the singularity at 1 to the root, at $\c = 0$."
        ),
        ParamPresentation(
            "d1", latex_symbol="d_1", meaning="The distance from the singularity at 1 to the lower bound."
        ),
        ParamPresentation("b", latex_symbol="b", meaning="The upper bound of the interval."),
    )
    definitions = (
        (
            r"\tmp{u}",
            r"\begin{cases} 1 + \frac{\param{d}}{\param{d} + \c} (\x - 1) & \text{for}\: \c > 0 \\ \x - \c & "
            r"\text{for}\: \c \le 0 \end{cases}",
        ),
    )
    expression = r"\operatorname{li}(\tmp{u}) - \operatorname{li}(1 + \param{d})"
    interval = r"[1 + \param{d1}, \param{b}]"
    summary = (
        "The logarithmic integral li minus a level, with 1 root, right of its singularity at 1. The function rises "
        "from minus infinity at the singularity, and then grows a little slower than a line."
    )
    notes = (
        r"For $\x > 1$, $\operatorname{li}(\x)$ is the principal value of the integral of $\frac{1}{\ln(t)}$ from 0 to "
        r"$\x$. In number theory, it estimates how many primes lie below $\x$.",
        r"The formula takes $\x > 1$ as the domain of $\operatorname{li}$, so the end of the domain is the singularity "
        r"at 1.",
        shifts_or_stretches_x_note(),
        root_moves_by_c_note(r"1 + \param{d}"),
        shifted_or_stretched_position_and_offsets_note(root_latex=r"(1 + \param{d})"),
        r"The formula computes $\operatorname{li}(\tmp{u})$ as $\operatorname{Ei}(\ln(\tmp{u}))$, with "
        r"$\operatorname{Ei}$ the exponential integral. Next to the root, it integrates the derivative $\frac{e^t}{t}$ "
        r"of $\operatorname{Ei}$ from $\ln(1 + \param{d})$ to $\ln(1 + \param{d}) + \ln\left(1 + \frac{\Delta}{1 + "
        r"\param{d}}\right)$, so that the difference of the 2 values keeps full precision.",
    )
    effect_of_c = ShiftsOrStretchesX()
