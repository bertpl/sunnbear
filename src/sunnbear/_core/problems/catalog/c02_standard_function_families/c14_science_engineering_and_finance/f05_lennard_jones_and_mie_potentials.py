"""This formula is the Lennard-Jones potential and its Mie variants minus a level, ``u^(-2*p) - u^(-p) - d``."""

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
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ScalesX
from sunnbear._core.utils.math_functions import LOWEST_ABS_VALUE_AWAY_FROM_ROOTS

# In the recipes, the values of ``p`` grow by a factor of 2^0.5 and are rounded to whole numbers, so that the power 6 of
# the Lennard-Jones potential is one of them.
_POWER_AXIS = ParamAxis("p", 0.0, 6.0, 0.5, ParamNotation.POW2, ParamRounding.NEAREST_INTEGER)


class LennardJonesAndMiePotentialsParamConditions(ParamConditionsEnum):
    """This enum holds the conditions on the parameters of `LennardJonesAndMiePotentials`."""

    P_IS_POSITIVE_INTEGER = r"$\param{p}$ is an integer of at least 1"
    BOUNDS_ARE_POSITIVE_AND_ORDERED = r"$0 < \param{a} < \param{b}$"
    AT_LEVEL_0_FUNCTION_IS_NONZERO_ON_TAIL = (
        r"for $\param{d} = 0$, $\param{b}^{-\param{p}} \ge 2^{-1000}$, so that the potential does not underflow to 0 "
        "on the tail"
    )
    BOUNDS_HAVE_OPPOSITE_SIGNS = r"$f$ has opposite signs at $\param{a}$ and $\param{b}$, for $\c = 0$"


