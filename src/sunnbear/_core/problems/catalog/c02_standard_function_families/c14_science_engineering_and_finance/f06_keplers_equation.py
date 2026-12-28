"""This formula is Kepler's equation for the position of a planet on its orbit, ``F(x - c) - F(r)``."""

import math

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
from sunnbear._core.utils.math_functions import argument_minus_sine, offset_from_root


class KeplersEquationParamConditions(ParamConditionsEnum):
    """`KeplersEquationParamConditions` holds the conditions on the parameters of `KeplersEquation`."""

    Q_IS_IN_RANGE = r"$0 \le \param{q} \le 1$"
    DISTANCES_ARE_POSITIVE = r"$\param{d1} > 0$ and $\param{d2} > 0$, so that the root lies inside the interval"


class KeplersEquation(Formula):
    """`KeplersEquation` is ``F(x - c) - F(r)`` on ``[r - d1, r + d2]``, with ``F(x) = x - (1 - q)*sin(x)``.

    The equation is ``x - e*sin(x) = M``, in which:

    - ``x``, the eccentric anomaly, is an angle that gives the planet's position;
    - ``M``, the mean anomaly, grows evenly with time;
    - ``e = 1 - q`` is the orbit's eccentricity.

    ``F`` never decreases, so f has exactly 1 root. At eccentricity 1, ``F`` is flat at every full turn; at an
    eccentricity close to 1, ``F`` is nearly flat there.

    - ``q`` is the distance of the eccentricity from 1, from 0 to 1. The formula takes the distance, not the
      eccentricity, because an eccentricity within about 10^-16 of 1 rounds to 1. At ``q = 0``, ``F`` has a triple root
      at 0.
    - ``r`` is the root at ``c = 0``, which sets the mean anomaly, ``M = F(r)``.
    - ``d1`` and ``d2`` are the distances from the root to the lower and the upper bound.

    ``c`` shifts x, so the root lies at ``x = r + c``, and the flat points of ``F`` move along with the root. If ``c``
    changed ``M`` instead, the flat points would stay in place and the root would move away from the one at 0, so every
    test problem would be easy.

    With ``offset = x - c - r``, the formula computes the difference as::

        q*offset + (1 - q)*(2*(offset/2 - sin(offset/2)) + 4*sin(offset/2)*sin(r/2 + offset/4)^2)

    Its 3 terms have the same sign for ``abs(offset) < 2*pi``, so they don't cancel next to the root, also where the
    root is a triple one.
    """

    number = (2, 14, 6)
    name = "Kepler's equation"
    stable_id = "piez64di"
    param_names = ("q", "r", "d1", "d2")
    param_conditions = (KeplersEquationParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, q: float, r: float, d1: float, d2: float) -> float:
        """Evaluate ``F(r + offset) - F(r)`` as a sum of 3 terms that don't cancel next to the root."""
        offset = offset_from_root(x, c, r)
        sin_half_offset = math.sin(0.5 * offset)
        difference_at_eccentricity_1 = (
            2.0 * argument_minus_sine(0.5 * offset) + 4.0 * sin_half_offset * math.sin(0.5 * r + 0.25 * offset) ** 2
        )
        return q * offset + (1.0 - q) * difference_at_eccentricity_1

    def interval_bounds(self, q: float, r: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[r - d1, r + d2]``."""
        return (r - d1, r + d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 4 recipes: the triple root, eccentricities close to 1, ordinary orbits, and roots near the flat point.

        - The triple root: ``q = 0`` and ``r = 0``, with ``d1`` up to 4 and ``d2`` from 1/2 to 128.
        - Eccentricities close to 1: ``r = 0``, with ``q`` from 10^-20 to 10^-1.
        - Ordinary orbits: ``q`` from 0.1 to 0.9, with ``r`` on the first half turn.
        - Near the flat point: ``q = 0``, with ``r`` from 2^-30 to 1/2.
        """
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("q", 0.0, 0.0, 1.0),
                    ParamAxis("r", 0.0, 0.0, 1.0),
                    ParamAxis("d1", -2.0, 2.0, 2.0, ParamNotation.POW2),
                    ParamAxis("d2", -1.0, 7.0, 2.0, ParamNotation.POW2),
                ),
                summary="The orbit has eccentricity 1, and the root lies at 0, where the function has a triple root.",
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("q", -20.0, -1.0, 0.5, ParamNotation.POW10),
                    ParamAxis("r", 0.0, 0.0, 1.0),
                    ParamAxis("d1", -2.0, 8.0, 1.0, ParamNotation.POW2),
                    ParamAxis("d2", -2.0, 8.0, 1.0, ParamNotation.POW2),
                ),
                n_tuples=130,
                summary=(
                    "The root is a simple one, but the closer the eccentricity is to 1, the more the root looks like "
                    "a triple root to a solver, and the harder the test problems."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("q", 0.1, 0.9, 0.1),
                    ParamAxis("r", 0.25, 3.0, 0.25),
                    ParamAxis("d1", -2.0, 10.0, 1.0, ParamNotation.POW2),
                    ParamAxis("d2", -2.0, 10.0, 1.0, ParamNotation.POW2),
                ),
                n_tuples=80,
                summary=(
                    "The orbit is an ordinary ellipse, and the root lies on the first half turn. The interval's width "
                    "ranges from part of a turn to many turns."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("q", 0.0, 0.0, 1.0),
                    ParamAxis("r", -30.0, -1.0, 1.0, ParamNotation.POW2),
                    ParamAxis("d1", -2.0, 10.0, 1.0, ParamNotation.POW2),
                    ParamAxis("d2", -2.0, 10.0, 1.0, ParamNotation.POW2),
                ),
                n_tuples=120,
                summary=(
                    "The orbit has eccentricity 1, and the root lies right of the flat point at 0. The closer the "
                    "root is to the flat point, the harder the test problems."
                ),
            ),
        )

    def check_param_tuple_validity(self, q: float, r: float, d1: float, d2: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = KeplersEquationParamConditions
        if not 0.0 <= q <= 1.0:
            return ParamTupleValidity.new_invalid(conditions.Q_IS_IN_RANGE)
        elif not (d1 > 0.0 and d2 > 0.0):
            return ParamTupleValidity.new_invalid(conditions.DISTANCES_ARE_POSITIVE)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"q": 0.5, "r": 1.0, "d1": 1.0, "d2": 4.0}, x=1.0, c=0.0, expected=0.0),
        FormulaTestCase.value(params={"q": 0.5, "r": 1.0, "d1": 1.0, "d2": 4.0}, x=1.25, c=0.25, expected=0.0),
        # F(pi) - F(0) = pi at every eccentricity
        FormulaTestCase.value(
            params={"q": 0.25, "r": 0.0, "d1": 1.0, "d2": 4.0}, x=math.pi, c=0.0, expected=math.pi, rtol=1e-15
        ),
        # F(pi/2) - F(0) = pi/2 - 3/4
        FormulaTestCase.value(
            params={"q": 0.25, "r": 0.0, "d1": 1.0, "d2": 4.0},
            x=0.5 * math.pi,
            c=0.0,
            expected=0.5 * math.pi - 0.75,
            rtol=1e-15,
        ),
        # the triple root: x - sin(x) is x^3/6 next to 0
        FormulaTestCase.value(
            params={"q": 0.0, "r": 0.0, "d1": 1.0, "d2": 1.0}, x=2.0**-30, c=0.0, expected=2.0**-90 / 6.0, rtol=1e-15
        ),
        FormulaTestCase.invalid(params={"q": -0.5, "r": 0.0, "d1": 1.0, "d2": 1.0}),
        FormulaTestCase.invalid(params={"q": 1.5, "r": 0.0, "d1": 1.0, "d2": 1.0}),
        FormulaTestCase.invalid(params={"q": 0.5, "r": 0.0, "d1": 0.0, "d2": 1.0}),  # the root on a bound
        FormulaTestCase.invalid(params={"q": 0.5, "r": 0.0, "d1": 1.0, "d2": 0.0}),
        FormulaTestCase.interval_bounds(params={"q": 0.5, "r": 1.0, "d1": 2.0, "d2": 4.0}, expected=(-1.0, 5.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class KeplersEquationPresentation(FormulaPresentation, formula=KeplersEquation):
    """This class declares what a reader sees of `KeplersEquation`."""

    param_presentations = (
        ParamPresentation("q", latex_symbol="q", meaning="The distance of the orbit's eccentricity from 1."),
        ParamPresentation("r", latex_symbol="r", meaning=r"The location of the root at $\c = 0$."),
        ParamPresentation("d1", latex_symbol="d_1", meaning="The distance from the root to the lower bound."),
        ParamPresentation("d2", latex_symbol="d_2", meaning="The distance from the root to the upper bound."),
    )
    definitions = ((r"\fn{F}(\x)", r"\x - (1 - \param{q}) \sin(\x)"),)
    expression = r"\fn{F}(\x - \c) - \fn{F}(\param{r})"
    interval = r"[\param{r} - \param{d1}, \param{r} + \param{d2}]"
    summary = (
        "Kepler's equation, which gives the position of a planet on its orbit at a given time, with 1 root. The "
        "closer the orbit's eccentricity to 1, the flatter the function gets at 0 and at every full turn."
    )
    notes = (
        r"Kepler's equation is usually written as $$E - e \sin(E) = M.$$ Here, $E$ is $\x$, an angle that gives the "
        r"planet's position; $e = 1 - \param{q}$ is the eccentricity; and $M = \fn{F}(\param{r})$ grows evenly with "
        r"time.",
        root_moves_by_c_note(r"\param{r}"),
        r"The parameter is the distance of the eccentricity from 1, because an eccentricity within about $10^{-16}$ of "
        r"1 rounds to 1. At $\param{q} = 0$, $\fn{F}$ has a triple root at 0.",
        offset_from_root_note(r"\param{r}"),
        r"$f$ is computed as $$\param{q} \Delta + (1 - \param{q}) \left(2 \left(\frac{\Delta}{2} - "
        r"\sin\left(\frac{\Delta}{2}\right)\right) + 4 \sin\left(\frac{\Delta}{2}\right) \sin\left(\frac{\param{r}}{2} "
        r"+ \frac{\Delta}{4}\right)^2\right),$$ whose terms have the same sign next to the root, so that they don't "
        r"cancel, also at the triple root.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
