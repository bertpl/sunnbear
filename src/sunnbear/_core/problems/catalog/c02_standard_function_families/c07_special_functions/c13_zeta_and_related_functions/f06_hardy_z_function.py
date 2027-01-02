"""This formula is the Hardy Z function minus a level, ``Z(t0 + x - c) - d``."""

from sunnbear._core.problems.catalog.presentation_notes import every_root_moves_by_c_note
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
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY
from sunnbear._core.utils.double_double import dd_add_float, two_sum
from sunnbear._core.utils.math_functions import hardy_z_minus_level

# From a `t0` of `_LOWEST_POSITIVE_T0` on, with a lower bound of at least `_LOWEST_A`, ``t0 + x`` stays above 50, where
# `hardy_z_minus_level` has an error of about 1e-16 next to a root.
#
# Below 50, the error of `hardy_z_minus_level`, about 1e-15, is about as large as the error of rounding ``t0 + x`` to a
# float64:
#
# - for ``t0 = 0``, an error of this size is no more than the rounding error of ``x`` itself;
# - for another ``t0``, ``x`` can be close to 0, where floats lie much closer together, so the error would cover many
#   floats of ``x`` around a root.
_LOWEST_POSITIVE_T0 = 60.0
_LOWEST_A = -5.0
# `hardy_z_minus_level` is verified up to this value.
_HIGHEST_ARGUMENT_OF_Z = 2.0**21


class HardyZFunctionParamConditions(ParamConditionsEnum):
    """`HardyZFunctionParamConditions` holds the conditions on the parameters of `HardyZFunction`."""

    T0_IS_0_OR_LARGE_INTEGER = (
        r"$\param{t0} = 0$, or $\param{t0}$ is a whole number of at least 60, because with $\param{t0}$ between 0 and "
        r"60, $t$ can lie below 50, where the rounding error of $Z$ is larger than its change over many neighboring "
        r"floats of $\x$ next to a root"
    )
    A_IS_NOT_TOO_LOW_AND_BELOW_B = (
        r"$-5 \le \param{a} < \param{b}$; the limit of $-5$ keeps $\param{t0} + \x$ above 50 for "
        r"$\param{t0} \ge 60$"
    )
    UPPER_BOUND_IS_IN_VERIFIED_RANGE = (
        r"$\param{t0} + \param{b} \le 2^{21}$, the range for which the computation of $Z$ is verified"
    )
    BOUNDS_HAVE_OPPOSITE_SIGNS = r"$f$ has opposite signs at both bounds, for $\c = 0$"


