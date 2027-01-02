"""This formula is Tricomi's function U, minus its value at a root: ``U(alpha, beta, u) - U(alpha, beta, r)``."""

import math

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
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ScalesX
from sunnbear._core.utils.double_double import DoubleDouble, dd_sub, two_product
from sunnbear._core.utils.math_functions import LOWEST_ABS_VALUE_AWAY_FROM_ROOTS, dd_tricomi_u

# `dd_tricomi_u` is verified for ``abs(alpha)`` up to `_HIGHEST_ABS_ALPHA` and ``beta`` up to `_HIGHEST_BETA`.
_HIGHEST_ABS_ALPHA = 30.0
_HIGHEST_BETA = 10.0


class TricomiFunctionUParamConditions(ParamConditionsEnum):
    """`TricomiFunctionUParamConditions` holds the conditions on the parameters of `TricomiFunctionU`."""

    ALPHA_AND_BETA_ARE_IN_VERIFIED_RANGE = (
        r"$|\param{alpha}| \le 30$ and $\param{beta} \le 10$, the range on which the computation of $U$ is verified; "
        r"from $|\param{alpha}|$ of about 40 on, it loses digits"
    )
    FUNCTION_IS_NO_POLYNOMIAL = (
        r"$\param{alpha}$ is not 0 or a negative integer, where $U$ is a polynomial, which has no singularity at 0"
    )
    BETA_IS_AT_LEAST_1 = (
        r"$\param{beta} \ge 1$, because a lower $\param{beta}$ adds no new functions: "
        r"$U(\param{alpha}, \param{beta}, \x) = \x^{1 - \param{beta}} U(\param{alpha} - \param{beta} + 1, "
        r"2 - \param{beta}, \x)$ is a power of $\x$ times a $U$ whose second parameter is above 1"
    )
    ROOT_IS_INSIDE_AND_SINGULARITY_OUTSIDE_INTERVAL = (
        r"$0 < \param{a} < \param{r} < \param{b}$, so that the interval holds the root and not the singularity"
    )
    VALUES_AT_BOUNDS_ARE_WITHIN_LIMIT = (
        r"$|f| \le 10^{150}$ at both bounds, for $\c = 0$, so that $f$ stays far from overflow"
    )
    FUNCTION_IS_NONZERO_ON_BOTH_SIDES_OF_ROOT = (
        r"$|f| \ge 2^{-1000}$ at the upper bound, for $\c = 0$, so that $f$ stays nonzero on both sides of the root"
    )
    BOUNDS_HAVE_OPPOSITE_SIGNS = r"$f$ has opposite signs at both bounds, for $\c = 0$"


