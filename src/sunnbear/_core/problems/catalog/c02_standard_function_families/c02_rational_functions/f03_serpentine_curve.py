"""This formula is the serpentine curve minus its value at the root, ``F(x - c) - F(r)`` with ``F(x) = x/(1 + x^2)``."""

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


class SerpentineCurveParamConditions(ParamConditionsEnum):
    """`SerpentineCurveParamConditions` holds the conditions on the parameters of `SerpentineCurve`."""

    DISTANCES_ARE_POSITIVE = r"$\param{d1} > 0$ and $\param{d2} > 0$"
    OTHER_ROOT_IS_OUTSIDE_INTERVAL = (
        r"for $\param{r} \ne 0$, the function's other root, which lies at $\frac{1}{\param{r}}$ for $\c = 0$, lies "
        "outside the interval"
    )


class SerpentineCurve(Formula):
    """`SerpentineCurve` is ``F(x - c) - F(r)`` on ``[r - d1, r + d2]``, with the serpentine ``F(x) = x/(1 + x^2)``.

    ``F`` is odd. It rises from its minimum -1/2 at ``x = -1`` to its maximum 1/2 at ``x = 1``, and decays about as
    ``1/x`` beyond them.

    - ``r`` is the root at ``c = 0``.
    - ``d1`` and ``d2`` are the distances from the root to the lower and the upper bound.

    ``F`` takes the value ``F(r)`` at ``1/r`` too. A tuple is valid only when ``1/r`` lies outside the interval, so that
    the interval holds 1 root at ``c = 0``. At ``r = 1`` and ``r = -1`` the 2 roots coincide, so no interval is valid.

    ``c`` shifts x, so the root lies at ``x = r + c``.

    References:
        - O'Connor, J. J., Robertson, E. F. Serpentine. MacTutor History of Mathematics Archive, University of St
          Andrews. https://mathshistory.st-andrews.ac.uk/Curves/Serpentine/
    """

    number = (2, 2, 3)
    name = "Serpentine curve"
    stable_id = "b66t1ajb"
    param_names = ("r", "d1", "d2")
    param_conditions = (SerpentineCurveParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, r: float, d1: float, d2: float) -> float:
        """Evaluate ``F(u) - F(r)`` at ``u = r + offset``, as ``offset*(1 - r*u)/((1 + u^2)*(1 + r^2))``.

        Here ``offset`` is the offset of ``x`` from the root ``r + c``. The product has ``offset`` as a factor, so it
        keeps its precision next to the root, where the difference ``F(u) - F(r)`` would lose digits to cancellation.
        """
        offset = offset_from_root(x, c, r)
        u = r + offset
        return offset * (1.0 - r * u) / ((1.0 + u * u) * (1.0 + r * r))

    def interval_bounds(self, r: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[r - d1, r + d2]``."""
        return (r - d1, r + d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 3 recipes: the zero of ``F``, the rise to the maximum, and the decay beyond it.

        - The zero: ``r = 0``, with both distances from 2^-6 to 2^40.
        - The rise: ``r`` from 0.2 to 0.8, with the upper bound at 0.2 from the root, at or before the maximum, and the
          lower bound up to 2^30 from the root.
        - The decay: ``r`` from 2 to 64, with the lower bound at 0.5 from the root, right of the maximum, and the upper
          bound up to 2^20 from the root.
        """
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("r", 0.0, 0.0, 1.0),
                    ParamAxis("d1", -6.0, 40.0, 1.0, ParamNotation.POW2),
                    ParamAxis("d2", -6.0, 40.0, 1.0, ParamNotation.POW2),
                ),
                n_tuples=180,
                summary=(
                    "The root is the function's zero. The interval ranges from narrow, where the function is nearly a "
                    "line, to very wide, where the root lies next to a very sharp bend."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("r", 0.2, 0.8, 0.05),
                    ParamAxis("d1", -4.0, 30.0, 0.5, ParamNotation.POW2),
                    ParamAxis("d2", 0.2, 0.2, 1.0),
                ),
                n_tuples=140,
                summary=(
                    "The root lies on the rise to the maximum, close to the upper bound. Test problems get harder as "
                    "the interval reaches further left."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("r", 1.0, 6.0, 0.25, ParamNotation.POW2),
                    ParamAxis("d1", 0.5, 0.5, 1.0),
                    ParamAxis("d2", -4.0, 20.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=120,
                summary=(
                    "The root lies right of the maximum, where the function slowly decays. Test problems get harder as "
                    "the interval reaches further right."
                ),
            ),
        )

    def check_param_tuple_validity(self, r: float, d1: float, d2: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = SerpentineCurveParamConditions
        if not (d1 > 0.0 and d2 > 0.0):
            return ParamTupleValidity.new_invalid(conditions.DISTANCES_ARE_POSITIVE)

        lower, upper = self.interval_bounds(r, d1, d2)
        if r != 0.0 and lower <= 1.0 / r <= upper:
            return ParamTupleValidity.new_invalid(conditions.OTHER_ROOT_IS_OUTSIDE_INTERVAL)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"r": 0.0, "d1": 4.0, "d2": 4.0}, x=0.0, c=0.0, expected=0.0),
        FormulaTestCase.value(params={"r": 0.0, "d1": 4.0, "d2": 4.0}, x=1.0, c=0.0, expected=0.5),  # the maximum
        FormulaTestCase.value(params={"r": 0.0, "d1": 4.0, "d2": 4.0}, x=-1.0, c=0.0, expected=-0.5),  # the minimum
        FormulaTestCase.value(params={"r": 0.5, "d1": 4.0, "d2": 0.25}, x=0.75, c=0.25, expected=0.0),  # root at r + c
        FormulaTestCase.value(params={"r": 0.5, "d1": 4.0, "d2": 0.25}, x=-3.0, c=0.0, expected=-0.7),  # -0.3 - 0.4
        FormulaTestCase.value(params={"r": 2.0, "d1": 0.5, "d2": 4.0}, x=3.0, c=0.0, expected=-0.1),  # 0.3 - 0.4
        FormulaTestCase.invalid(params={"r": 0.0, "d1": 0.0, "d2": 1.0}),  # the root on a bound
        FormulaTestCase.invalid(params={"r": 0.0, "d1": 1.0, "d2": 0.0}),
        FormulaTestCase.invalid(params={"r": 0.5, "d1": 1.0, "d2": 1.5}),  # the other root, 2, on the upper bound
        FormulaTestCase.invalid(params={"r": 2.0, "d1": 2.0, "d2": 1.0}),  # the other root, 1/2, in the interval
        FormulaTestCase.invalid(params={"r": 1.0, "d1": 1.0, "d2": 1.0}),  # the root at the maximum
        FormulaTestCase.interval_bounds(params={"r": 2.0, "d1": 0.5, "d2": 4.0}, expected=(1.5, 6.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class SerpentineCurvePresentation(FormulaPresentation, formula=SerpentineCurve):
    """This class declares what a reader sees of `SerpentineCurve`."""

    param_presentations = (
        ParamPresentation("r", latex_symbol="r", meaning=r"The location of the root at $\c = 0$."),
        ParamPresentation("d1", latex_symbol="d_1", meaning="The distance from the root to the lower bound."),
        ParamPresentation("d2", latex_symbol="d_2", meaning="The distance from the root to the upper bound."),
    )
    definitions = ((r"\fn{S}(\x)", r"\frac{\x}{1 + \x^2}"),)
    expression = r"\fn{S}(\x - \c) - \fn{S}(\param{r})"
    interval = r"[\param{r} - \param{d1}, \param{r} + \param{d2}]"
    summary = (
        "The serpentine curve minus a constant, with 1 root: at the curve's zero, on its rise to the maximum, or on "
        "the slow decay beyond the maximum."
    )
    notes = (
        r"$\fn{S}$ is the serpentine curve, which Newton named. It has its minimum $-\frac{1}{2}$ at $\x = -1$ and its "
        r"maximum $\frac{1}{2}$ at $\x = 1$.",
        root_moves_by_c_note(r"\param{r}"),
        offset_from_root_note(r"\param{r}"),
        r"With $u = \param{r} + \Delta$, $f$ is computed as $$\frac{\Delta (1 - \param{r} u)}{(1 + u^2) (1 + "
        r"\param{r}^2)},$$ which loses no precision to cancellation next to the root.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
