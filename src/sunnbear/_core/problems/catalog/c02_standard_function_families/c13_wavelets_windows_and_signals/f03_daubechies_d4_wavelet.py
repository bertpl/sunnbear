"""This formula is the Daubechies D4 wavelet minus a level, ``psi(x - c) - d``."""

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
from sunnbear._core.utils.math_functions import daubechies_d4_wavelet

from .helpers import SCALING_FUNCTION_EVALUATION_NOTE, SCALING_FUNCTION_NOTE


class DaubechiesD4WaveletParamConditions(ParamConditionsEnum):
    """`DaubechiesD4WaveletParamConditions` holds the conditions on the parameters of `DaubechiesD4Wavelet`."""

    A_IS_BELOW_B = r"$\param{a} < \param{b}$"
    LEVEL_LIES_BETWEEN_VALUES_AT_BOUNDS = (
        r"$\param{d}$ lies strictly between $\fn{\psi}(\param{a})$ and $\fn{\psi}(\param{b})$, so that $f$ has "
        r"opposite signs at the 2 bounds at $\c = 0$"
    )


class DaubechiesD4Wavelet(Formula):
    """`DaubechiesD4Wavelet` is ``psi(x - c) - d`` on ``[a, b]``, with the Daubechies D4 wavelet ``psi``.

    ``psi(x)`` is a weighted sum of the Daubechies D4 scaling function's values at ``2*x``, ``2*x - 1``, ``2*x - 2`` and
    ``2*x - 3``. Other sources shift ``psi`` by an integer or flip its sign.

    ``psi`` falls from 0 at 0 to ``(1 - sqrt(3))/2``, about -0.366, at 1, and rises to its highest peak ``sqrt(3)`` at
    3/2. It then falls to its minimum ``-(1 + sqrt(3))/2``, about -1.366, at 2, rises again, and is exactly 0 from 3 on.

    ``psi`` is as rough as the scaling function, with the Hölder exponent ``2 - log2(1 + sqrt(3))``, about 0.55, so its
    graph looks jagged at every scale. At a few levels, f therefore crosses 0 at several x-values that lie close
    together.

    - ``d`` is the level.
    - ``a`` and ``b`` are the bounds of the interval. A tuple is valid only when ``d`` lies strictly between ``psi(a)``
      and ``psi(b)``, so that f has opposite signs at the bounds at ``c = 0``.

    ``c`` shifts x, so the roots at ``c = 0`` move by ``c``.

    References:
        - Daubechies, I. (1988). Orthonormal bases of compactly supported wavelets. Communications on Pure and Applied
          Mathematics 41(7), 909-996. https://doi.org/10.1002/cpa.3160410705
        - Daubechies, I. and Lagarias, J. C. (1992). Two-scale difference equations II. Local regularity, infinite
          products of matrices and fractals. SIAM Journal on Mathematical Analysis 23(4), 1031-1079, for the Hölder
          exponent. https://doi.org/10.1137/0523059
    """

    number = (2, 13, 3)
    name = "Daubechies D4 wavelet"
    stable_id = "djpc85n9"
    param_names = ("d", "a", "b")
    param_conditions = (DaubechiesD4WaveletParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, d: float, a: float, b: float) -> float:
        """Evaluate ``psi(x - c) - d``."""
        return daubechies_d4_wavelet(x - c) - d

    def interval_bounds(self, d: float, a: float, b: float) -> tuple[float, float]:
        """Return the interval ``[a, b]``."""
        return (a, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 2 recipes: the root on the rise to the highest peak, and the root on the fall from it.

        Both take levels in steps of 0.1, up to 1.6, just below the peak. `check_param_tuple_validity` rejects the
        levels that do not lie between the wavelet's values at the bounds.

        - The rise: levels from -0.6, on the intervals from ``a`` = 0, 1/2 or 1 to ``b = 1.5``, the peak.
        - The fall: 130 pairs of ``d`` from -1.2, just above the minimum, and ``b`` from 2 to 2^30, with ``a = 1.5``,
          the peak. At a negative level, f is positive at the peak and also from 3 on, where ``psi`` is 0, so the
          negative levels are valid only at ``b = 2``.
        """
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("d", -0.6, 1.6, 0.1),
                    ParamAxis("a", 0.0, 1.0, 0.5),
                    ParamAxis("b", 1.5, 1.5, 1.0),
                ),
                summary="The root lies on the wavelet's rough rise to its highest peak.",
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("d", -1.2, 1.6, 0.1),
                    ParamAxis("a", 1.5, 1.5, 1.0),
                    ParamAxis("b", 1.0, 30.0, 1.0, ParamNotation.POW2),
                ),
                n_tuples=130,
                summary=(
                    r"The root lies on the rough fall from the highest peak. The function is exactly 0 from $\x = 3$ "
                    "on, and the widest intervals end extremely far beyond that x-value."
                ),
            ),
        )

    def check_param_tuple_validity(self, d: float, a: float, b: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = DaubechiesD4WaveletParamConditions
        if not a < b:
            return ParamTupleValidity.new_invalid(conditions.A_IS_BELOW_B)
        elif not self._has_opposite_signs_at_bounds(d, a, b):
            return ParamTupleValidity.new_invalid(conditions.LEVEL_LIES_BETWEEN_VALUES_AT_BOUNDS)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(
            params={"d": 0.5, "a": 0.0, "b": 1.5}, x=1.5, c=0.0, expected=math.sqrt(3.0) - 0.5
        ),  # the peak
        FormulaTestCase.value(params={"d": 0.5, "a": 0.0, "b": 1.5}, x=0.5, c=0.0, expected=-0.75),
        FormulaTestCase.value(params={"d": 0.5, "a": 0.0, "b": 1.5}, x=1.0, c=0.0, expected=-0.5 * math.sqrt(3.0)),
        FormulaTestCase.value(
            params={"d": 0.5, "a": 1.5, "b": 4.0}, x=2.0, c=0.0, expected=-1.0 - 0.5 * math.sqrt(3.0)
        ),  # the minimum
        FormulaTestCase.value(params={"d": 0.5, "a": 1.5, "b": 4.0}, x=4.0, c=0.0, expected=-0.5),  # psi is 0 from 3 on
        FormulaTestCase.value(
            params={"d": 0.5, "a": 1.5, "b": 4.0}, x=2.75, c=0.25, expected=-0.25
        ),  # c shifts the function
        FormulaTestCase.invalid(params={"d": 0.5, "a": 1.5, "b": 0.0}),  # a above b
        FormulaTestCase.invalid(params={"d": 0.5, "a": 1.5, "b": 1.5}),
        FormulaTestCase.invalid(params={"d": 0.5, "a": 0.0, "b": 3.0}),  # below the level at both bounds
        FormulaTestCase.invalid(params={"d": -0.5, "a": 1.5, "b": 4.0}),  # above the level at both bounds
        FormulaTestCase.interval_bounds(params={"d": 0.5, "a": 1.5, "b": 4.0}, expected=(1.5, 4.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class DaubechiesD4WaveletPresentation(FormulaPresentation, formula=DaubechiesD4Wavelet):
    """This class declares what a reader sees of `DaubechiesD4Wavelet`."""

    param_presentations = (
        ParamPresentation("d", latex_symbol="d", meaning="The level."),
        ParamPresentation("a", latex_symbol="a"),
        ParamPresentation("b", latex_symbol="b"),
    )
    definitions = ((r"\fn{\psi}(\x)", r"\sum_{k=0}^{3} (-1)^k h_{3-k} \varphi(2 \x - k)"),)
    expression = r"\fn{\psi}(\x - \c) - \param{d}"
    interval = r"[\param{a}, \param{b}]"
    summary = (
        "The Daubechies D4 wavelet minus a level. The function is continuous, but its graph looks jagged at every "
        "scale, and it is exactly 0 outside an interval of width 3."
    )
    notes = (
        r"$\fn{\psi}$ is the Daubechies D4 wavelet; other sources shift it by an integer or flip its sign.",
        SCALING_FUNCTION_NOTE,
        SCALING_FUNCTION_EVALUATION_NOTE,
        r"$\fn{\psi}$ rises to its highest peak $\sqrt{3}$ at $\x = \frac{3}{2}$ and falls to its minimum at "
        r"$\x = 2$. It is rough: its Hölder exponent is about 0.55. At a few levels, $f$ therefore has several roots "
        r"next to each other.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
