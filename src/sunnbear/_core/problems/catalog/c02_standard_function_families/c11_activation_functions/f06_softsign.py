"""This formula is softsign minus its value at the root, ``softsign(x - c - x0) - softsign(-x0)``."""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamConditionsEnum, ParamRecipe, ParamTupleValidity
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY

from .helpers import activation_recipes


class SoftsignParamConditions(ParamConditionsEnum):
    """`SoftsignParamConditions` holds the conditions on the parameters of `Softsign`."""

    A_IS_NEGATIVE_AND_B_IS_POSITIVE = r"$\param{a} < 0 < \param{b}$"


class Softsign(Formula):
    """`Softsign` is ``softsign(x - c - x0) - softsign(-x0)``, ``softsign(y) = y/(1 + |y|)``, on ``[a, b]``.

    Softsign increases from -1 to 1 and is odd. It approaches both limits as ``1/|y|``: algebraic tails. Its 2nd
    derivative jumps from 2 to -2 at 0.

    - ``x0`` is the location of softsign's origin, relative to the root. For ``x0 < 0`` the root lies on the right,
      toward the upper limit, for ``x0 > 0`` on the left.
    - ``a`` and ``b`` are the bounds of the interval.

    ``c`` shifts x, so the root lies at ``x = c``.

    With ``u = x - c``, ``y_root = -x0`` and ``y = y_root + u``, the function is computed as
    ``(u + (y*|y_root| - y_root*|y|))/((1 + |y|)*(1 + |y_root|))``, which equals ``softsign(y) - softsign(y_root)``.

    The numerator loses no precision:

    - where ``y`` and ``y_root`` share a sign, the 2 products are equal and cancel exactly, so the numerator is ``u``,
      exact next to the root;
    - where the signs of ``y`` and ``y_root`` differ, ``y*|y_root|`` and ``-y_root*|y|`` both have the sign of ``u``,
      so the numerator adds 3 terms of the same sign.

    References:
        - Glorot, X. and Bengio, Y. (2010). Understanding the difficulty of training deep feedforward neural
          networks. Proceedings of the 13th International Conference on Artificial Intelligence and Statistics, PMLR
          9, 249-256. https://proceedings.mlr.press/v9/glorot10a.html
    """

    number = (2, 11, 6)
    name = "Softsign"
    stable_id = "azfp2z7d"
    param_names = ("x0", "a", "b")
    param_conditions = (SoftsignParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, x0: float, a: float, b: float) -> float:
        """Evaluate ``softsign(u - x0) - softsign(-x0)``, with ``u = x - c``, without cancellation next to the root."""
        u = x - c
        y_root = -x0
        y = y_root + u
        return (u + (y * abs(y_root) - y_root * abs(y))) / ((1.0 + abs(y)) * (1.0 + abs(y_root)))

    def interval_bounds(self, x0: float, a: float, b: float) -> tuple[float, float]:
        """Return the interval ``[a, b]``."""
        return (a, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the 3 recipes of `activation_recipes`.

        Each recipe holds fewer tuples, because the benchmark suites pick this formula's candidates far less often
        than a random draw within each difficulty bin would.
        """
        return activation_recipes(n_tuples_right_of_origin=88, n_tuples_left_of_origin=88, n_tuples_at_origin=63)

    def check_param_tuple_validity(self, x0: float, a: float, b: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = SoftsignParamConditions
        if not a < 0.0 < b:
            return ParamTupleValidity.new_invalid(conditions.A_IS_NEGATIVE_AND_B_IS_POSITIVE)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"x0": -1.0, "a": -1.0, "b": 1.0}, x=0.0, c=0.0, expected=0.0),  # the root, at c
        FormulaTestCase.value(params={"x0": 2.0, "a": -1.0, "b": 1.0}, x=0.5, c=0.5, expected=0.0),
        # softsign(1) - softsign(0) = 1/2
        FormulaTestCase.value(params={"x0": 0.0, "a": -1.0, "b": 2.0}, x=1.0, c=0.0, expected=0.5),
        # softsign(2) - softsign(-1) = 2/3 + 1/2, the signs of y and y_root differ
        FormulaTestCase.value(
            params={"x0": 1.0, "a": -1.0, "b": 4.0}, x=3.0, c=0.0, expected=2.0 / 3.0 + 0.5, rtol=1e-15
        ),
        # softsign(-3) - softsign(-1) = -3/4 + 1/2, both negative
        FormulaTestCase.value(params={"x0": 1.0, "a": -3.0, "b": 1.0}, x=-2.0, c=0.0, expected=-0.25, rtol=1e-15),
        FormulaTestCase.invalid(params={"x0": 0.0, "a": -1.0, "b": 0.0}),
        FormulaTestCase.interval_bounds(params={"x0": 0.0, "a": -2.0, "b": 5.0}, expected=(-2.0, 5.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class SoftsignPresentation(FormulaPresentation, formula=Softsign):
    """This class declares what a reader sees of `Softsign`."""

    param_presentations = (
        ParamPresentation(
            "x0", latex_symbol="x_0", meaning="The location of the origin of softsign, relative to the root."
        ),
        ParamPresentation("a", latex_symbol="a"),
        ParamPresentation("b", latex_symbol="b"),
    )
    definitions = ((r"\fn{\mathrm{softsign}}(\x)", r"\frac{\x}{1 + |\x|}"),)
    expression = r"\fn{\mathrm{softsign}}(\x - \c - \param{x0}) - \fn{\mathrm{softsign}}(-\param{x0})"
    interval = r"[\param{a}, \param{b}]"
    summary = (
        r"Softsign, a smooth step from $-1$ to 1 whose 2 sides approach their limits slowly, as $1/|\x|$, "
        r"with the root in the step or on either side of it."
    )
    notes = (
        r"With $u = \x - \c$ and $y_r = -\param{x0}$, $f$ is computed as $$\frac{u + (y |y_r| - y_r |y|)}{(1 + |y|) (1 "
        r"+ |y_r|)}, \quad y = y_r + u.$$ Subtracting the 2 values of $\fn{\mathrm{softsign}}$ would lose every digit "
        r"next to the root.",
        r"Where $y$ and $y_r$ share a sign, as next to the root, the 2 products in the numerator are equal and cancel "
        r"exactly, so the numerator is $u$ itself; where the signs differ, $y |y_r|$ and $-y_r |y|$ both have the sign "
        r"of $u$, and the numerator loses no precision.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