class HardyZFunction(Formula):
    """`HardyZFunction` is ``Z(t0 + x - c) - d`` on the interval ``[a, b]``.

    ``Z(t) = exp(i*theta(t))*zeta(1/2 + i*t)``, with ``theta`` the Riemann-Siegel theta function. It is real, and its
    roots are the ``t`` of the zeros of the Riemann zeta function on the critical line.

    ``Z`` swings around 0 in irregular waves, which get closer together as ``t`` grows. ``Z(t)`` is negative from
    ``t = 0`` up to its first root at ``t = 14.13``.

    The parameters are:

    - ``t0`` is the argument of ``Z`` at ``x = 0``, for ``c = 0``. It is 0 or a whole number from 60 on, and places the
      interval anywhere along ``Z``, while ``x`` itself starts near 0.
    - ``a`` and ``b`` are the bounds of the interval, ``a`` from -5 on, and ``t0 + b`` at most 2^21.
    - ``d`` is the level. At 0, the roots are those of ``Z``.

    ``x`` is not itself the argument of ``Z``, because validation would then reject an interval of width 1 near 7005,
    whose bounds are too large for its width.

    A tuple is valid only when f has opposite signs at the 2 bounds.

    ``c`` shifts x, so every root moves by ``c``.

    `hardy_z_minus_level` takes ``t0 + x - c`` as a double-double, because the sum rounds in float64: at ``t0 = 7005``,
    a float64 sum would be the same for thousands of floats of ``x``.

    References:
        - NIST Digital Library of Mathematical Functions, §25.10. https://dlmf.nist.gov/25.10
    """

    number = (2, 7, 13, 6)
    name = "Hardy Z function"
    stable_id = "mvutowjq"
    param_names = ("t0", "a", "b", "d")
    param_conditions = (HardyZFunctionParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, t0: float, a: float, b: float, d: float) -> float:
        """Evaluate ``Z(t0 + x - c) - d``, with the argument of ``Z`` summed as a double-double."""
        return hardy_z_minus_level(dd_add_float(two_sum(x, -c), t0), d)

    def interval_bounds(self, t0: float, a: float, b: float, d: float) -> tuple[float, float]:
        """Return the interval ``[a, b]``, which the parameters give."""
        return (a, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 5 recipes: 1 from ``t = 0``, 1 with a few roots, 2 next to a pair of roots, and 1 with many waves.

        - From ``t = 0``: ``b`` from 14.5 to 100 and ``d`` from -1 to 2. The interval holds the whole range below the
          first root.
        - One or a few roots: ``t0`` from 2^6 to 2^20, with ``b`` from 0.3 to 3.
        - The 2 recipes next to a pair of roots: at ``t0 = 7005``, ``Z`` has 2 roots at x = 0.0629 and x = 0.1006.
          ``Z`` reaches only 0.004 between them, and -7.6 right of them.
          - Where the interval starts next to the pair, its lower bound goes from 0.06 to 0.11. The values that do not
            lie between the 2 roots are not valid.
          - Where the interval ends next to the pair, its upper bound goes from 0.06 to 0.11. The values that do not lie
            between the 2 roots are valid only at a lower bound of -1, where ``Z`` is positive.
        - Many waves: ``t0`` from 2^6 to 2^20, with ``b`` from 4 to 2^20 and ``d`` from -3 to 3.
        """
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("t0", 0.0, 0.0, 1.0),
                    ParamAxis("a", 0.0, 0.0, 1.0),
                    ParamAxis("b", 14.5, 100.0, 1.5),
                    ParamAxis("d", -1.0, 2.0, 0.25),
                ),
                n_tuples=120,
                summary=(
                    "The interval holds the long first stretch, on which $Z$ stays below 0, and ends among the first "
                    "waves. Few of these waves reach a level further from 0 than the levels here."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("t0", 6.0, 20.0, 0.25, ParamNotation.POW2, ParamRounding.NEAREST_INTEGER),
                    ParamAxis("a", 0.0, 0.0, 1.0),
                    ParamAxis("b", 0.3, 3.0, 0.1),
                    ParamAxis("d", 0.0, 0.0, 1.0),
                ),
                n_tuples=200,
                summary=(
                    "The interval holds from 1 to 5 roots, at irregular distances, anywhere from the first waves to "
                    "very far out."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("t0", 7005.0, 7005.0, 1.0),
                    ParamAxis("a", 0.06, 0.11, 0.001),
                    ParamAxis("b", 0.15, 1.7, 0.05),
                    ParamAxis("d", 0.0, 0.0, 1.0),
                ),
                n_tuples=70,
                summary=(
                    "The interval starts between 2 roots that nearly coincide, where the function is almost 0, and a "
                    "high wave follows right of them."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("t0", 7005.0, 7005.0, 1.0),
                    ParamAxis("a", -1.0, 0.0, 0.05),
                    ParamAxis("b", 0.06, 0.11, 0.001),
                    ParamAxis("d", 0.0, 0.0, 1.0),
                ),
                n_tuples=70,
                summary=(
                    "The interval ends between 2 roots that nearly coincide, or right beside them, so the function is "
                    "almost 0 at that bound."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("t0", 6.0, 20.0, 0.25, ParamNotation.POW2, ParamRounding.NEAREST_INTEGER),
                    ParamAxis("a", 0.0, 0.0, 1.0),
                    ParamAxis("b", 2.0, 20.0, 0.25, ParamNotation.POW2),
                    ParamAxis("d", -3.0, 3.0, 0.25),
                ),
                n_tuples=330,
                summary=(
                    "The interval holds from a few waves to an extremely large number, and the level crosses only "
                    "those that are high enough. More waves are harder. Few waves reach a level further from 0 than "
                    "the levels here."
                ),
            ),
        )

    def check_param_tuple_validity(self, t0: float, a: float, b: float, d: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = HardyZFunctionParamConditions
        if not (t0 == 0.0 or (t0 >= _LOWEST_POSITIVE_T0 and t0 % 1.0 == 0.0)):
            return ParamTupleValidity.new_invalid(conditions.T0_IS_0_OR_LARGE_INTEGER)
        elif not _LOWEST_A <= a < b:
            return ParamTupleValidity.new_invalid(conditions.A_IS_NOT_TOO_LOW_AND_BELOW_B)
        elif not t0 + b <= _HIGHEST_ARGUMENT_OF_Z:
            return ParamTupleValidity.new_invalid(conditions.UPPER_BOUND_IS_IN_VERIFIED_RANGE)
        elif not self._has_opposite_signs_at_bounds(t0, a, b, d):
            return ParamTupleValidity.new_invalid(conditions.BOUNDS_HAVE_OPPOSITE_SIGNS)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        # Z is 0 at its first root, and Z(0) is zeta(1/2)
        FormulaTestCase.value(
            params={"t0": 0.0, "a": 0.0, "b": 16.0, "d": 0.0}, x=14.134725141734695, c=0.0, expected=0.0, atol=1e-14
        ),
        FormulaTestCase.value(
            params={"t0": 0.0, "a": 0.0, "b": 16.0, "d": 0.0}, x=0.0, c=0.0, expected=-1.4603545088095868, rtol=1e-14
        ),
        # Z is even, and c shifts x
        FormulaTestCase.value(
            params={"t0": 0.0, "a": 0.0, "b": 16.0, "d": 0.5}, x=15.0, c=1.0, expected=-0.6056262677798826, rtol=1e-14
        ),
        FormulaTestCase.value(
            params={"t0": 0.0, "a": 0.0, "b": 16.0, "d": 0.5}, x=0.0, c=14.0, expected=-0.6056262677798826, rtol=1e-14
        ),
        # Z(1000) = 0.9977946375...
        FormulaTestCase.value(
            params={"t0": 999.0, "a": 0.0, "b": 2.0, "d": -0.25}, x=1.0, c=0.0, expected=1.2477946375215867, rtol=1e-14
        ),
        FormulaTestCase.invalid(params={"t0": 0.0, "a": 0.0, "b": 14.0, "d": 0.0}),  # no root inside the interval
        FormulaTestCase.invalid(params={"t0": 0.0, "a": 0.0, "b": 22.0, "d": 0.0}),  # 2 roots inside the interval
        FormulaTestCase.invalid(params={"t0": 20.0, "a": 0.0, "b": 2.0, "d": 0.0}),  # t0 between 0 and 60
        FormulaTestCase.invalid(params={"t0": 100.5, "a": 0.0, "b": 2.0, "d": 0.0}),  # t0 that is not whole
        FormulaTestCase.invalid(params={"t0": 100.0, "a": 2.0, "b": 0.0, "d": 0.0}),  # bounds in the wrong order
        FormulaTestCase.invalid(params={"t0": 100.0, "a": -6.0, "b": 2.0, "d": 0.0}),  # lower bound below -5
        FormulaTestCase.invalid(params={"t0": 2.0**21, "a": 0.0, "b": 1.0, "d": 0.0}),  # an argument of Z above 2^21
        FormulaTestCase.interval_bounds(params={"t0": 100.0, "a": 0.0, "b": 2.0, "d": 0.0}, expected=(0.0, 2.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class HardyZFunctionPresentation(FormulaPresentation, formula=HardyZFunction):
    """This class declares what a reader sees of `HardyZFunction`."""

    param_presentations = (
        ParamPresentation(
            "t0",
            latex_symbol="t_0",
            meaning=(
                r"The point of $Z$ that lies at $\x = \c$. It places the interval anywhere along the function, while "
                r"$\x$ itself starts near 0."
            ),
        ),
        ParamPresentation(
            "a",
            latex_symbol="a",
            meaning=r"The lower bound of the interval. For $\param{t0} = 7005$, it can lie between 2 neighboring roots "
            r"of $Z$, at $\x = 0.0629$ and $\x = 0.1006$.",
        ),
        ParamPresentation(
            "b",
            latex_symbol="b",
            meaning=r"The upper bound of the interval. For $\param{t0} = 7005$, it too can lie between the roots at "
            r"$\x = 0.0629$ and $\x = 0.1006$.",
        ),
        ParamPresentation("d", latex_symbol="d", meaning="The level. At 0, the roots are those of $Z$ itself."),
    )
    expression = r"Z(\param{t0} + \x - \c) - \param{d}"
    interval = r"[\param{a}, \param{b}]"
    summary = (
        "The Hardy Z function minus a level. The Z function swings around 0 in irregular waves, whose heights and "
        "distances vary, and some neighboring roots lie extremely close together. The interval holds from 1 to an "
        "extremely large number of roots."
    )
    notes = (
        r"$Z(t) = e^{i \theta(t)} \zeta\left(\frac{1}{2} + i t\right)$, where $\zeta$ is the Riemann zeta function, "
        r"and $\theta$ is the Riemann-Siegel theta function, which makes $Z$ real. The roots of $Z$ are the zeros of "
        r"$\zeta$ on the critical line. The first one lies at $t = 14.1347$.",
        every_root_moves_by_c_note(),
        r"Near $t = 7005$, 2 roots of $Z$ lie only 0.04 apart, and $Z$ reaches only 0.004 between them.",
        r"$Z$ is a sum of cosines, and next to a root they nearly cancel. From $t = 50$ on, the formula therefore "
        r"computes them with about twice the digits of a float where $|f| < 0.001$. It also sums "
        r"$\param{t0} + \x - \c$ with twice the digits, so that $f$ differs between neighboring floats of $\x$.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