class LennardJonesAndMiePotentials(Formula):
    """`LennardJonesAndMiePotentials` is ``u^(-2*p) - u^(-p) - d`` with ``u = x*exp(-c)``, on ``[a, b]``.

    ``4*(u^(-2*p) - u^(-p))`` is the energy of 2 molecules at the distance ``u``. The potential has a minimum,
    called its well. The energy is in units of the well's depth, and the distance is in units of the distance at which
    the energy is 0.

    ``p = 6`` gives the Lennard-Jones potential, and the other values of ``p`` give Mie potentials whose first power is
    twice the second.

    The potential falls extremely steeply from its pole at ``u = 0``, through its zero at ``u = 1``, to the bottom of
    the well at ``u = 2^(1/p)``, where ``u^(-2*p) - u^(-p)`` is -1/4. This steep part is called the wall. The potential
    then rises along a flat tail toward 0.

    - ``p`` is the lower of the potential's 2 powers, a whole number of at least 1; the higher one is ``2*p``.
    - ``d`` is the energy level, divided by 4 times the well's depth. For ``d >= 0``, the root lies on the wall, and for
      ``-1/4 < d < 0``, there is 1 root on the wall and 1 on the tail.
    - ``a`` and ``b`` are the bounds of the interval.

    A tuple is valid only when the function has opposite signs at the 2 bounds, so that the interval holds 1 root.

    ``c`` scales x by ``exp(c)``, which is a change of the molecules' size, so the pole stays at 0, outside the
    interval. A shift would move the pole toward the interval.

    With ``y = u^(-p)``, the formula computes ``y*(y - 1) - d``, with ``y - 1`` as ``expm1(log(y))``, which does not
    cancel next to the zero of the potential at ``u = 1``.

    ``log(u)`` is computed from the product ``x*exp(-c)``, because next to a root at a large x, ``log(x) - c`` would
    round to the same value for several neighboring floats ``x``.

    References:
        - Mie, G. (1903). Zur kinetischen Theorie der einatomigen Körper. Annalen der Physik, 316(8), 657-697.
          https://doi.org/10.1002/andp.19033160802
        - Lennard-Jones, J. E. (1931). Cohesion. Proceedings of the Physical Society, 43(5), 461-482.
          https://doi.org/10.1088/0959-5309/43/5/301
    """

    number = (2, 14, 5)
    name = "Lennard-Jones and Mie potentials"
    stable_id = "uxp2xl5f"
    param_names = ("p", "d", "a", "b")
    param_conditions = (LennardJonesAndMiePotentialsParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, p: float, d: float, a: float, b: float) -> float:
        """Evaluate ``y*(y - 1) - d`` at ``y = u^(-p)`` and ``u = x*exp(-c)``."""
        log_y = -p * math.log(x * math.exp(-c))
        return math.exp(log_y) * math.expm1(log_y) - d

    def interval_bounds(self, p: float, d: float, a: float, b: float) -> tuple[float, float]:
        """Return the interval ``[a, b]``."""
        return (a, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 3 recipes: the potential's zero, a root on the wall, and a root on the tail.

        - The zero: ``d = 0``.
        - On the wall: ``d`` from 1/16 to 2^20.
        - On the tail: ``d`` from -1/8 to -2^-30, with the lower bound at 1.5. The lower bound has to lie between the
          function's 2 roots, and its place between them hardly matters for the difficulty.

        In the recipes of the zero and on the wall, the lower bound runs from the pole at 0 to the potential's zero at
        1. In every recipe, ``p`` runs from 1 to 64, and the upper bound lies up to 2^40.

        `check_param_tuple_validity` drops the tuples whose root lies outside the interval, and those at ``d = 0`` for
        which ``b^(-p)`` would underflow to 0, so a large ``p`` allows only a smaller upper bound there.
        """
        return (
            ParamProductGrid(
                axes=(
                    _POWER_AXIS,
                    ParamAxis("d", 0.0, 0.0, 1.0),
                    ParamAxis("a", 0.0, 1.0, 0.1),
                    ParamAxis("b", 0.5, 40.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=220,
                summary=(
                    "The root is that of the potential itself, between an extremely steep part at short distances and "
                    "a nearly flat part at large distances."
                ),
            ),
            ParamProductGrid(
                axes=(
                    _POWER_AXIS,
                    ParamAxis("d", -4.0, 20.0, 1.0, ParamNotation.POW2),
                    ParamAxis("a", 0.0, 1.0, 0.1),
                    ParamAxis("b", 0.5, 40.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=290,
                summary=(
                    "The energy level is positive, and the root lies at a short distance, where the potential is "
                    "steep. A still higher level hardly changes the difficulty."
                ),
            ),
            ParamProductGrid(
                axes=(
                    _POWER_AXIS,
                    ParamAxis("d", -30.0, -3.0, 1.0, ParamNotation.NEG_POW2),
                    ParamAxis("a", 1.5, 1.5, 1.0),
                    ParamAxis("b", 2.0, 40.0, 1.0, ParamNotation.POW2),
                ),
                n_tuples=190,
                summary=(
                    "The energy level is negative, and the root lies right of the potential's minimum, where the "
                    "potential slowly rises toward 0. Levels closer to 0 are mostly harder, until the difficulty "
                    "levels off."
                ),
            ),
        )

    def check_param_tuple_validity(self, p: float, d: float, a: float, b: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = LennardJonesAndMiePotentialsParamConditions
        if not (p >= 1.0 and p == math.floor(p)):
            return ParamTupleValidity.new_invalid(conditions.P_IS_POSITIVE_INTEGER)
        elif not 0.0 < a < b:
            return ParamTupleValidity.new_invalid(conditions.BOUNDS_ARE_POSITIVE_AND_ORDERED)

        # At a level other than 0, f approaches ``-d`` on the tail, so only ``d = 0`` needs the limit on ``b^(-p)``. For
        # a ``b`` below 1, ``b^(-p)`` lies above 1 and can overflow, so the power is computed only for a ``b`` of at
        # least 1.
        if d == 0.0 and not max(b, 1.0) ** -p >= LOWEST_ABS_VALUE_AWAY_FROM_ROOTS:
            return ParamTupleValidity.new_invalid(conditions.AT_LEVEL_0_FUNCTION_IS_NONZERO_ON_TAIL)
        elif not self._has_opposite_signs_at_bounds(p, d, a, b):
            return ParamTupleValidity.new_invalid(conditions.BOUNDS_HAVE_OPPOSITE_SIGNS)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"p": 6.0, "d": 0.0, "a": 0.5, "b": 4.0}, x=1.0, c=0.0, expected=0.0),
        FormulaTestCase.value(params={"p": 6.0, "d": 0.0, "a": 0.5, "b": 4.0}, x=0.5, c=0.0, expected=4032.0),  # 64*63
        FormulaTestCase.value(params={"p": 2.0, "d": 0.0, "a": 0.5, "b": 4.0}, x=2.0, c=0.0, expected=-0.1875),
        FormulaTestCase.value(params={"p": 2.0, "d": 1.0, "a": 0.5, "b": 4.0}, x=0.5, c=0.0, expected=11.0),  # 4*3 - 1
        FormulaTestCase.value(params={"p": 2.0, "d": 0.0, "a": 0.5, "b": 4.0}, x=2.0, c=math.log(4.0), expected=12.0),
        # the root on the tail, at u^2 = 4 + sqrt(8) for the level -1/8
        FormulaTestCase.value(
            params={"p": 2.0, "d": -0.125, "a": 1.25, "b": 4.0}, x=math.sqrt(4.0 + math.sqrt(8.0)), c=0.0, expected=0.0
        ),
        FormulaTestCase.invalid(params={"p": 0.0, "d": 0.0, "a": 0.5, "b": 4.0}),
        FormulaTestCase.invalid(params={"p": 2.5, "d": 0.0, "a": 0.5, "b": 4.0}),
        FormulaTestCase.invalid(params={"p": 2.0, "d": 0.0, "a": 0.0, "b": 4.0}),  # the pole on a bound
        FormulaTestCase.invalid(params={"p": 2.0, "d": 0.0, "a": 4.0, "b": 0.5}),
        FormulaTestCase.invalid(params={"p": 400.0, "d": 0.0, "a": 0.1, "b": 2.0}),  # a^(-p) overflows
        FormulaTestCase.invalid(params={"p": 32.0, "d": 0.0, "a": 0.5, "b": 1e10}),  # b^(-p) is 1e-320
        FormulaTestCase.invalid(params={"p": 2.0, "d": 0.0, "a": 2.0, "b": 4.0}),  # f is negative at both bounds
        FormulaTestCase.invalid(params={"p": 2.0, "d": -0.125, "a": 0.5, "b": 100.0}),  # 2 roots, around the well
        FormulaTestCase.interval_bounds(params={"p": 6.0, "d": 0.0, "a": 0.5, "b": 4.0}, expected=(0.5, 4.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class LennardJonesAndMiePotentialsPresentation(FormulaPresentation, formula=LennardJonesAndMiePotentials):
    """This class declares what a reader sees of `LennardJonesAndMiePotentials`."""

    param_presentations = (
        ParamPresentation(
            "p",
            latex_symbol="p",
            meaning=(
                r"The lower of the potential's 2 powers; the higher one is $2 \param{p}$. The Lennard-Jones potential "
                r"has $\param{p} = 6$."
            ),
        ),
        ParamPresentation(
            "d", latex_symbol="d", meaning="The energy level, divided by 4 times the depth of the potential's minimum."
        ),
        ParamPresentation("a", latex_symbol="a", meaning="The lower bound of the interval."),
        ParamPresentation("b", latex_symbol="b", meaning="The upper bound of the interval."),
    )
    definitions = ((r"\tmp{u}", r"\x e^{-\c}"),)
    expression = r"\tmp{u}^{-2 \param{p}} - \tmp{u}^{-\param{p}} - \param{d}"
    interval = r"[\param{a}, \param{b}]"
    summary = (
        "The energy of 2 molecules as a function of the distance between them, minus a level, with 1 root: at a "
        "short distance, where the energy falls extremely steeply, or at a larger one, where it slowly rises toward 0."
    )
    notes = (
        r"With $y = \tmp{u}^{-\param{p}}$, $f$ is computed as $$y (y - 1) - \param{d},$$ with $y - 1$ computed without "
        r"cancellation, so that $f$ keeps full precision next to $\tmp{u} = 1$, where the potential is 0.",
        r"The energy of 2 molecules at the distance $R$ is $$4 \varepsilon \left(\left(\frac{\sigma}{R}\right)^{12} - "
        r"\left(\frac{\sigma}{R}\right)^{6}\right)$$ in the Lennard-Jones potential, with $\varepsilon$ the depth of "
        r"its minimum and $\sigma$ the distance at which the energy is 0. So $\tmp{u} = \frac{R}{\sigma}$, and "
        r"$\param{d}$ is an energy divided by $4 \varepsilon$.",
        r"A Mie potential has other powers than the Lennard-Jones potential; here, the first is always twice the "
        r"second.",
        r"The potential $\tmp{u}^{-2 \param{p}} - \tmp{u}^{-\param{p}}$ has its minimum, $-\frac{1}{4}$, at $\tmp{u} = "
        r"2^{1/\param{p}}$.",
    )
    effect_of_c = ScalesX()
