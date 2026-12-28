"""This formula is the gain of the Chebyshev filter of order ``n``, which ripples and then falls in a steep step."""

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


class ChebyshevFilterGainParamConditions(ParamConditionsEnum):
    """`ChebyshevFilterGainParamConditions` holds the conditions on the parameters of `ChebyshevFilterGain`."""

    N_IS_POSITIVE_INTEGER = r"$\param{n}$ is an integer of at least 1"
    LEVEL_LIES_BETWEEN_VALUES_AT_BOUNDS = (
        r"$\param{d}$ lies between the function's values at $\x - \c = 2$ and at $\x - \c = 0$, before "
        r"$\param{d}$ is subtracted, so that the function changes sign on the interval"
    )


class ChebyshevFilterGain(Formula):
    """`ChebyshevFilterGain` is ``G_n(x - c) - d`` on ``[0, 2]``, with the gain ``G_n(u) = 1/sqrt(1 + T_n(abs(u))^2)``.

    ``G_n`` is the gain of the Chebyshev low-pass filter of type I, of order ``n`` and with the ripple factor 1, at the
    frequency ``u`` relative to its cutoff; the filter of type II is usually called the inverse Chebyshev filter.

    ``T_n`` is the Chebyshev polynomial of the 1st kind, which is ``cos(n*acos(u))`` on ``[0, 1]`` and
    ``cosh(n*acosh(u))`` beyond 1.

    On ``[0, 1]``, ``G_n`` ripples ``n`` times between ``1/sqrt(2)`` and 1; beyond 1 it
    falls faster than the Butterworth filter's gain of the same order, over a width of about ``1/n^2``. ``G_n`` is even,
    so the interval starts at 0 and leaves out the mirror image of the root.

    - ``n`` is an integer of at least 1, the order.
    - ``d`` is the level, between 0 and 1. Below ``1/sqrt(2)`` the root lies on the falling side beyond the cutoff,
      within the step or, for a small ``d``, in its tail. Between ``1/sqrt(2)`` and 1, the level crosses the ripples, so
      the interval holds about ``n`` roots.

    A pair of ``n`` and ``d`` is valid only when the function changes sign on the interval at ``c = 0``: ``d`` lies
    below ``G_n(0)``, which is 1 for an odd ``n`` and ``1/sqrt(2)`` for an even one, and above ``G_n(2)``.

    ``c`` shifts x, so the roots at ``c = 0`` move by ``c``.

    References:
        - NIST Digital Library of Mathematical Functions, §18.3, for the Chebyshev polynomial ``T_n``.
          https://dlmf.nist.gov/18.3
    """

    number = (2, 12, 10)
    name = "Chebyshev filter gain"
    stable_id = "v5m87bn6"
    param_names = ("n", "d")
    param_conditions = (ChebyshevFilterGainParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, n: float, d: float) -> float:
        """Evaluate ``G_n(x - c) - d``, in the form that never overflows.

        Beyond the cutoff, the function computes ``G_n`` as ``2*v/sqrt(1 + 6*v^2 + v^4)`` with
        ``v = exp(-n*acosh(u))``. For a large ``n``, ``v`` underflows to 0 where ``cosh(n*acosh(u))`` would overflow,
        and plain Python, unlike numba-compiled code, raises on that overflow.
        """
        u = abs(x - c)
        if u <= 1.0:
            t = math.cos(n * math.acos(u))
            return 1.0 / math.sqrt(1.0 + t * t) - d
        else:
            v = math.exp(-n * math.acosh(u))
            return 2.0 * v / math.sqrt(1.0 + 6.0 * v * v + v**4) - d

    def interval_bounds(self, n: float, d: float) -> tuple[float, float]:
        """Return the interval ``[0, 2]``."""
        return (0.0, 2.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 3 recipes: a sweep of ``n``, a spread subset of ``n`` and ``d``, and a sweep of ``d`` in the ripples.

        - The sweep of ``n``: from 1 to 2^20, at ``d = 1/2``, the level halfway between the gain's values 1 and 0. From
          about 2^20 on, the step, about ``1/n^2`` wide, is narrower than the benchmark's ``xtol``, so every solver
          behaves as it does on the Heaviside step at ``d = 1/2``.
        - The subset: 270 pairs of ``n`` from 1 to 2^16 and ``d`` from 2^-30 to 1/2, so that the subset holds a root in
          the step's tail at every order.

          - ``n`` stops at 2^16, because beyond it, at each ``d``, the core solver configs' evaluation counts barely
            change with ``n``.
          - ``d`` goes down to 2^-30, as in `ButterworthFilterGain`, because at a small ``n`` those counts still change
            down to ``d = 2^-25``.
          - Pairs of a small ``n`` with a small ``d`` whose root lies beyond the interval are invalid.

        - The sweep of ``d`` within the ripples, at ``n = 65``: from 0.71 to 0.99, the case of many roots among the
          ripples. An odd ``n`` keeps the function positive at 0. At a larger ``n``, a level close to 1 would give a
          c-range narrower than validation allows, because each bound lies within 1 ripple of a root.
        """
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("n", 0.0, 20.0, 0.1, ParamNotation.POW2, ParamRounding.NEAREST_INTEGER),
                    ParamAxis("d", -1.0, -1.0, 1.0, ParamNotation.POW2),
                ),
                summary=ROOT_HALFWAY_DOWN_GAIN_STEP_SUMMARY,
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("n", 0.0, 16.0, 0.1, ParamNotation.POW2, ParamRounding.NEAREST_INTEGER),
                    ParamAxis("d", -30.0, -1.0, 0.2, ParamNotation.POW2),
                ),
                n_tuples=270,
                summary=ROOT_IN_GAIN_STEP_OR_TAIL_SUMMARY,
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("n", 6.0, 6.0, 1.0, ParamNotation.POW2, ParamRounding.NEAREST_ODD_INTEGER),
                    ParamAxis("d", 0.71, 0.99, 0.01),
                ),
                summary=(
                    "Many roots, all among the ripples. Test problems get easier as the roots move from the troughs of "
                    "the ripples toward their crests."
                ),
            ),
        )

    def check_param_tuple_validity(self, n: float, d: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = ChebyshevFilterGainParamConditions
        if not (n >= 1.0 and n == math.floor(n)):
            return ParamTupleValidity.new_invalid(conditions.N_IS_POSITIVE_INTEGER)
        elif not self.parametrized_fun(2.0, 0.0, n, 0.0) < d < self.parametrized_fun(0.0, 0.0, n, 0.0):
            return ParamTupleValidity.new_invalid(conditions.LEVEL_LIES_BETWEEN_VALUES_AT_BOUNDS)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"n": 3.0, "d": 0.5}, x=0.0, c=0.0, expected=0.5),  # T_3(0) = 0
        FormulaTestCase.value(params={"n": 3.0, "d": 0.5}, x=1.0, c=0.0, expected=1.0 / math.sqrt(2.0) - 0.5),
        # T_2(1/2) = 2*(1/2)^2 - 1 = -1/2
        FormulaTestCase.value(params={"n": 2.0, "d": 0.5}, x=0.5, c=0.0, expected=1.0 / math.sqrt(1.25) - 0.5),
        # T_2(3/2) = 2*(3/2)^2 - 1 = 7/2, beyond the cutoff
        FormulaTestCase.value(params={"n": 2.0, "d": 0.25}, x=1.5, c=0.0, expected=1.0 / math.sqrt(13.25) - 0.25),
        FormulaTestCase.value(params={"n": 2.0**20, "d": 0.25}, x=2.0, c=0.0, expected=-0.25),  # v is 0
        FormulaTestCase.value(params={"n": 3.0, "d": 0.5}, x=1.25, c=0.25, expected=1.0 / math.sqrt(2.0) - 0.5),
        FormulaTestCase.invalid(params={"n": 0.0, "d": 0.5}),
        FormulaTestCase.invalid(params={"n": 1.5, "d": 0.5}),
        FormulaTestCase.invalid(params={"n": 2.0, "d": 0.8}),  # G_2(0) is 1/sqrt(2), below the level
        FormulaTestCase.invalid(params={"n": 1.0, "d": 0.25}),  # G_1(2) is 1/sqrt(5), above the level
        FormulaTestCase.interval_bounds(params={"n": 3.0, "d": 0.5}, expected=(0.0, 2.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class ChebyshevFilterGainPresentation(FormulaPresentation, formula=ChebyshevFilterGain):
    """This class declares what a reader sees of `ChebyshevFilterGain`."""

    param_presentations = (
        ParamPresentation("n", latex_symbol="n", meaning="The order of the filter."),
        ParamPresentation("d", latex_symbol="d", meaning="The level, between the gain's maximum 1 and its tail at 0."),
    )
    expression = r"\frac{1}{\sqrt{1 + T_{\param{n}}(\x - \c)^2}} - \param{d}"
    interval = "[0, 2]"
    summary = (
        "The gain of the Chebyshev filter, which ripples with equal heights and then falls in a steep step; the "
        "root lies in the step or its tail, or, at a level within the ripples, many roots lie among the ripples."
    )
    notes = (
        r"$T_{\param{n}}$ is the Chebyshev polynomial of the 1st kind. With $u = |\x - \c|$, $T_{\param{n}}(\x - "
        r"\c)^2$ is computed as $\cos(\param{n} \arccos(u))^2$ for $u \le 1$.",
        r"For $u > 1$, where $|T_{\param{n}}(\x - \c)| = \cosh(\param{n} \operatorname{arcosh}(u))$, $f$ is computed "
        r"as $$\frac{2 v}{\sqrt{1 + 6 v^2 + v^4}} - \param{d}, \quad v = e^{-\param{n} \operatorname{arcosh}(u)}.$$ "
        r"Here, $v$ is at most 1, so no value overflows at a high order.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
