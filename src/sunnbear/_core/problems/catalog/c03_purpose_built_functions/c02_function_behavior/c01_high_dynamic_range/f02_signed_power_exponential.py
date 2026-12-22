"""This formula is the exponential of a signed power of ``z0 + x - (d1 + d2)*c``, minus its value at the root."""

import math

from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamNotation,
    ParamRecipe,
    ParamSubsetGrid,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY
from sunnbear._core.utils.math_functions import HIGHEST_N_DECADES_OF_FUNCTION_VALUES, signed_power

# `is_param_tuple_valid` keeps the argument of ``exp`` at most `_HIGHEST_ARGUMENT_OF_EXP` across the interval at
# ``c = 0``, so that ``exp((z0 + d2)^p)``, the largest value of the exponential, stays at or below 10 to the power
# `HIGHEST_N_DECADES_OF_FUNCTION_VALUES`: its limit for the size of a value.
_HIGHEST_ARGUMENT_OF_EXP = HIGHEST_N_DECADES_OF_FUNCTION_VALUES * math.log(10.0)


class SignedPowerExponential(Formula):
    """`SignedPowerExponential` is ``E(z0 + u) - E(z0)`` on ``[-d1, d2]``, with ``E`` the exponential of a signed power.

    ``u = x - (d1 + d2)*c``, and ``E(z) = exp(sign(z)*abs(z)^p)`` has these properties:

    - it tends to 0 on the left, so a large ``d1`` gives f a flat left tail;
    - it is flat at ``z = 0``, where it is 1;
    - it grows faster than an exponential on the right.

    ``p`` is the power, above 1, and ``z0`` is the argument of ``E`` at the root:

    - at ``z0 = 0`` the root is flat, and a larger ``p`` makes it flatter;
    - at ``z0 > 0`` f has a nonzero slope at the root, so f is nearly linear on a narrow interval.

    At ``c = 0`` the root lies at ``x = 0``, and ``d1`` and ``d2`` are its distances to the lower and the upper bound.
    ``c`` shifts x by ``d1 + d2``, the interval's width, per unit of ``c``, so the root lies at ``x = (d1 + d2)*c``.
    """

    number = (3, 2, 1, 2)
    name = "Signed power exponential"
    stable_id = "g2ofu0la"
    param_names = ("p", "z0", "d1", "d2")

    @staticmethod
    def parametrized_fun(x: float, c: float, p: float, z0: float, d1: float, d2: float) -> float:
        """Evaluate ``E(z0 + u) - E(z0)`` as ``exp(z0^p)*expm1(power_difference)``.

        ``power_difference`` is the signed power of ``z0 + u`` minus ``z0^p``. This form keeps full precision next to
        the root, where subtracting the 2 exponentials would cancel their leading digits.
        """
        u = x - (d1 + d2) * c
        power_at_root = signed_power(z0, p)
        if abs(u) < 0.5 * z0:
            # the 2 powers are nearly equal next to the root, so subtracting them would lose their leading digits
            power_difference = power_at_root * math.expm1(p * math.log1p(u / z0))
        else:
            power_difference = signed_power(z0 + u, p) - power_at_root
        return math.exp(power_at_root) * math.expm1(power_difference)

    def interval_bounds(self, p: float, z0: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[-d1, d2]``."""
        return (-d1, d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 5 recipes: 2 for a narrow interval, 2 for a flat root, and 1 for a flat left tail.

        - The 2 recipes of a narrow interval need ``z0 = 1``, because at ``z0 = 0`` a narrower interval does not bring f
          closer to a straight line. They keep ``p = 2``, because on a narrow interval a change of ``p`` affects f in
          the same way as a change of the interval's width.
        - The 2 recipes of a flat root sweep ``p`` finely from 1 to 2, the range where ``p`` changes the difficulty
          most, and more coarsely from 2 to 2^4, because larger powers add no difficulty.
        - The sweeps of ``d1`` in the recipes of a flat root and of a flat left tail stop at 10^6, because validation
          rejects the c-range as too narrow for a much longer tail.
        - Of the sweeps of ``p``, 2 start at 1, because a sweep starts at a round value, and `is_param_tuple_valid`
          drops the tuples with ``p = 1``.
        """
        tail_length_axis = ParamAxis("d1", -1.0, 6.0, 0.25, ParamNotation.POW10)
        return (
            ParamSubsetGrid(
                axes=(
                    ParamAxis("p", 2.0, 2.0, 1.0),
                    ParamAxis("z0", 1.0, 1.0, 1.0),
                    ParamAxis("d1", -10.0, -7.0, 0.05, ParamNotation.POW10),
                    ParamAxis("d2", -10.0, -7.0, 0.05, ParamNotation.POW10),
                ),
                n_tuples=120,
                summary=(
                    r"Almost a straight line: $\param{d1}$ and $\param{d2}$ from $10^{-10}$ to $10^{-7}$, with "
                    r"$\param{p} = 2$, and $\param{z0} = 1$, where the root is not flat."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("p", 2.0, 2.0, 1.0),
                    ParamAxis("z0", 1.0, 1.0, 1.0),
                    ParamAxis("d1", -7.0, -1.0, 0.1, ParamNotation.POW10),
                    ParamAxis("d2", -7.0, -1.0, 0.1, ParamNotation.POW10),
                ),
                n_tuples=80,
                summary=(
                    r"Slightly curved: $\param{d1}$ and $\param{d2}$ from $10^{-7}$ to $10^{-1}$, with "
                    r"$\param{p} = 2$ and $\param{z0} = 1$."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("p", 1.0, 2.0, 0.01),
                    ParamAxis("z0", 0.0, 0.0, 1.0),
                    tail_length_axis,
                    ParamAxis("d2", -1.0, 1.0, 0.25, ParamNotation.POW10),
                ),
                n_tuples=200,
                summary=(
                    r"Slightly flat to flat root: $\param{z0} = 0$, $\param{p}$ from just above 1 to 2, $\param{d1}$ "
                    r"from $10^{-1}$ to $10^6$, the longest tail at which validation still accepts the range of $\c$ "
                    r"as wide enough, and $\param{d2}$ from $10^{-1}$ to 10."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("p", 1.0, 4.0, 0.1, ParamNotation.POW2),
                    ParamAxis("z0", 0.0, 0.0, 1.0),
                    tail_length_axis,
                    ParamAxis("d2", -1.0, 0.0, 0.25, ParamNotation.POW10),
                ),
                n_tuples=80,
                summary=(
                    r"Flat to very flat root: $\param{z0} = 0$, $\param{p}$ from 2 to $2^4$, $\param{d1}$ from "
                    r"$10^{-1}$ to $10^6$, and $\param{d2}$ from $10^{-1}$ to 1."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("p", 0.0, 3.0, 0.1, ParamNotation.POW2),
                    ParamAxis("z0", 1.0, 1.0, 1.0),
                    tail_length_axis,
                    ParamAxis("d2", -2.0, 0.0, 0.25, ParamNotation.POW10),
                ),
                n_tuples=200,
                summary=(
                    r"Sloped root, short to long flat tail: $\param{z0} = 1$, $\param{p}$ from just above 1 to $2^3$, "
                    r"$\param{d1}$ from $10^{-1}$ to $10^6$, and $\param{d2}$ from $10^{-2}$ to 1."
                ),
            ),
        )

    def is_param_tuple_valid(self, p: float, z0: float, d1: float, d2: float) -> bool:
        """Check the parameter conditions listed in the presentation's `param_conditions`.

        The condition on ``(z0 + d2)^p`` is checked through its logarithm, because the power itself can overflow.
        """
        if not (p > 1.0 and z0 >= 0.0 and d1 > 0.0 and d2 > 0.0):
            return False
        else:
            return p * math.log(z0 + d2) <= math.log(_HIGHEST_ARGUMENT_OF_EXP)

    test_cases = (
        # f is 0 at the root, at z0 = 0 and at z0 = 1
        FormulaTestCase.value(params={"p": 2.0, "z0": 0.0, "d1": 1.0, "d2": 1.0}, x=0.0, c=0.0, expected=0.0),
        FormulaTestCase.value(params={"p": 2.0, "z0": 1.0, "d1": 1.0, "d2": 1.0}, x=0.0, c=0.0, expected=0.0),
        # c = 1/4 moves the root by a quarter of the interval's width 2
        FormulaTestCase.value(params={"p": 2.0, "z0": 1.0, "d1": 1.0, "d2": 1.0}, x=0.5, c=0.25, expected=0.0),
        # the signed power of -1/2 is -1/8
        FormulaTestCase.value(
            params={"p": 3.0, "z0": 0.0, "d1": 1.0, "d2": 1.0},
            x=-0.5,
            c=0.0,
            expected=math.exp(-0.125) - 1.0,
            rtol=1e-14,
        ),
        # (1 + 1/4)^2 = 25/16, at an x within z0/2 of the root, where the formula computes the difference of the powers
        # with log1p
        FormulaTestCase.value(
            params={"p": 2.0, "z0": 1.0, "d1": 1.0, "d2": 1.0},
            x=0.25,
            c=0.0,
            expected=math.exp(1.5625) - math.e,
            rtol=1e-14,
        ),
        # deep in the flat left tail, E is 0
        FormulaTestCase.value(
            params={"p": 2.0, "z0": 1.0, "d1": 1000.0, "d2": 1.0}, x=-1000.0, c=0.0, expected=-math.e, rtol=1e-14
        ),
        FormulaTestCase.invalid(params={"p": 1.0, "z0": 1.0, "d1": 1.0, "d2": 1.0}),  # a plain exponential
        FormulaTestCase.invalid(params={"p": 2.0, "z0": -1.0, "d1": 1.0, "d2": 1.0}),
        FormulaTestCase.invalid(params={"p": 2.0, "z0": 0.0, "d1": 0.0, "d2": 1.0}),  # the root on the lower bound
        FormulaTestCase.invalid(params={"p": 2.0, "z0": 0.0, "d1": 1.0, "d2": 0.0}),  # the root on the upper bound
        FormulaTestCase.invalid(params={"p": 2.0, "z0": 0.0, "d1": 1.0, "d2": 30.0}),  # f overflows at the upper bound
        FormulaTestCase.interval_bounds(params={"p": 2.0, "z0": 1.0, "d1": 10.0, "d2": 0.5}, expected=(-10.0, 0.5)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class SignedPowerExponentialPresentation(FormulaPresentation, formula=SignedPowerExponential):
    """This class declares what a reader sees of `SignedPowerExponential`."""

    param_presentations = (
        ParamPresentation("p", latex_symbol="p"),
        ParamPresentation("z0", latex_symbol="z_0", meaning=r"The argument of $\fn{E}$ at the root."),
        ParamPresentation(
            "d1", latex_symbol="d_1", meaning=r"The distance from the root to the lower bound at $\c = 0$."
        ),
        ParamPresentation(
            "d2", latex_symbol="d_2", meaning=r"The distance from the root to the upper bound at $\c = 0$."
        ),
    )
    definitions = (
        (r"\fn{E}(\x)", r"\exp\left(\signedpower{\x}{\param{p}}\right)"),
        (r"\tmp{u}", r"\x - (\param{d1} + \param{d2}) \, \c"),
    )
    expression = r"\fn{E}(\param{z0} + \tmp{u}) - \fn{E}(\param{z0})"
    interval = r"[-\param{d1}, \param{d2}]"
    summary = (
        r"The exponential of a signed power, minus its value at the root. The root is flat at $\param{z0} = 0$, and "
        r"flatter for a larger $\param{p}$. At $\param{z0} > 0$ the root is not flat: on a narrow interval the "
        r"function is nearly a straight line, and on a wide one it has a long flat left tail followed by steep growth."
    )
    notes = (
        r"$\c$ moves the root in units of the interval's width $\param{d1} + \param{d2}$.",
        r"The formula computes the difference as $$\exp(\param{z0}^{\param{p}}) \left(\exp\left("
        r"\signedpower{(\param{z0} + \tmp{u})}{\param{p}} - \param{z0}^{\param{p}}\right) - 1\right),$$ with "
        r"$\exp(\cdot) - 1$ computed by a single function, not by a subtraction. Where $|\tmp{u}| < \param{z0} / 2$, "
        r"the difference of the 2 powers is computed as $\param{z0}^{\param{p}} (e^{\param{p} v} - 1)$, with "
        r"$v = \ln(1 + \tmp{u} / \param{z0})$. So $f$ keeps full precision next to its root.",
        r"Up to $\param{p} = 2^4$, the largest power in the recipes, $f$ underflows to 0 only on a band of about "
        r"$10^{-20}$ on each side of a flat root. That band is far narrower than the solvers' tolerance, so $f$ needs "
        r"no tiny linear term there.",
    )
    param_conditions = (
        r"$\param{p} > 1$, because $\param{p} = 1$ would give a plain exponential",
        r"$\param{z0} \ge 0$",
        r"$\param{d1} > 0$ and $\param{d2} > 0$",
        r"$(\param{z0} + \param{d2})^{\param{p}} \le 300 \ln(10)$, so that $f$ stays below $10^{300}$ on the "
        r"interval at $\c = 0$",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=lambda d1, d2: d1 + d2)
