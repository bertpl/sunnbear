"""This formula is the gain of the Butterworth filter of order ``n``, maximally flat at 0 and a steep step at 1."""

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

from .helpers import ROOT_HALFWAY_DOWN_GAIN_STEP_SUMMARY, ROOT_IN_GAIN_STEP_OR_TAIL_SUMMARY


class ButterworthFilterGainParamConditions(ParamConditionsEnum):
    """`ButterworthFilterGainParamConditions` holds the conditions on the parameters of `ButterworthFilterGain`."""

    N_IS_POSITIVE_INTEGER = r"$\param{n}$ is an integer of at least 1"
    D_IS_IN_RANGE = r"$0 < \param{d} \le \frac{1}{2}$"
    ROOT_IS_INSIDE_INTERVAL = (
        r"$\left(\frac{1}{\param{d}^2} - 1\right)^{1 / (2 \param{n})} < 2$, so that the root lies inside the "
        r"interval"
    )


class ButterworthFilterGain(Formula):
    """`ButterworthFilterGain` is ``G_n(x - c) - d`` on ``[0, 2]``, with the gain ``G_n(u) = 1/sqrt(1 + abs(u)^(2*n))``.

    ``G_n`` is the gain of the Butterworth low-pass filter of order ``n``, at the frequency ``u`` relative to its
    cutoff:

    - it is 1 at 0, where its first ``2*n - 1`` derivatives vanish;
    - it falls through ``1/sqrt(2)`` at ``u = 1`` for every ``n``;
    - it decays as ``u^(-n)`` beyond 1.

    For a large ``n``, ``G_n`` is close to a step at 1, and in float64 it is exactly 1 on most of ``[0, 1)`` and
    exactly 0 on most of ``(1, 2]``. ``G_n`` is even, so the interval starts at its maximum and leaves out the mirror
    image of the root.

    - ``n`` is an integer of at least 1, the order.
    - ``d`` is the level, between 0 and 1/2, so the root lies on the falling side at or beyond the cutoff: at
      ``d = 1/2`` within the step, for a small ``d`` in the tail beyond it. A level above 1/2 would put the root on the
      flat top, where ``G_n - d`` subtracts 2 values close to 1.

    A pair of ``n`` and ``d`` is valid only when the root at ``c = 0``, ``u = (1/d^2 - 1)^(1/(2*n))``, lies inside the
    interval.

    ``c`` shifts x, so the root at ``c = 0`` moves by ``c``.
    """

    number = (2, 12, 9)
    name = "Butterworth filter gain"
    stable_id = "vcfppi53"
    param_names = ("n", "d")
    param_conditions = (ButterworthFilterGainParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, n: float, d: float) -> float:
        """Evaluate ``G_n(x - c) - d``, in the form that never overflows.

        Beyond ``abs(u) = 1``, the function computes ``G_n`` as ``s/sqrt(1 + s^2)`` with ``s = abs(u)^(-n)``. For a
        large ``n``, ``s`` underflows to 0 where ``abs(u)^(2*n)`` would overflow, and plain Python, unlike
        numba-compiled code, raises on that overflow.
        """
        u = abs(x - c)
        if u <= 1.0:
            return 1.0 / math.sqrt(1.0 + u ** (2.0 * n)) - d
        else:
            s = u ** (-n)
            return s / math.sqrt(1.0 + s * s) - d

    def interval_bounds(self, n: float, d: float) -> tuple[float, float]:
        """Return the interval ``[0, 2]``."""
        return (0.0, 2.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 2 recipes: the sweep of ``n`` at ``d = 1/2``, and a spread subset of the pairs of ``n`` and ``d``.

        - The sweep of ``n``: from 1 to 2^40, at ``d = 1/2``, the level halfway between the gain's values 1 and 0.
          From about 2^40 on, the step, about ``1/n`` wide, is narrower than the benchmark's ``xtol``, so every solver
          behaves as it does on the Heaviside step at ``d = 1/2``.
        - The subset: 270 pairs of ``n`` from 1 to 2^30 and ``d`` from 2^-30 to 1/2, so that the subset holds a root in
          the step's tail at every order.

          - ``n`` stops at 2^30, because beyond it the core solver configs' evaluation counts rise only slowly with
            ``n``.
          - ``d`` goes down to 2^-30, because at a small ``n`` those counts still change down to ``d = 2^-29``.
          - Pairs of a small ``n`` with a small ``d`` whose root lies beyond the interval are invalid.
        """
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("n", 0.0, 40.0, 0.25, ParamNotation.POW2, ParamRounding.NEAREST_INTEGER),
                    ParamAxis("d", -1.0, -1.0, 1.0, ParamNotation.POW2),
                ),
                summary=ROOT_HALFWAY_DOWN_GAIN_STEP_SUMMARY,
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("n", 0.0, 30.0, 0.25, ParamNotation.POW2, ParamRounding.NEAREST_INTEGER),
                    ParamAxis("d", -30.0, -1.0, 0.2, ParamNotation.POW2),
                ),
                n_tuples=270,
                summary=ROOT_IN_GAIN_STEP_OR_TAIL_SUMMARY,
            ),
        )

    def check_param_tuple_validity(self, n: float, d: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = ButterworthFilterGainParamConditions
        if not (n >= 1.0 and n == math.floor(n)):
            return ParamTupleValidity.new_invalid(conditions.N_IS_POSITIVE_INTEGER)
        elif not 0.0 < d <= 0.5:
            return ParamTupleValidity.new_invalid(conditions.D_IS_IN_RANGE)
        elif not (1.0 / d**2 - 1.0) ** (1.0 / (2.0 * n)) < 2.0:
            return ParamTupleValidity.new_invalid(conditions.ROOT_IS_INSIDE_INTERVAL)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"n": 1.0, "d": 0.5}, x=math.sqrt(3.0), c=0.0, expected=0.0),  # the root
        FormulaTestCase.value(params={"n": 4.0, "d": 0.5}, x=1.0, c=0.0, expected=1.0 / math.sqrt(2.0) - 0.5),
        FormulaTestCase.value(params={"n": 4.0, "d": 0.5}, x=0.0, c=0.0, expected=0.5),  # the maximum
        FormulaTestCase.value(params={"n": 2.0**40, "d": 0.25}, x=2.0, c=0.0, expected=-0.25),  # u^(-n) is 0
        FormulaTestCase.value(
            params={"n": 2.0, "d": 0.25}, x=1.5, c=0.0, expected=1.0 / math.sqrt(1.0 + 1.5**4) - 0.25
        ),
        FormulaTestCase.value(params={"n": 4.0, "d": 0.5}, x=1.25, c=0.25, expected=1.0 / math.sqrt(2.0) - 0.5),
        FormulaTestCase.invalid(params={"n": 0.0, "d": 0.5}),
        FormulaTestCase.invalid(params={"n": 1.5, "d": 0.5}),
        FormulaTestCase.invalid(params={"n": 4.0, "d": 0.0}),
        FormulaTestCase.invalid(params={"n": 4.0, "d": 0.75}),
        FormulaTestCase.invalid(params={"n": 1.0, "d": 2.0**-10}),  # the root lies at about 1024
        FormulaTestCase.interval_bounds(params={"n": 4.0, "d": 0.5}, expected=(0.0, 2.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class ButterworthFilterGainPresentation(FormulaPresentation, formula=ButterworthFilterGain):
    """This class declares what a reader sees of `ButterworthFilterGain`."""

    param_presentations = (
        ParamPresentation("n", latex_symbol="n", meaning="The order of the filter."),
        ParamPresentation("d", latex_symbol="d", meaning="The level, between the gain's plateaus 1 and 0."),
    )
    expression = r"\frac{1}{\sqrt{1 + |\x - \c|^{2 \param{n}}}} - \param{d}"
    interval = "[0, 2]"
    summary = (
        "The gain of the Butterworth filter, maximally flat at its maximum; for a high order it is a steep step "
        "with a tail that decays as a power, and the root lies in the step or in its tail."
    )
    notes = (
        r"For $|\x - \c| > 1$, $f$ is computed as $$\frac{|\x - \c|^{-\param{n}}}{\sqrt{1 + |\x - \c|^{-2 \param{n}}}} "
        r"- \param{d},$$ which keeps every power at or below 1, so that no value overflows at a high order.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