class TricomiFunctionU(Formula):
    """`TricomiFunctionU` is ``U(alpha, beta, u) - U(alpha, beta, r)`` on ``[a, b]``, with ``u = x*exp(-c)``.

    ``U`` is Tricomi's confluent hypergeometric function: the solution of Kummer's equation
    ``x*y'' + (beta - x)*y' - alpha*y = 0`` that behaves as ``x^(-alpha)`` for a large x. It has a singularity at 0.

    - ``alpha`` is the 1st parameter, from -30 to 30, which the literature calls ``a``:

      - for ``alpha > 0``, the function falls everywhere, from plus infinity at 0 to a tail that falls slowly, as
        ``x^(-alpha)``;
      - for ``alpha < 0``, the function grows for a large x; if ``alpha < -1``, it has waves before that.

      The values ``alpha = 0, -1, -2, ...`` are not valid: the function is a polynomial there, which has no singularity
      at 0.
    - ``beta`` is the 2nd parameter, from 1 to 10, which the literature calls ``b``. The higher it is, the steeper the
      singularity: a logarithm for ``beta = 1``, and the power ``x^(1 - beta)`` for ``beta > 1``.

      A ``beta`` below 1 is not valid, because it adds no new functions:
      ``U(alpha, beta, x) = x^(1 - beta)*U(alpha - beta + 1, 2 - beta, x)`` is a power of x times a ``U`` whose 2nd
      parameter is above 1.
    - ``r`` is a root at ``c = 0``, so the level is the value of ``U`` there.
    - ``a`` is the lower bound of the interval, and so its distance from the singularity.
    - ``b`` is the upper bound of the interval.

    A tuple is valid only when the function has opposite signs at both bounds, and is at most
    `HIGHEST_ABS_FUNCTION_VALUE` in size there. At the upper bound, its size must also be at least
    `LOWEST_ABS_VALUE_AWAY_FROM_ROOTS`, because f approaches minus the level for a large x and ``alpha > 0``.

    ``c`` scales x, so that the singularity at 0 never moves into the interval, and a root at ``x0`` moves to
    ``x0*exp(c)``.

    The formula computes both values of ``U`` as double-doubles and subtracts them as such, because they nearly cancel
    next to a root.

    References:
        - NIST Digital Library of Mathematical Functions, §13.2 for the definition, the behavior next to 0 and at a
          large argument, and the relation for a ``beta`` below 1. https://dlmf.nist.gov/13.2
    """

    number = (2, 7, 8, 2)
    name = "Tricomi function U"
    stable_id = "pjqo2jyx"
    param_names = ("alpha", "beta", "r", "a", "b")
    param_conditions = (TricomiFunctionUParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, alpha: float, beta: float, r: float, a: float, b: float) -> float:
        """Evaluate ``U(alpha, beta, x*exp(-c)) - U(alpha, beta, r)``."""
        dd_alpha, dd_beta = DoubleDouble(alpha, 0.0), DoubleDouble(beta, 0.0)
        value = dd_tricomi_u(dd_alpha, dd_beta, two_product(x, math.exp(-c)))
        level = dd_tricomi_u(dd_alpha, dd_beta, DoubleDouble(r, 0.0))
        return dd_sub(value, level).hi

    def interval_bounds(self, alpha: float, beta: float, r: float, a: float, b: float) -> tuple[float, float]:
        """Return the interval ``[a, b]``."""
        return (a, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 3 recipes: roots on waves, roots next to the singularity, and roots on the tail.

        In all of them, ``beta`` runs from 1 to 10.

        - On waves: ``alpha`` from -30 to 0, with ``r`` from 2^-6 to 2^6, ``a`` from 2^-40 to 2^-6, and ``b`` from 2^5
          to 2^30.
        - Next to the singularity: ``alpha`` from 1/4 to 30, with ``r`` from 2^-20 to 2^-2, ``a`` from 2^-40 to 2^-3,
          and ``b`` from 1 to 2^40.
        - On the tail: ``alpha`` from 1/4 to 30, with ``r`` from 1 to 2^20, ``a`` from 2^-30 to 1/2, and ``b`` from 2^10
          to 2^40.
        """
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("alpha", -30.0, 0.0, 0.1),
                    ParamAxis("beta", 1.0, 10.0, 0.25),
                    ParamAxis("r", -6.0, 6.0, 0.25, ParamNotation.POW2),
                    ParamAxis("a", -40.0, -6.0, 0.5, ParamNotation.POW2),
                    ParamAxis("b", 5.0, 30.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=250,
                summary=(
                    "The roots, in general on waves, lie between the singularity at 0 and the growth at a large x. A "
                    "steeper singularity and a wider interval make the test problems harder, but an extremely wide "
                    "interval can make them easier again. With more waves, the difficulty levels off."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("alpha", 0.25, 30.0, 0.25),
                    ParamAxis("beta", 1.0, 10.0, 0.25),
                    ParamAxis("r", -20.0, -2.0, 0.5, ParamNotation.POW2),
                    ParamAxis("a", -40.0, -3.0, 0.5, ParamNotation.POW2),
                    ParamAxis("b", 0.0, 40.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=150,
                summary=(
                    "The function always falls, and the root lies close to the singularity at 0. In some test "
                    "problems, the interval reaches extremely far into the tail. The faster the tail falls, the harder "
                    "the test problems, until the difficulty levels off."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("alpha", 0.25, 30.0, 0.25),
                    ParamAxis("beta", 1.0, 10.0, 0.25),
                    ParamAxis("r", 0.0, 20.0, 0.5, ParamNotation.POW2),
                    ParamAxis("a", -30.0, -1.0, 0.5, ParamNotation.POW2),
                    ParamAxis("b", 10.0, 40.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=150,
                summary=(
                    "The function always falls, and the root lies on its slowly falling tail, in some test problems "
                    "extremely far out. The wider the interval, the harder the test problems, but a root further out "
                    "is easier to find. The difficulty levels off as the tail falls faster."
                ),
            ),
        )

    def check_param_tuple_validity(self, alpha: float, beta: float, r: float, a: float, b: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = TricomiFunctionUParamConditions
        if not (abs(alpha) <= _HIGHEST_ABS_ALPHA and beta <= _HIGHEST_BETA):
            return ParamTupleValidity.new_invalid(conditions.ALPHA_AND_BETA_ARE_IN_VERIFIED_RANGE)
        elif alpha <= 0.0 and alpha == math.floor(alpha):
            return ParamTupleValidity.new_invalid(conditions.FUNCTION_IS_NO_POLYNOMIAL)
        elif not beta >= 1.0:
            return ParamTupleValidity.new_invalid(conditions.BETA_IS_AT_LEAST_1)
        elif not 0.0 < a < r < b:
            return ParamTupleValidity.new_invalid(conditions.ROOT_IS_INSIDE_AND_SINGULARITY_OUTSIDE_INTERVAL)

        if not self._has_values_within_limit_at_bounds(alpha, beta, r, a, b):
            return ParamTupleValidity.new_invalid(conditions.VALUES_AT_BOUNDS_ARE_WITHIN_LIMIT)
        elif not abs(self.parametrized_fun(b, 0.0, alpha, beta, r, a, b)) >= LOWEST_ABS_VALUE_AWAY_FROM_ROOTS:
            return ParamTupleValidity.new_invalid(conditions.FUNCTION_IS_NONZERO_ON_BOTH_SIDES_OF_ROOT)
        elif not self._has_opposite_signs_at_bounds(alpha, beta, r, a, b):
            return ParamTupleValidity.new_invalid(conditions.BOUNDS_HAVE_OPPOSITE_SIGNS)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(
            params={"alpha": 1.5, "beta": 4.25, "r": 2.0, "a": 0.25, "b": 64.0}, x=2.0, c=0.0, expected=0.0
        ),
        # U(alpha, alpha + 1, x) = x^(-alpha)
        FormulaTestCase.value(
            params={"alpha": 2.0, "beta": 3.0, "r": 1.0, "a": 0.25, "b": 64.0}, x=0.5, c=0.0, expected=3.0, rtol=1e-14
        ),
        # c = log(2) scales x by 1/2
        FormulaTestCase.value(
            params={"alpha": 2.0, "beta": 3.0, "r": 1.0, "a": 0.25, "b": 64.0},
            x=4.0,
            c=math.log(2.0),
            expected=-0.75,
            rtol=1e-14,
        ),
        # U(1, 3/2, t^2) = sqrt(pi)*exp(t^2)*erfc(t)/t
        FormulaTestCase.value(
            params={"alpha": 1.0, "beta": 1.5, "r": 1.0, "a": 0.125, "b": 64.0},
            x=4.0,
            c=0.0,
            expected=math.sqrt(math.pi) * (0.5 * math.exp(4.0) * math.erfc(2.0) - math.e * math.erfc(1.0)),
            rtol=1e-14,
        ),
        # U(-1/2, 3/2, x) = (x - 1/2)/sqrt(x)
        FormulaTestCase.value(
            params={"alpha": -0.5, "beta": 1.5, "r": 0.5, "a": 0.125, "b": 64.0},
            x=8.0,
            c=math.log(2.0),
            expected=1.75,
            rtol=1e-14,
        ),
        FormulaTestCase.invalid(params={"alpha": -30.5, "beta": 1.0, "r": 0.5, "a": 0.125, "b": 200.0}),
        FormulaTestCase.invalid(params={"alpha": 30.5, "beta": 1.0, "r": 0.5, "a": 0.125, "b": 64.0}),
        FormulaTestCase.invalid(params={"alpha": -1.0, "beta": 1.0, "r": 0.5, "a": 0.125, "b": 64.0}),  # x - 1
        FormulaTestCase.invalid(params={"alpha": 2.0, "beta": 0.5, "r": 0.5, "a": 0.125, "b": 64.0}),
        FormulaTestCase.invalid(params={"alpha": 2.0, "beta": 10.5, "r": 0.5, "a": 0.125, "b": 64.0}),
        FormulaTestCase.invalid(params={"alpha": 2.0, "beta": 3.0, "r": 0.5, "a": 0.0, "b": 64.0}),
        FormulaTestCase.invalid(params={"alpha": 2.0, "beta": 3.0, "r": 0.5, "a": 0.5, "b": 64.0}),
        FormulaTestCase.invalid(params={"alpha": 2.0, "beta": 3.0, "r": 64.0, "a": 0.125, "b": 64.0}),
        # |f| is above 10^150 at the upper bound, where U grows as x^29.5
        FormulaTestCase.invalid(params={"alpha": -29.5, "beta": 1.0, "r": 0.5, "a": 0.125, "b": 2.0**20}),
        # |f| is below 2^-1000 at the upper bound, where f is about -U(r) = -r^-30
        FormulaTestCase.invalid(params={"alpha": 30.0, "beta": 1.0, "r": 2.0**34, "a": 0.125, "b": 2.0**40}),
        # U falls and rises again, and equals U(r) a 2nd time inside the interval, so f has the same sign at both
        # bounds
        FormulaTestCase.invalid(params={"alpha": -1.5, "beta": 1.0, "r": 0.5, "a": 0.25, "b": 8.0}),
        FormulaTestCase.interval_bounds(
            params={"alpha": 2.0, "beta": 3.0, "r": 0.5, "a": 0.125, "b": 64.0}, expected=(0.125, 64.0)
        ),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class TricomiFunctionUPresentation(FormulaPresentation, formula=TricomiFunctionU):
    """This class declares what a reader sees of `TricomiFunctionU`."""

    param_presentations = (
        ParamPresentation(
            "alpha",
            latex_symbol=r"\alpha",
            meaning=(
                "The first parameter of $U$, which the literature calls $a$. If it is positive, the function always "
                "falls. If it is negative, the function has waves, more for a lower value, and then grows."
            ),
        ),
        ParamPresentation(
            "beta",
            latex_symbol=r"\beta",
            meaning=(
                "The second parameter of $U$, which the literature calls $b$. The higher it is, the steeper the "
                "singularity at 0."
            ),
        ),
        ParamPresentation(
            "r",
            latex_symbol="r",
            meaning=r"The location of a root at $\c = 0$. The level is the value of $U$ there.",
        ),
        ParamPresentation(
            "a",
            latex_symbol="a",
            meaning="The lower bound of the interval, which is also its distance from the singularity at 0.",
        ),
        ParamPresentation("b", latex_symbol="b", meaning="The upper bound of the interval."),
    )
    definitions = ((r"\tmp{u}", r"\x e^{-\c}"),)
    expression = r"U(\param{alpha}, \param{beta}, \tmp{u}) - U(\param{alpha}, \param{beta}, \param{r})"
    interval = r"[\param{a}, \param{b}]"
    summary = (
        "Tricomi's confluent hypergeometric function minus its value at a root, on an interval that starts next to the "
        r"function's singularity at 0. For a positive $\param{alpha}$, the function always falls, but only slowly at a "
        r"large $\x$. For a negative $\param{alpha}$, it in general has waves, and then grows like a power."
    )
    notes = (
        r"$U$ is Tricomi's confluent hypergeometric function: the solution of Kummer's equation $$\x y'' + "
        r"(\param{beta} - \x) y' - \param{alpha} y = 0$$ that behaves as $\x^{-\param{alpha}}$ for a large $\x$.",
        r"Next to 0, $U$ goes to plus or minus infinity: like a logarithm for $\param{beta} = 1$, and like "
        r"$\x^{1 - \param{beta}}$ for $\param{beta} > 1$.",
        r"$\c$ stretches the curve along the x-axis, so every root is multiplied by $e^{\c}$. Each root stays the same "
        r"point of the curve for every $\c$. A shift could move the singularity at 0 into the interval.",
        r"Both values of $U$ are computed, and subtracted, with more correct digits than a float holds, so that $f$ is "
        "not 0 on a band around a root.",
    )
    effect_of_c = ScalesX()
