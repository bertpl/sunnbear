"""This formula is the exponential linear unit minus its value at the root, ``ELU(x - c - x0) - ELU(-x0)``."""

import math

from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamConditionsEnum,
    ParamNotation,
    ParamRecipe,
    ParamTupleValidity,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY

from .helpers import HARDER_WHEN_WIDER_REMARK, LOG10_STEP, activation_recipes


class ExponentialLinearUnitParamConditions(ParamConditionsEnum):
    """`ExponentialLinearUnitParamConditions` holds the conditions on the parameters of `ExponentialLinearUnit`."""

    ALPHA_IS_POSITIVE = r"$\param{alpha} > 0$"
    A_IS_NEGATIVE_AND_B_IS_POSITIVE = r"$\param{a} < 0 < \param{b}$"


class ExponentialLinearUnit(Formula):
    """`ExponentialLinearUnit` is ``ELU(x - c - x0) - ELU(-x0)`` on ``[a, b]``.

    ``ELU(y)`` is ``y`` for ``y > 0`` and ``alpha*(e^y - 1)`` otherwise: a line of slope 1 on the right, an exponential
    approaching ``-alpha`` on the left, and a kink at 0, where the slope jumps from ``alpha`` to 1. The scaled
    exponential linear unit (SELU) is ELU at ``alpha = 1.6733``, scaled by a factor that only scales f.

    - ``alpha`` is the ratio of the slopes at the kink, left over right. At ``alpha = 1`` the slope does not jump.
    - ``x0`` is the location of the kink, relative to the root. The root lies:

      - on the line, for ``x0 < 0``;
      - on the exponential, for ``x0 > 0``;
      - at the kink, for ``x0 = 0``.
    - ``a`` and ``b`` are the bounds of the interval.

    ``c`` shifts x, so the root lies at ``x = c``.

    With ``u = x - c`` and ``y_root = -x0``, the function is computed piece by piece. Where x lies on the same piece as
    the root, the function is computed in a form that keeps full precision next to the root: ``u`` on the line, and
    ``alpha*e^y_root*expm1(u)`` on the exponential.

    References:
        - Clevert, D.-A., Unterthiner, T. and Hochreiter, S. (2016). Fast and accurate deep network learning by
          exponential linear units (ELUs). International Conference on Learning Representations. arXiv preprint
          1511.07289. https://doi.org/10.48550/arXiv.1511.07289
        - Klambauer, G., Unterthiner, T., Mayr, A. and Hochreiter, S. (2017). Self-normalizing neural networks.
          Advances in Neural Information Processing Systems 30. arXiv preprint 1706.02515.
          https://doi.org/10.48550/arXiv.1706.02515
    """

    number = (2, 11, 4)
    name = "Exponential linear unit"
    stable_id = "ey5paoqr"
    param_names = ("alpha", "x0", "a", "b")
    param_conditions = (ExponentialLinearUnitParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, alpha: float, x0: float, a: float, b: float) -> float:
        """Evaluate ``ELU(u - x0) - ELU(-x0)``, with ``u = x - c``, piece by piece."""
        u = x - c
        y_root = -x0
        y = y_root + u
        if y_root > 0.0:
            if y > 0.0:
                return u
            else:
                return alpha * math.expm1(y) - y_root
        elif y <= 0.0:
            return alpha * math.exp(y_root) * math.expm1(u)
        else:
            return y - alpha * math.expm1(y_root)

    def interval_bounds(self, alpha: float, x0: float, a: float, b: float) -> tuple[float, float]:
        """Return the interval ``[a, b]``."""
        return (a, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the 3 recipes of `activation_recipes`, each also sweeping ``alpha``.

        ``alpha`` matters most with the root at the kink, where it sets the jump in slope that the solvers meet there;
        elsewhere it matters only while the kink lies inside the interval.

        The recipe with the root right of the origin holds more tuples and the one left of it fewer, because the
        benchmark suites pick those candidates far more and far less often than a random draw within each difficulty
        bin would.
        """
        return activation_recipes(
            alpha_axis=ParamAxis("alpha", -1.0, 1.0, LOG10_STEP, ParamNotation.POW10),
            n_tuples_right_of_origin=438,
            n_tuples_left_of_origin=150,
            remarks=(
                "Test problems get easier further out on the line.",
                HARDER_WHEN_WIDER_REMARK,
                (
                    "The kink there, absent only where both sides have the same slope, gives the hardest test problems "
                    "of this formula."
                ),
            ),
        )

    def check_param_tuple_validity(self, alpha: float, x0: float, a: float, b: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = ExponentialLinearUnitParamConditions
        if not alpha > 0.0:
            return ParamTupleValidity.new_invalid(conditions.ALPHA_IS_POSITIVE)
        elif not a < 0.0 < b:
            return ParamTupleValidity.new_invalid(conditions.A_IS_NEGATIVE_AND_B_IS_POSITIVE)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        # the root, at c, on each piece
        FormulaTestCase.value(params={"alpha": 1.0, "x0": -1.0, "a": -2.0, "b": 1.0}, x=0.3, c=0.3, expected=0.0),
        FormulaTestCase.value(params={"alpha": 2.0, "x0": 1.0, "a": -1.0, "b": 2.0}, x=0.3, c=0.3, expected=0.0),
        FormulaTestCase.value(params={"alpha": 2.0, "x0": 0.0, "a": -1.0, "b": 1.0}, x=0.0, c=0.0, expected=0.0),
        # each case, at c = 0
        FormulaTestCase.value(params={"alpha": 2.0, "x0": -1.0, "a": -3.0, "b": 1.0}, x=0.5, c=0.0, expected=0.5),
        FormulaTestCase.value(
            params={"alpha": 2.0, "x0": -1.0, "a": -3.0, "b": 1.0},
            x=-2.0,
            c=0.0,
            expected=2.0 * math.expm1(-1.0) - 1.0,
            rtol=1e-15,
        ),
        FormulaTestCase.value(
            params={"alpha": 2.0, "x0": 1.0, "a": -1.0, "b": 3.0},
            x=-0.5,
            c=0.0,
            expected=2.0 * (math.expm1(-1.5) - math.expm1(-1.0)),
            rtol=1e-14,
        ),
        FormulaTestCase.value(
            params={"alpha": 2.0, "x0": 1.0, "a": -1.0, "b": 3.0},
            x=2.0,
            c=0.0,
            expected=1.0 - 2.0 * math.expm1(-1.0),
            rtol=1e-15,
        ),
        FormulaTestCase.invalid(params={"alpha": 0.0, "x0": 0.0, "a": -1.0, "b": 1.0}),
        FormulaTestCase.invalid(params={"alpha": 1.0, "x0": 0.0, "a": 0.0, "b": 1.0}),
        FormulaTestCase.interval_bounds(params={"alpha": 1.0, "x0": 0.0, "a": -2.0, "b": 5.0}, expected=(-2.0, 5.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class ExponentialLinearUnitPresentation(FormulaPresentation, formula=ExponentialLinearUnit):
    """This class declares what a reader sees of `ExponentialLinearUnit`."""

    param_presentations = (
        ParamPresentation(
            "alpha", latex_symbol=r"\alpha", meaning="The ratio of the slopes at the kink, left over right."
        ),
        ParamPresentation("x0", latex_symbol="x_0", meaning="The location of the kink, relative to the root."),
        ParamPresentation("a", latex_symbol="a"),
        ParamPresentation("b", latex_symbol="b"),
    )
    definitions = (
        (
            r"\fn{\mathrm{ELU}}(\x)",
            r"\begin{cases} \x & \text{if } \x > 0 \\ \param{alpha} (e^{\x} - 1) & \text{otherwise} \end{cases}",
        ),
    )
    expression = r"\fn{\mathrm{ELU}}(\x - \c - \param{x0}) - \fn{\mathrm{ELU}}(-\param{x0})"
    interval = r"[\param{a}, \param{b}]"
    summary = (
        r"The exponential linear unit, an exponential on the left and a line on the right that meet at a kink, "
        r"with the root on the line, on the exponential or at the kink."
    )
    notes = (
        r"Subtracting the 2 values of $\fn{\mathrm{ELU}}$ would lose every digit next to the root.",
        r"Where $\x$ lies on the same piece as the root, $f$ is computed without subtracting 2 values of "
        r"$\fn{\mathrm{ELU}}$. On the line, $f$ is $\x - \c$. On the exponential, $f$ is $\param{alpha} "
        r"e^{-\param{x0}} (e^{\x - \c} - 1)$, with $e^{\x - \c} - 1$ computed by $\operatorname{expm1}$, not by "
        r"subtracting 1 from a value close to 1.",
        r"The scaled exponential linear unit (SELU) is this function at $\param{alpha} = 1.6733$, scaled by a factor "
        r"of 1.0507.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
