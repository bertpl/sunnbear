"""This formula is ReLU minus a level, ``max(x - c, 0) - d``: a flat part, a bend, and a line that holds the root."""

from sunnbear._core.problems.catalog.presentation_notes import offset_from_root_note, root_moves_by_c_note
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
from sunnbear._core.utils.math_functions import offset_from_root


class ReLUParamConditions(ParamConditionsEnum):
    """`ReLUParamConditions` holds the conditions on the parameters of `ReLU`."""

    ROOT_LIES_ON_LINE_INSIDE_INTERVAL = r"$0 < \param{d} < 1$, so that the root lies on the line, inside the interval"
    INTERVAL_HOLDS_FLAT_PART = r"$\param{d1} > 0$, so that the interval holds a flat part"


class ReLU(Formula):
    """`ReLU` is ``max(x - c, 0) - d`` on ``[-d1, 1]``.

    ReLU, the rectified linear unit, is 0 left of its bend and a line right of it. It is exactly 0 on its whole flat
    part, so it has no isolated root of its own, and the level ``d`` gives it one.

    - ``d`` is the level, between 0 and 1, and also the distance from the bend to the root.
    - ``d1`` is the distance from the bend to the lower bound, at ``c = 0``: the length of the flat part. It is above 0.

    ``c`` shifts x, so the bend lies at ``x = c`` and the root at ``x = d + c``.

    At ``c = 0``, the line's part of the interval always has length 1, because only the ratio of the lengths of the 2
    parts matters: scaling x, the interval and ``d`` by the same factor only scales f.

    References:
        - Glorot, X., Bordes, A. and Bengio, Y. (2011). Deep sparse rectifier neural networks. Proceedings of the 14th
          International Conference on Artificial Intelligence and Statistics, PMLR 15, 315-323.
          https://proceedings.mlr.press/v15/glorot11a.html
    """

    number = (2, 11, 9)
    name = "ReLU"
    stable_id = "wunuml8w"
    param_names = ("d", "d1")
    param_conditions = (ReLUParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, d: float, d1: float) -> float:
        """Evaluate ``-d`` up to the bend and, beyond the bend, the offset of x from the root."""
        if x <= c:
            return -d
        else:
            return offset_from_root(x, c, d)

    def interval_bounds(self, d: float, d1: float) -> tuple[float, float]:
        """Return the interval ``[-d1, 1]``."""
        return (-d1, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 2 recipes: the root next to the bend, and the root further up the line.

        - Next to the bend: ``d`` from 2^-40 to 2^-5, with ``d1`` from 2^-10 to 2^30.
        - Further up the line: ``d`` from 0.05 to 1, with ``d1`` from 2^2 to 2^40. The recipe next to the bend
          covers the levels near 0, and `check_param_tuple_validity` drops the tuples with ``d = 1``.

          ``d1`` starts above 1, because candidate validation rejects the function as linear where ``d`` is 0.25 or more
          and the flat part is at most as long as the line.
        """
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("d", -40.0, -5.0, 0.5, ParamNotation.POW2),
                    ParamAxis("d1", -10.0, 30.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=130,
                summary=(
                    "The root lies close to the bend, so the function is only a little below 0 on the whole flat part. "
                    "The closer, the harder the test problems. Even longer flat parts would make most of them easier."
                ),
            ),
            ParamProductGrid(
                axes=(ParamAxis("d", 0.05, 1.0, 0.05), ParamAxis("d1", 2.0, 40.0, 0.5, ParamNotation.POW2)),
                n_tuples=110,
                summary=(
                    "The root lies further up the line, and the flat part is much longer than the line. The longer the "
                    "flat part, the harder the test problems."
                ),
            ),
        )

    def check_param_tuple_validity(self, d: float, d1: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = ReLUParamConditions
        if not 0.0 < d < 1.0:
            return ParamTupleValidity.new_invalid(conditions.ROOT_LIES_ON_LINE_INSIDE_INTERVAL)
        elif not d1 > 0.0:
            return ParamTupleValidity.new_invalid(conditions.INTERVAL_HOLDS_FLAT_PART)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"d": 0.25, "d1": 2.0}, x=-1.0, c=0.0, expected=-0.25),  # the flat part
        FormulaTestCase.value(params={"d": 0.25, "d1": 2.0}, x=0.0, c=0.0, expected=-0.25),  # the bend
        FormulaTestCase.value(params={"d": 0.25, "d1": 2.0}, x=0.125, c=0.0, expected=-0.125),  # between bend and root
        FormulaTestCase.value(params={"d": 0.25, "d1": 2.0}, x=0.25, c=0.0, expected=0.0),  # the root
        FormulaTestCase.value(params={"d": 0.25, "d1": 2.0}, x=1.0, c=0.0, expected=0.75),
        FormulaTestCase.value(params={"d": 0.25, "d1": 2.0}, x=0.5, c=0.5, expected=-0.25),  # c moves the bend
        FormulaTestCase.value(params={"d": 0.25, "d1": 2.0}, x=0.75, c=0.5, expected=0.0),  # c moves the root
        FormulaTestCase.invalid(params={"d": 0.0, "d1": 2.0}),  # f would be 0 on the whole flat part
        FormulaTestCase.invalid(params={"d": 1.0, "d1": 2.0}),  # the root on the upper bound
        FormulaTestCase.invalid(params={"d": 0.25, "d1": 0.0}),
        FormulaTestCase.interval_bounds(params={"d": 0.25, "d1": 2.0}, expected=(-2.0, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class ReLUPresentation(FormulaPresentation, formula=ReLU):
    """This class declares what a reader sees of `ReLU`."""

    param_presentations = (
        ParamPresentation(
            "d", latex_symbol="d", meaning="The level. It is also the distance from the bend to the root."
        ),
        ParamPresentation(
            "d1",
            latex_symbol="d_1",
            meaning=r"The distance from the bend to the lower bound, at $\c = 0$: the length of the flat part.",
        ),
    )
    expression = r"\max(\x - \c, 0) - \param{d}"
    interval = r"[-\param{d1}, 1]"
    summary = (
        "ReLU, the rectified linear unit, minus a level. The function is constant left of its bend and a line right of "
        "it, with 1 root, which lies on the line."
    )
    notes = (
        r"ReLU itself, $\max(\x, 0)$, has no isolated root, because it is exactly 0 everywhere left of its bend. "
        r"The level $\param{d}$ gives it an isolated root.",
        root_moves_by_c_note(r"\param{d}"),
        offset_from_root_note(r"\param{d}"),
        r"Right of the bend, where $\x > \c$, $f$ is computed as $\Delta$. Left of the bend, it is exactly "
        r"$-\param{d}$.",
        r"At $\c = 0$, the line's part of the interval always has length 1, because only the ratio of the lengths of "
        r"the 2 parts matters: scaling $\x$, the interval and $\param{d}$ by the same factor only scales $f$.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
