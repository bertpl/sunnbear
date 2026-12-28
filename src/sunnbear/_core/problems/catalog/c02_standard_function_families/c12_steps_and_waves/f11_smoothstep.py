"""This formula is the generalized smoothstep of order ``n``, a polynomial step between exactly constant plateaus."""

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
    ParamSubsetGrid,
    ParamTupleValidity,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY


class SmoothstepParamConditions(ParamConditionsEnum):
    """`SmoothstepParamConditions` holds the conditions on the parameters of `Smoothstep`."""

    N_IS_NON_NEGATIVE_INTEGER = r"$\param{n}$ is an integer of at least 0"
    B_IS_AT_LEAST_ONE_HALF = r"$\param{b} \ge \frac{1}{2}$"
    D_IS_IN_RANGE = r"$0 < \param{d} \le \frac{1}{2}$"


class Smoothstep(Formula):
    """`Smoothstep` is ``S_n(x - b*c + 1/2) - d`` on ``[-b, b]``, with the generalized smoothstep ``S_n``.

    ``S_n(t)`` is 0 for ``t <= 0``, 1 for ``t >= 1``, and in between the polynomial of degree ``2*n + 1`` whose first
    ``n`` derivatives vanish at both ends:

    - ``S_0`` is the clamped line;
    - ``S_1(t) = 3*t^2 - 2*t^3`` is the classic smoothstep of computer graphics;
    - ``S_2(t) = 6*t^5 - 15*t^4 + 10*t^3`` is the "smootherstep".

    The function is exactly ``-d`` and ``1 - d`` on either side of the step, at any steepness. Each evaluation of
    ``S_n`` between 0 and 1 sums ``n + 1`` terms, so its cost grows with ``n``.

    - ``n`` is an integer of at least 0, the order.
    - ``b`` is the upper bound of the interval, at least 1/2. At ``c = 0`` the step lies on ``[-1/2, 1/2]``, so ``b``
      sets the interval's width relative to the step's: at ``b = 1/2`` the interval is the step itself; for a large
      ``b``, the function is close to the Heaviside step.
    - ``d`` is the level, between 0 and 1/2. ``S_n(1 - t) = 1 - S_n(t)``, so ``d`` and ``1 - d`` give mirror images of
      each other, and ``d`` stays at or below 1/2.

    ``c`` shifts x by ``b*c``, so the c-range is close to the same for every ``b``.
    """

    number = (2, 12, 11)
    name = "Smoothstep"
    stable_id = "w1qy348c"
    param_names = ("n", "b", "d")
    param_conditions = (SmoothstepParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, n: float, b: float, d: float) -> float:
        """Evaluate ``S_n(x - b*c + 1/2) - d``, with ``S_n`` in its Bernstein form between 0 and 1.

        The Bernstein form is ``sum(j = n+1 … 2*n+1) C(2*n + 1, j) * t^j * (1 - t)^(2*n + 1 - j)``: its terms are
        positive, so none cancels another, and the function computes each binomial coefficient from log-gamma, so none
        overflows.
        """
        t = x - b * c + 0.5
        if t <= 0.0:
            return -d
        elif t >= 1.0:
            return 1.0 - d
        else:
            m = 2 * int(n) + 1
            log_t = math.log(t)
            log_1_minus_t = math.log1p(-t)
            log_m_factorial = math.lgamma(m + 1.0)
            total = 0.0
            for j in range(int(n) + 1, m + 1):
                log_binomial = log_m_factorial - math.lgamma(j + 1.0) - math.lgamma(m - j + 1.0)
                total += math.exp(log_binomial + j * log_t + (m - j) * log_1_minus_t)
            return total - d

    def interval_bounds(self, n: float, b: float, d: float) -> tuple[float, float]:
        """Return the interval ``[-b, b]``."""
        return (-b, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 3 recipes: 2 sweeps of ``b`` at ``d = 1/2``, and a spread subset of ``n``, ``b`` and ``d``.

        - The sweep of ``b`` of the classic smoothstep: from 1/2 to 2^40, at ``n = 1`` and ``d = 1/2``, the level at
          the center of the step. From about 2^40 on, the step is narrower than the benchmark's ``xtol``, so every
          solver behaves as it does on the Heaviside step at ``d = 1/2``. Its grid of ``b``, by factors of 2^0.5, is
          coarser than the subset's grids of ``n`` and ``d``, and the subset shares it. Over ``b`` the core solver
          configs spend their evaluations in about the same pattern as on `ButterworthFilterGain` over its order, so a
          finer grid would add candidates that behave like those of `ButterworthFilterGain`.
        - The sweep of ``b`` of the clamped line: from 1/2 to 2^40 by factors of 2^0.25, at ``n = 0`` and ``d = 1/2``.
          ``S_0`` is linear inside the step, and at ``b = 1/2`` the step is the whole interval, so the solvers that
          interpolate a line find the root there almost at once; for a larger ``b``, the interval reaches past both ends
          of the step, where ``S_0`` has a kink.
        - The subset: 800 triples of ``n`` from 1 to 2^10, ``b`` from 1/2 to 2^30 and ``d`` from 2^-40 to 1/2, so that
          the subset holds a root in the step's tail at every steepness of the step and every order. Each evaluation
          sums ``n + 1`` terms, so ``n`` ends at 2^10 to keep an evaluation at 1025 terms at most. Beyond
          ``b = 2^30``, at each ``d``, the core solver configs spend about as many evaluations at every ``b``. Below
          ``d = 2^-40``, they spend their evaluations in about the same pattern as on the Heaviside step.
        """
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("n", 1.0, 1.0, 1.0),
                    ParamAxis("b", -1.0, 40.0, 0.5, ParamNotation.POW2),
                    ParamAxis("d", -1.0, -1.0, 1.0, ParamNotation.POW2),
                ),
                summary=(
                    "The root lies at the center of the classic smoothstep of computer graphics. The step ranges from "
                    "a gentle slope to nearly a jump, and steeper steps are harder."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("n", 0.0, 0.0, 1.0),
                    ParamAxis("b", -1.0, 40.0, 0.25, ParamNotation.POW2),
                    ParamAxis("d", -1.0, -1.0, 1.0, ParamNotation.POW2),
                ),
                summary=(
                    "The root lies at the center of a straight ramp between 2 constant levels. The ramp ranges from a "
                    "line across the whole interval to nearly a jump, and steeper ramps are harder."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("n", 0.0, 10.0, 0.25, ParamNotation.POW2, ParamRounding.NEAREST_INTEGER),
                    ParamAxis("b", -1.0, 30.0, 0.5, ParamNotation.POW2),
                    ParamAxis("d", -40.0, -1.0, 0.25, ParamNotation.POW2),
                ),
                n_tuples=800,
                summary=(
                    "Smoothsteps from the classic one to far smoother ones, with the root anywhere from their center "
                    "to just above their lower level. Steeper steps and roots closer to that level are harder."
                ),
            ),
        )

    def check_param_tuple_validity(self, n: float, b: float, d: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = SmoothstepParamConditions
        if not (n >= 0.0 and n == math.floor(n)):
            return ParamTupleValidity.new_invalid(conditions.N_IS_NON_NEGATIVE_INTEGER)
        elif not b >= 0.5:
            return ParamTupleValidity.new_invalid(conditions.B_IS_AT_LEAST_ONE_HALF)
        elif not 0.0 < d <= 0.5:
            return ParamTupleValidity.new_invalid(conditions.D_IS_IN_RANGE)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"n": 1.0, "b": 4.0, "d": 0.5}, x=0.0, c=0.0, expected=0.0),  # the root
        FormulaTestCase.value(params={"n": 1.0, "b": 4.0, "d": 0.5}, x=-1.0, c=0.0, expected=-0.5),  # a plateau
        FormulaTestCase.value(params={"n": 1.0, "b": 4.0, "d": 0.5}, x=1.0, c=0.0, expected=0.5),  # the other
        # S_1(1/4) = 3/16 - 2/64 = 5/32, S_2(1/4) = 6/1024 - 15/256 + 10/64 = 106/1024, S_0(1/4) = 1/4
        FormulaTestCase.value(params={"n": 1.0, "b": 4.0, "d": 0.125}, x=-0.25, c=0.0, expected=5.0 / 32.0 - 0.125),
        FormulaTestCase.value(params={"n": 2.0, "b": 4.0, "d": 0.125}, x=-0.25, c=0.0, expected=106.0 / 1024.0 - 0.125),
        FormulaTestCase.value(params={"n": 0.0, "b": 4.0, "d": 0.125}, x=-0.25, c=0.0, expected=0.25 - 0.125),
        FormulaTestCase.value(
            params={"n": 1.0, "b": 4.0, "d": 0.5}, x=2.0, c=0.5, expected=0.0
        ),  # c moves the step by b*c
        FormulaTestCase.invalid(params={"n": -1.0, "b": 4.0, "d": 0.5}),
        FormulaTestCase.invalid(params={"n": 1.5, "b": 4.0, "d": 0.5}),
        FormulaTestCase.invalid(params={"n": 1.0, "b": 0.25, "d": 0.5}),
        FormulaTestCase.invalid(params={"n": 1.0, "b": 4.0, "d": 0.0}),
        FormulaTestCase.invalid(params={"n": 1.0, "b": 4.0, "d": 0.75}),
        FormulaTestCase.interval_bounds(params={"n": 1.0, "b": 4.0, "d": 0.5}, expected=(-4.0, 4.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class SmoothstepPresentation(FormulaPresentation, formula=Smoothstep):
    """This class declares what a reader sees of `Smoothstep`."""

    param_presentations = (
        ParamPresentation(
            "n",
            latex_symbol="n",
            meaning="The order: the number of derivatives that vanish at both ends of the step.",
        ),
        ParamPresentation("b", latex_symbol="b"),
        ParamPresentation("d", latex_symbol="d", meaning="The level, between the plateaus 0 and 1."),
    )
    definitions = ((r"\tmp{t}", r"\x - \param{b} \c + \frac{1}{2}"),)
    expression = (
        r"\begin{cases} "
        r"-\param{d} & \text{if } \tmp{t} \le 0 \\ "
        r"1 - \param{d} & \text{if } \tmp{t} \ge 1 \\ "
        r"\sum_{j=\param{n}+1}^{2 \param{n}+1} \binom{2 \param{n}+1}{j} \tmp{t}^j (1 - \tmp{t})^{2 \param{n}+1-j} "
        r"- \param{d} & \text{otherwise} "
        r"\end{cases}"
    )
    interval = r"[-\param{b}, \param{b}]"
    summary = (
        "The generalized smoothstep, a polynomial step whose first derivatives vanish at both ends, between "
        "plateaus that are exactly constant, with the root anywhere from the step's center to just above its lower "
        "level."
    )
    notes = (
        (
            r"Between 0 and 1, the sum is the polynomial of degree $2 \param{n} + 1$ whose first $\param{n}$ "
            r"derivatives vanish at $\tmp{t} = 0$ and $\tmp{t} = 1$; at order 1 it is $3 \tmp{t}^2 - 2 \tmp{t}^3$."
        ),
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=lambda b: b)
