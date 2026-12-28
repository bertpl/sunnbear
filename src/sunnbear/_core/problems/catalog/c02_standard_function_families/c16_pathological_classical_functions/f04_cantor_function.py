"""This formula is the Cantor function after ``n`` steps of its construction, minus a level that no plateau takes."""

import math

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


class CantorFunctionParamConditions(ParamConditionsEnum):
    """`CantorFunctionParamConditions` holds the conditions on the parameters of `CantorFunction`."""

    N_IS_POSITIVE_INTEGER = r"$\param{n}$ is an integer of at least 1"
    Y0_IS_0_OR_VALUE_OF_A_PLATEAU = (
        r"$\param{y0} \ge 0$ and $2^{\param{n}} \param{y0}$ is an integer, so that $\param{y0}$ is 0 or the "
        "value of a plateau"
    )
    D_IS_POSITIVE_AND_LEVEL_IS_AT_MOST_ONE_HALF = r"$\param{d} > 0$ and $\param{y0} + \param{d} \le \frac{1}{2}$"
    LEVEL_IS_NOT_VALUE_OF_A_PLATEAU = (
        r"$2^{\param{n}} \param{d}$ is not an integer, so that the level $\param{y0} + \param{d}$ is not the "
        "value of a plateau"
    )


class CantorFunction(Formula):
    """`CantorFunction` is ``C_n(x - c) - y0 - d`` on ``[0, 1]``, with ``C_n`` the Cantor function after ``n`` steps.

    Each step of the construction removes the open middle third of each interval that the steps before it left.
    ``C_n`` is constant on each middle third removed in the first ``n`` steps, a plateau, and linear on each of the
    ``2^n`` intervals left, where it rises by ``2^-n`` over a width of ``3^-n``.

    ``C_0`` is the identity; as ``n`` grows, ``C_n`` tends to the Cantor function, which is continuous and increasing,
    with a derivative of 0 almost everywhere. The values of the plateaus of ``C_n`` are the fractions ``k/2^m`` inside
    ``(0, 1)`` with ``1 <= m <= n``; ``C_n(1/2) = 1/2`` and, for a large ``n``, ``C_n(1/4)`` is close to 1/3.

    ``C_n`` maps ``[0, 1]`` onto ``[0, 1]``, so f rises from ``-y0 - d`` to ``1 - y0 - d`` on the interval. Beyond it,
    ``C_n(u + 1) = C_n(u) + 1``, so f stays increasing when ``c`` shifts it.

    - ``n`` is an integer of at least 1, the number of steps; ``n = 0``, the identity, is left out.
    - ``y0`` is 0 or the value of a plateau, and ``d > 0`` is the level's distance above it, so that a level next to a
      plateau is written as that plateau's value plus a short distance. ``C_n(1 - u) = 1 - C_n(u)``, so a level and 1
      minus it give mirror images of each other, and ``y0 + d`` is at most 1/2.
    - ``y0 + d`` is not the value of a plateau. Since ``2^n*y0`` is an integer, ``y0 + d`` is a plateau's value
      exactly when ``2^n*d`` is an integer, a check that float64 makes exactly.

    ``c`` shifts x by ``c`` itself.

    The formula has no tiny linear term. At a level that is the value of a plateau, f would be 0 on the whole plateau,
    and the term would pick 1 x-value of the plateau as the root, a choice that would decide how hard the test problem
    is; the formula takes no such level.

    At every other level, f crosses 0 on a linear piece, with a slope of ``(3/2)^n``. ``y0`` is subtracted before
    ``d``, so f is exactly ``-d`` on the plateau of value ``y0``.
    """

    number = (2, 16, 4)
    name = "Cantor function"
    stable_id = "l08f9pik"
    param_names = ("n", "y0", "d")
    param_conditions = (CantorFunctionParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, n: float, y0: float, d: float) -> float:
        """Evaluate ``C_n(x - c) - y0 - d``, ternary digit by ternary digit of the fractional part of ``x - c``."""
        u = x - c
        whole = float(math.floor(u))
        t = u - whole
        if t == 1.0:
            # u lies at most 2^-54 below an integer, where u - whole rounds to 1; C_n is continuous there
            whole += 1.0
            t = 0.0
        scale = 0.5
        n_steps = int(n)
        step = 0
        # --- leading ternary digits 0 -----------
        # below 2^-8 the leading ternary digits are 0, and multiplying by 3 adds only a relative rounding error
        while step < n_steps and 0.0 < t < 2.0**-8:
            t *= 3.0
            scale *= 0.5
            step += 1
        if step == n_steps or t == 0.0:
            return whole + 2.0 * scale * t - y0 - d
        else:
            # --- the other digits, in int64 -----
            # from 2^-8 on, t is m/2^61 with an integer m below 2^61, and 3*m fits in int64, so every digit is exact
            m = int(t * 2.0**61)
            total = 0.0
            while step < n_steps:
                m3 = 3 * m
                digit = m3 >> 61
                m = m3 - (digit << 61)
                if digit == 1:
                    return whole + total + scale - y0 - d  # u lies on a plateau
                elif digit == 2:
                    total += scale
                scale *= 0.5
                step += 1
            return whole + total + 2.0 * scale * (m / 2.0**61) - y0 - d

    def interval_bounds(self, n: float, y0: float, d: float) -> tuple[float, float]:
        """Return the interval ``[0, 1]``."""
        return (0.0, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 4 recipes: 2 sweeps of ``d`` at ``n = 25``, and a subset of ``n`` and ``d`` at each sweep's ``y0``.

        - The sweeps of ``d`` fix ``n = 25``, the Cantor function as far as bisection's 40 halvings of the interval
          resolve it: the pieces left after 25 steps, ``3^-25`` wide (about ``2^-39.6``), are the narrowest pieces of
          any step that are still wider than what those halvings resolve.

          - At ``y0 = 0``: from 10^-6 to 10^-0.4, the largest value of the grid below 1/2, in steps of 0.05 in log10.
            At the smallest levels, up to about 10^-5.7, the root lies so close to the lower bound that calibration
            finds too narrow a c-range, so a start below 10^-6 would add no valid test problem.
          - At ``y0 = 1/4``: levels ever closer to the plateau of value 1/4, from 10^-2 to 10^-10 in steps of 0.2 in
            log10; f rises steeply from the plateau, so f is close to a step next to the root.

            - The other plateaus give about the same evaluation counts, so the recipe uses only the plateau of value
              1/4.
            - The core solver configs' evaluation counts rise ever more slowly toward a small ``d``, so the sweep ends
              at 10^-10.

        - The subsets: 500 pairs at ``y0 = 0`` and 200 at ``y0 = 1/4``, each of ``n`` from 1 to 25 and ``d`` on the grid
          of its sweep, so that the subsets hold every number of steps at every level. After 1 step, 1/4 is not the
          value of a plateau, so `check_param_tuple_validity` drops the subset's pairs at ``y0 = 1/4`` and ``n = 1``.
        """
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("n", 25.0, 25.0, 1.0),
                    ParamAxis("y0", 0.0, 0.0, 1.0),
                    ParamAxis("d", -6.0, -0.4, 0.05, ParamNotation.POW10),
                ),
                summary=(
                    "The Cantor function, with the root from very near the lower bound to far from it. Roots even "
                    r"nearer to the bound are left out, because they would give $\c$ too narrow a range."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("n", 25.0, 25.0, 1.0),
                    ParamAxis("y0", 0.25, 0.25, 1.0),
                    ParamAxis("d", -10.0, -2.0, 0.2, ParamNotation.POW10),
                ),
                summary=(
                    "The level approaches a plateau of the Cantor function, until the function is almost a step at its "
                    "root. The closer the level, the harder the test problems."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("n", 1.0, 25.0, 1.0),
                    ParamAxis("y0", 0.0, 0.0, 1.0),
                    ParamAxis("d", -6.0, -0.4, 0.05, ParamNotation.POW10),
                ),
                n_tuples=500,
                summary=(
                    "From a function with a single plateau to the full Cantor function. More steps of the construction "
                    "make the test problems harder."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("n", 1.0, 25.0, 1.0),
                    ParamAxis("y0", 0.25, 0.25, 1.0),
                    ParamAxis("d", -10.0, -2.0, 0.25, ParamNotation.POW10),
                ),
                n_tuples=200,
                summary=(
                    "From a function with only a few plateaus to the full Cantor function, at a level close to a "
                    "plateau. The closer the level, the harder the test problems."
                ),
            ),
        )

    def check_param_tuple_validity(self, n: float, y0: float, d: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = CantorFunctionParamConditions
        if not (n >= 1.0 and n == math.floor(n)):
            return ParamTupleValidity.new_invalid(conditions.N_IS_POSITIVE_INTEGER)

        # 2^n*y0 and 2^n*d are exact, and so is 0.5 - y0 once y0 is a plateau's value or 0
        plateau_denominator = 2.0**n
        if not (y0 >= 0.0 and y0 * plateau_denominator == math.floor(y0 * plateau_denominator)):
            return ParamTupleValidity.new_invalid(conditions.Y0_IS_0_OR_VALUE_OF_A_PLATEAU)
        elif not 0.0 < d <= 0.5 - y0:
            return ParamTupleValidity.new_invalid(conditions.D_IS_POSITIVE_AND_LEVEL_IS_AT_MOST_ONE_HALF)
        elif d * plateau_denominator == math.floor(d * plateau_denominator):
            return ParamTupleValidity.new_invalid(conditions.LEVEL_IS_NOT_VALUE_OF_A_PLATEAU)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"n": 1.0, "y0": 0.0, "d": 0.3}, x=0.25, c=0.0, expected=0.375 - 0.3),
        FormulaTestCase.value(params={"n": 2.0, "y0": 0.0, "d": 0.3}, x=0.9, c=0.0, expected=0.775 - 0.3),
        FormulaTestCase.value(params={"n": 25.0, "y0": 0.0, "d": 0.3}, x=0.5, c=0.0, expected=0.5 - 0.3),  # C(1/2)
        # C_25(1/4) is 1/3 minus 4^-12/3, the 12 pairs of ternary digits 02, plus the linear piece's 0.75*2^-25
        FormulaTestCase.value(
            params={"n": 25.0, "y0": 0.0, "d": 0.3},
            x=0.25,
            c=0.0,
            expected=(1.0 - 4.0**-12) / 3.0 + 0.75 * 2.0**-25 - 0.3,
        ),
        FormulaTestCase.value(params={"n": 25.0, "y0": 0.25, "d": 1e-3}, x=0.15, c=0.0, expected=-1e-3),  # a plateau
        FormulaTestCase.value(params={"n": 1.0, "y0": 0.0, "d": 0.3}, x=2.0**-20, c=0.0, expected=1.5 * 2.0**-20 - 0.3),
        FormulaTestCase.value(params={"n": 25.0, "y0": 0.0, "d": 0.3}, x=1.0, c=0.0, expected=0.7),
        FormulaTestCase.value(params={"n": 25.0, "y0": 0.0, "d": 0.3}, x=0.75, c=0.25, expected=0.2),  # c moves it
        # u = -2^-60 lies just below the integer 0, where u - floor(u) rounds to 1
        FormulaTestCase.value(params={"n": 25.0, "y0": 0.0, "d": 0.3}, x=0.0, c=2.0**-60, expected=-0.3, atol=1e-12),
        # the level 3/8 is no plateau's value of C_2, whose plateaus have the values 1/4, 1/2 and 3/4
        FormulaTestCase.value(params={"n": 2.0, "y0": 0.25, "d": 0.125}, x=0.5, c=0.0, expected=0.125),
        FormulaTestCase.invalid(params={"n": 0.0, "y0": 0.0, "d": 0.3}),
        FormulaTestCase.invalid(params={"n": 1.5, "y0": 0.0, "d": 0.3}),
        FormulaTestCase.invalid(params={"n": 25.0, "y0": 0.3, "d": 0.01}),  # y0 is no plateau's value
        FormulaTestCase.invalid(params={"n": 2.0, "y0": 0.125, "d": 0.01}),  # the plateau of value 1/8 needs n >= 3
        FormulaTestCase.invalid(params={"n": 25.0, "y0": 0.0, "d": 0.0}),
        FormulaTestCase.invalid(params={"n": 25.0, "y0": 0.25, "d": 0.3}),  # y0 + d > 1/2
        FormulaTestCase.invalid(params={"n": 3.0, "y0": 0.25, "d": 0.125}),  # 3/8 is a plateau's value at n = 3
        FormulaTestCase.interval_bounds(params={"n": 25.0, "y0": 0.0, "d": 0.3}, expected=(0.0, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class CantorFunctionPresentation(FormulaPresentation, formula=CantorFunction):
    """This class declares what a reader sees of `CantorFunction`."""

    param_presentations = (
        ParamPresentation("n", latex_symbol="n", meaning="The number of steps of the construction."),
        ParamPresentation(
            "y0",
            latex_symbol="y_0",
            meaning="The reference value of the level: 0, or the value of a plateau.",
        ),
        ParamPresentation("d", latex_symbol="d", meaning=r"The level's distance above $\param{y0}$."),
    )
    definitions = (
        (r"\tmp{u}", r"\x - \c"),
        (r"\tmp{t}_k", r"\lfloor 3^k \tmp{u} \rfloor - 3 \lfloor 3^{k - 1} \tmp{u} \rfloor"),
        (r"\tmp{N}", r"\min(\{k \le \param{n} : \tmp{t}_k = 1\} \cup \{\param{n} + 1\})"),
    )
    expression = (
        r"\lfloor \tmp{u} \rfloor + \sum_{k=1}^{\tmp{N} - 1} \frac{\tmp{t}_k}{2^{k + 1}} + "
        r"\begin{cases} "
        r"2^{-\tmp{N}} & \text{if } \tmp{N} \le \param{n} \\ "
        r"2^{-\param{n}} (3^{\param{n}} \tmp{u} - \lfloor 3^{\param{n}} \tmp{u} \rfloor) & \text{otherwise} "
        r"\end{cases} - \param{y0} - \param{d}"
    )
    interval = "[0, 1]"
    summary = (
        r"The Cantor function after $\param{n}$ steps of its construction, minus a level: increasing, constant "
        "on each middle third removed in those steps and linear between them, with 1 root on a linear piece."
    )
    notes = (
        (
            "The formula takes no level that is the value of a plateau: $f$ is then 0 on the whole plateau, and a "
            "tiny linear term would have to pick an x-value of the plateau as the root, a choice that would decide "
            r"how hard the test problem is. $\param{y0}$ is 0 or the value of a plateau, and the level "
            r"$\param{y0} + \param{d}$ lies $\param{d}$ above it."
        ),
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
