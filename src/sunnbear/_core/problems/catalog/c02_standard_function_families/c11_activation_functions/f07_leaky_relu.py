"""This formula is leaky ReLU of ``x - c``, up to a constant factor: a line that bends at its root."""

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
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY
from sunnbear._core.utils.math_functions import split_slope


class LeakyReLUParamConditions(ParamConditionsEnum):
    """`LeakyReLUParamConditions` holds the conditions on the parameters of `LeakyReLU`."""

    W_IS_POSITIVE = r"$\param{w} > 0$"


class LeakyReLU(Formula):
    """`LeakyReLU` is ``(1 + w)*u`` for a positive ``u`` and ``u`` otherwise, with ``u = x - c``, on ``[-1, 1]``.

    Leaky ReLU, the leaky rectified linear unit, is usually written as ``y`` for ``y > 0`` and ``alpha*y`` otherwise.
    `LeakyReLU` is ``1 + w`` times leaky ReLU at ``alpha = 1/(1 + w)``, and the factor only scales f.

    ``w``, any value above 0, is the excess slope right of the root: the slope is ``1 + w`` there, and 1 left of it. At
    a small ``w`` the function is nearly a straight line; at a large ``w`` its left side is nearly flat compared with
    its right side.

    The parameter is ``w``, not ``alpha``, so that the values of ``w`` can be round numbers even when the 2 slopes
    barely differ: the slopes 1 and ``1 + 1e-6`` give ``w = 1e-6``, but an ``alpha`` of about 0.999999000001.

    ``c`` shifts x, so the line bends at its root ``x = c``.

    References:
        - Maas, A. L., Hannun, A. Y. and Ng, A. Y. (2013). Rectifier nonlinearities improve neural network acoustic
          models. Proceedings of the 30th International Conference on Machine Learning, JMLR W&CP 28.
          https://ai.stanford.edu/~amaas/papers/relu_hybrid_icml2013_final.pdf
    """

    number = (2, 11, 7)
    name = "Leaky ReLU"
    stable_id = "wu101jmc"
    param_names = ("w",)
    param_conditions = (LeakyReLUParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, w: float) -> float:
        """Evaluate the split slope of ``u = x - c``."""
        return split_slope(x - c, slope_neg=1.0, slope_pos=1.0 + w)

    def interval_bounds(self, w: float) -> tuple[float, float]:
        """Return the interval ``[-1, 1]``."""
        return (-1.0, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the recipe of ``w`` from 10^-10 to 10^10.

        Below 10^-10, the function is linear, within float64's precision, at more than
        `MAX_SHARE_OF_C_VALUES_WITH_LINEAR_F` of the values of ``c`` that candidate validation tests, so validation
        rejects it.

        Above 10^8, the core solver configs' evaluation counts barely change; the sweep goes on to 10^10, so that it
        reaches as many decades above 1 as below it.
        """
        return (
            ParamProductGrid(
                axes=(ParamAxis("w", -10.0, 10.0, 0.1, ParamNotation.POW10),),
                summary=(
                    "Nearly a straight line, up to one whose left side is almost flat compared with its right side. "
                    "The sharper the bend at the root, the harder the test problems."
                ),
            ),
        )

    def check_param_tuple_validity(self, w: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = LeakyReLUParamConditions
        if not w > 0.0:
            return ParamTupleValidity.new_invalid(conditions.W_IS_POSITIVE)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"w": 1.0}, x=0.5, c=0.0, expected=1.0),  # right of the root, slope 2
        FormulaTestCase.value(params={"w": 1.0}, x=-0.5, c=0.0, expected=-0.5),  # left of the root, slope 1
        FormulaTestCase.value(params={"w": 3.0}, x=0.5, c=0.25, expected=1.0),  # c moves the root to x = c
        FormulaTestCase.value(params={"w": 3.0}, x=0.25, c=0.25, expected=0.0),  # the root
        FormulaTestCase.invalid(params={"w": 0.0}),
        FormulaTestCase.invalid(params={"w": -0.5}),
        FormulaTestCase.interval_bounds(params={"w": 1.0}, expected=(-1.0, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class LeakyReLUPresentation(FormulaPresentation, formula=LeakyReLU):
    """This class declares what a reader sees of `LeakyReLU`."""

    param_presentations = (
        ParamPresentation(
            "w",
            latex_symbol="w",
            meaning=r"The excess slope right of the root: the slope is $1 + \param{w}$ there, and 1 left of it.",
        ),
    )
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"\splitslope{\tmp{u}}{1}{1 + \param{w}}"
    interval = "[-1, 1]"
    summary = "Leaky ReLU, a line that bends at its root, with a steeper slope right of the root than left of it."
    notes = (
        r"Leaky ReLU, the leaky rectified linear unit, usually has the slope 1 right of the bend and a slope $\alpha$ "
        r"left of it. $f$ is $1 + \param{w}$ times that function, with $\alpha = \frac{1}{1 + \param{w}}$.",
        r"A steeper slope left of the root gives the mirror image, with $\x$, $f$ and $\c$ negated, so "
        r"$\param{w}$ is positive.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
