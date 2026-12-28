"""This formula is the pressure of a van der Waals gas against its volume, minus a level: ``P(x - c) - P(1 + d)``."""

import numba

from sunnbear._core.problems.catalog.presentation_notes import offset_from_root_note, root_moves_by_c_note
from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamConditionsEnum,
    ParamNotation,
    ParamProductGrid,
    ParamRecipe,
    ParamSubsetGrid,
    ParamTupleValidity,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY
from sunnbear._core.utils.math_functions import offset_from_root

_VOLUME_OF_POLE = 1.0 / 3.0


class ReducedVanDerWaalsIsothermParamConditions(ParamConditionsEnum):
    """This enum holds the conditions on the parameters of `ReducedVanDerWaalsIsotherm`."""

    T_IS_POSITIVE = r"$\param{T} > 0$"
    ROOT_AND_BOUNDS_LIE_RIGHT_OF_POLE = r"$\frac{1}{3} < \param{a} < \param{b}$, and $1 + \param{d} > \frac{1}{3}$"
    BOUNDS_HAVE_OPPOSITE_SIGNS = r"$f$ has opposite signs at $\param{a}$ and $\param{b}$, for $\c = 0$"


class ReducedVanDerWaalsIsotherm(Formula):
    """`ReducedVanDerWaalsIsotherm` is ``P(x - c) - P(1 + d)`` on ``[a, b]``.

    ``P(v) = 8*T/(3*v - 1) - 3/v^2`` is the van der Waals equation: the pressure of a gas at the volume ``v`` and the
    temperature ``T``, each divided by its value at the gas's critical point. ``x`` is the volume.

    ``P`` has a pole at ``v = 1/3``, the volume of the molecules themselves, and decays for a large ``v``. The
    temperature determines how ``P`` behaves between the pole and that decay:

    - above the critical temperature, ``T > 1``, ``P`` always decreases;
    - at the critical temperature, ``P`` also always decreases, with a horizontal inflection point at ``v = 1``;
    - below the critical temperature, ``P`` has a minimum and a maximum, between which the gas condenses, so ``P`` can
      take the same value at 3 volumes.

    The parameters are:

    - ``T``, the temperature, above 0;
    - ``d``, the distance of the root ``1 + d`` from the critical volume 1; at ``T = 1`` and ``d = 0``, the root is
      the critical point, a triple root;
    - ``a`` and ``b``, the bounds of the interval, both above the pole.

    ``c`` shifts x, so the root lies at ``x = 1 + d + c``.

    The formula computes the difference of the 2 pressures with `van_der_waals_pressure_difference`, which returns a
    product that contains the offset from the root as a factor, so that the difference does not cancel next to the root.

    References:
        - van der Waals, J. D. (1873). Over de continuiteit van den gas- en vloeistoftoestand. PhD thesis, Leiden.
    """

    number = (2, 14, 4)
    name = "Reduced van der Waals isotherm"
    stable_id = "s347iu3o"
    param_names = ("T", "d", "a", "b")
    param_conditions = (ReducedVanDerWaalsIsothermParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, T: float, d: float, a: float, b: float) -> float:  # noqa: N803
        """Evaluate ``P(1 + d + offset) - P(1 + d)`` at ``offset = x - c - (1 + d)``."""
        return van_der_waals_pressure_difference(offset_from_root(x, c, 1.0 + d), d, T)

    def interval_bounds(self, T: float, d: float, a: float, b: float) -> tuple[float, float]:  # noqa: N803
        """Return the interval ``[a, b]``."""
        return (a, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 4 recipes: the critical point, roots next to it, and temperatures above and below critical.

        - The critical point: ``T = 1`` and ``d = 0``, with few test problems, because they hardly differ from each
          other.
        - Next to the critical point: ``T = 1``, and ``d`` from 2^-30 to 1.
        - Above the critical temperature: ``T`` from 1.05 to 2, with the root at the critical volume.
        - Below the critical temperature: ``T`` from 0.86 to 0.99, with 1 root at the critical volume, 1 on each side of
          it, and all 3 inside the interval.

        The lower bound lies from 0.4 to 0.9, right of the pole at 1/3, and the upper bound up to 2^30.
        """
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("T", 1.0, 1.0, 1.0),
                    ParamAxis("d", 0.0, 0.0, 1.0),
                    ParamAxis("a", 0.4, 0.9, 0.1),
                    ParamAxis("b", 1.0, 19.0, 6.0, ParamNotation.POW2),
                ),
                summary="The root is the gas's critical point, a triple root.",
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("T", 1.0, 1.0, 1.0),
                    ParamAxis("d", -30.0, 0.0, 0.5, ParamNotation.POW2),
                    ParamAxis("a", 0.4, 0.9, 0.1),
                    ParamAxis("b", 2.0, 20.0, 2.0, ParamNotation.POW2),
                ),
                n_tuples=150,
                summary=(
                    "The temperature is critical, and the root lies right of the critical volume, in some test "
                    "problems extremely close to it. The closer the root, the harder the test problems."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("T", 1.05, 2.0, 0.05),
                    ParamAxis("d", 0.0, 0.0, 1.0),
                    ParamAxis("a", 0.4, 0.9, 0.1),
                    ParamAxis("b", 1.0, 30.0, 1.0, ParamNotation.POW2),
                ),
                n_tuples=120,
                summary=(
                    "The temperature is above critical, so the function always decreases. Test problems get harder as "
                    "the interval reaches further right."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("T", 0.86, 0.99, 0.01),
                    ParamAxis("d", 0.0, 0.0, 1.0),
                    ParamAxis("a", 0.4, 0.5, 0.02),
                    ParamAxis("b", 3.0, 30.0, 1.0, ParamNotation.POW2),
                ),
                n_tuples=100,
                summary="The temperature is below critical, where the gas condenses: the function has 3 roots.",
            ),
        )

    def check_param_tuple_validity(self, T: float, d: float, a: float, b: float) -> ParamTupleValidity:  # noqa: N803
        """Check the conditions in `param_conditions`."""
        conditions = ReducedVanDerWaalsIsothermParamConditions
        if not T > 0.0:
            return ParamTupleValidity.new_invalid(conditions.T_IS_POSITIVE)
        elif not (_VOLUME_OF_POLE < a < b and 1.0 + d > _VOLUME_OF_POLE):
            return ParamTupleValidity.new_invalid(conditions.ROOT_AND_BOUNDS_LIE_RIGHT_OF_POLE)
        elif not self._has_opposite_signs_at_bounds(T, d, a, b):
            return ParamTupleValidity.new_invalid(conditions.BOUNDS_HAVE_OPPOSITE_SIGNS)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"T": 1.0, "d": 0.0, "a": 0.5, "b": 4.0}, x=1.0, c=0.0, expected=0.0),
        FormulaTestCase.value(params={"T": 1.0, "d": 0.5, "a": 0.5, "b": 4.0}, x=1.75, c=0.25, expected=0.0),
        FormulaTestCase.value(params={"T": 1.0, "d": 0.0, "a": 0.5, "b": 4.0}, x=2.0, c=0.0, expected=-0.15),
        FormulaTestCase.value(params={"T": 1.0, "d": 0.0, "a": 0.5, "b": 4.0}, x=0.5, c=0.0, expected=3.0),
        FormulaTestCase.value(params={"T": 1.25, "d": 0.0, "a": 0.5, "b": 4.0}, x=2.0, c=0.0, expected=-0.75),
        FormulaTestCase.value(params={"T": 1.0, "d": 1.0, "a": 0.5, "b": 4.0}, x=1.0, c=0.0, expected=0.15),
        # at T = 15/16, the 3 roots are 2/3, 1 and 2
        FormulaTestCase.value(params={"T": 0.9375, "d": 0.0, "a": 0.5, "b": 4.0}, x=2.0, c=0.0, expected=0.0),
        FormulaTestCase.invalid(params={"T": 0.0, "d": 0.0, "a": 0.5, "b": 4.0}),
        FormulaTestCase.invalid(params={"T": 1.0, "d": -0.75, "a": 0.5, "b": 4.0}),  # the root left of the pole
        FormulaTestCase.invalid(params={"T": 1.0, "d": 0.0, "a": 0.25, "b": 4.0}),  # the pole inside the interval
        FormulaTestCase.invalid(params={"T": 1.0, "d": 0.0, "a": 4.0, "b": 0.5}),
        FormulaTestCase.invalid(params={"T": 1.0, "d": 0.0, "a": 2.0, "b": 4.0}),  # f is negative at both bounds
        FormulaTestCase.interval_bounds(params={"T": 1.0, "d": 0.0, "a": 0.5, "b": 4.0}, expected=(0.5, 4.0)),
    )


# ==================================================================================================
#  Helpers
# ==================================================================================================
# `ReducedVanDerWaalsIsotherm.parametrized_fun` calls this function, so numba compiles it, and numba cannot compile a
# method.
@numba.njit
def van_der_waals_pressure_difference(offset: float, d: float, temperature: float) -> float:
    """Return ``P(1 + d + offset) - P(1 + d)`` without cancellation next to ``1 + d``, also next to the critical point.

    ``P(v) = 8*T/(3*v - 1) - 3/v^2`` is the pressure at the volume ``v``. At the critical temperature, ``P`` has a
    horizontal inflection point at the critical volume ``v = 1``, so the pressures at 2 volumes next to ``v = 1`` agree
    in nearly all of their digits.

    The function computes the difference as a product with the factor ``offset``, which does not cancel next to ``offset
    = 0``. Below the critical temperature, the difference can also be 0 at 2 other values of ``offset``, and next to
    those it does lose digits.

    Args:
        offset: The difference of the 2 volumes, above ``-2/3 - d``, so that the volume ``1 + d + offset`` lies right of
            the pole of ``P`` at 1/3.
        d: The distance of the reference volume from the critical volume, above -2/3.
        temperature: The temperature ``T``.
    """
    # The function compares the pressures at 2 volumes: ``r``, the reference volume, and ``v = r + offset``. ``w`` is
    # the distance of ``v`` from the critical volume.
    w = d + offset
    r = 1.0 + d
    v = 1.0 + w
    v_squared_times_r_squared = v * v * r * r
    # At T = 1, the numerator is ``3*(v + r)*(3*v - 1)*(3*r - 1) - 24*v^2*r^2``. Written out in w and d, its constant
    # and linear terms are 0, so nothing cancels next to the critical point.
    numerator_at_critical_temperature = -6.0 * (w * w + w * d + d * d) - 21.0 * w * d * (w + d) - 24.0 * w * w * d * d
    numerator = numerator_at_critical_temperature - 24.0 * (temperature - 1.0) * v_squared_times_r_squared
    return offset * numerator / ((3.0 * v - 1.0) * (3.0 * r - 1.0) * v_squared_times_r_squared)


# ==================================================================================================
#  Presentation
# ==================================================================================================
class ReducedVanDerWaalsIsothermPresentation(FormulaPresentation, formula=ReducedVanDerWaalsIsotherm):
    """This class declares what a reader sees of `ReducedVanDerWaalsIsotherm`."""

    param_presentations = (
        ParamPresentation("T", latex_symbol="T", meaning="The temperature, divided by the critical temperature."),
        ParamPresentation(
            "d", latex_symbol="d", meaning=r"The distance of the root at $\c = 0$ from the critical volume, 1."
        ),
        ParamPresentation("a", latex_symbol="a", meaning="The lower bound of the interval."),
        ParamPresentation("b", latex_symbol="b", meaning="The upper bound of the interval."),
    )
    definitions = ((r"\fn{P}(\x)", r"\frac{8 \param{T}}{3 \x - 1} - \frac{3}{\x^2}"),)
    expression = r"\fn{P}(\x - \c) - \fn{P}(1 + \param{d})"
    interval = r"[\param{a}, \param{b}]"
    summary = (
        "The pressure of a van der Waals gas as a function of its volume at a constant temperature, minus a level. The "
        "critical point is a triple root; below the critical temperature, the function can have 3 roots."
    )
    notes = (
        r"$\fn{P}(\x)$ is the van der Waals equation, with the pressure, the volume $\x$ and the temperature divided "
        r"by their values at the gas's critical point, so that every gas has the same equation. An isotherm is the "
        r"curve of the pressure against the volume at a constant temperature.",
        root_moves_by_c_note(r"1 + \param{d}"),
        offset_from_root_note(r"1 + \param{d}"),
        r"The difference of the 2 pressures is computed as a product that contains $\Delta$ as a factor, so that it "
        r"keeps full precision next to the root, also at the triple root.",
        r"$\fn{P}$ has a pole at $\x = \frac{1}{3}$, the volume of the molecules themselves, so $\param{a}$ and the "
        r"root lie to the right of the pole.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
