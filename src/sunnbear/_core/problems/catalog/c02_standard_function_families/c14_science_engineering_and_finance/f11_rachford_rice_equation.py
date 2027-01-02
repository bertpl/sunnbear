"""This formula is the Rachford-Rice equation for the share of a mixture that evaporates, with the root at ``r + c``."""

from sunnbear._core.problems.catalog.presentation_notes import c_range_too_narrow_reason, offset_from_root_note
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
from sunnbear._core.problems.presentation import FormulaPresentation, OtherEffectOfC, ParamPresentation
from sunnbear._core.utils.math_functions import offset_from_root

# `_LOWEST_DISTANCE_FROM_BOUND` is the smallest distance from a bound of the interval to the root. Closer to a bound,
# candidate validation finds no range of ``c`` that is wide enough.
_LOWEST_DISTANCE_FROM_BOUND = 2.0**-20


class RachfordRiceEquationParamConditions(ParamConditionsEnum):
    """`RachfordRiceEquationParamConditions` holds the conditions on the parameters of `RachfordRiceEquation`."""

    ROOT_IS_INSIDE_INTERVAL_AND_AWAY_FROM_BOUNDS = (
        r"$2^{-20} \le \param{r} \le 1 - 2^{-20}$, so that the root lies inside the interval and away from its bounds, "
        rf"{c_range_too_narrow_reason()}"
    )
    POLES_LIE_ON_BOTH_SIDES_OF_INTERVAL = (
        r"$\param{K1} > 1$ and $0 < \param{K2} < 1$, so that 1 pole lies on each side of the interval"
    )


class RachfordRiceEquation(Formula):
    """`RachfordRiceEquation` is the Rachford-Rice equation of a mixture of 2 components, on ``[0, 1]``.

    The unknown ``x`` is the share of the mixture that evaporates. With ``z`` as the share of the 1st component in the
    mixture, f is::

        z*(K1 - 1)/(1 + x*(K1 - 1)) + (1 - z)*(K2 - 1)/(1 + x*(K2 - 1))

    - ``r`` is the root at ``c = 0``, between 0 and 1, and at least 2^-20 from both. The share ``z`` follows from it.
    - ``K1``, above 1, is the constant of the 1st component: its share in the vapor divided by its share in the liquid.
      The larger ``K1``, the closer the pole at ``-1/(K1 - 1)`` lies to the lower bound.
    - ``K2``, between 0 and 1, is the constant of the 2nd component. The smaller ``K2``, the closer the pole at
      ``1/(1 - K2)`` lies to the upper bound.

    Between its 2 poles, f always decreases, so it has exactly 1 root.

    The mixture has only 2 components, because ``K1`` and ``K2`` already put a pole on each side at any distance from
    the interval. Further components, with constants between ``K2`` and ``K1``, would only add poles farther away.

    ``c`` changes the share of the 1st component to ``z = (1 + (r + c)*(K1 - 1))*(1 - K2)/(K1 - K2)``, so the root lies
    at ``x = r + c`` and both poles stay in place. A shift of x would move a pole that lies next to a bound into the
    interval.

    The 2 terms of the sum cancel next to the root, so the formula computes them as 1 fraction::

        -(x - (r + c))*(K1 - 1)*(1 - K2)/((1 + x*(K1 - 1))*((1 - x) + x*K2))

    References:
        - Rachford, H. H., & Rice, J. D. (1952). Procedure for use of electronic digital computers in calculating flash
          vaporization hydrocarbon equilibrium. Journal of Petroleum Technology, 4(10), 19-3.
          https://doi.org/10.2118/952327-G
    """

    number = (2, 14, 11)
    name = "Rachford-Rice equation"
    stable_id = "lvlqjtcx"
    param_names = ("r", "K1", "K2")
    param_conditions = (RachfordRiceEquationParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, r: float, K1: float, K2: float) -> float:  # noqa: N803
        """Evaluate the sum over the 2 components as 1 fraction, which contains the offset from the root as a factor."""
        numerator = -offset_from_root(x, c, r) * (K1 - 1.0) * (1.0 - K2)
        # The 2nd factor equals 1 - x*(1 - K2). Written that way, it would lose the digits of a small K2 next to x = 1,
        # and be 0 at x = 1 for a K2 so small that 1 - K2 rounds to 1.
        denominator = (1.0 + x * (K1 - 1.0)) * ((1.0 - x) + x * K2)
        return numerator / denominator

    def interval_bounds(self, r: float, K1: float, K2: float) -> tuple[float, float]:  # noqa: N803
        """Return the interval ``[0, 1]``."""
        return (0.0, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 3 recipes: 2 similar components, 2 unlike components, and a mixture of which little evaporates.

        - Similar components: ``K1`` from 1 to 2, and ``K2`` from 0.5 to 1.
        - Unlike components: ``K1`` from 2 to 2^40, and ``K2`` from 2^-40 to 1/2.
        - Little evaporates: ``r`` from 2^-20 to 2^-5, with ``K1`` from 2^10 to 2^40, and ``K2`` from 0 to 1.

        The values of ``K1`` go beyond those of real mixtures, so that the pole left of the interval can lie closer to 0
        than the root.

        For similar and for unlike components, ``r`` goes from 0 to 1. `check_param_tuple_validity` drops the tuples in
        which ``r`` or ``K2`` is 0 or 1, or ``K1`` is 1.

        The recipe in which little evaporates has no counterpart with a root close to the upper bound, because that
        counterpart would give the mirror images of this recipe's test problems: replacing ``x``, ``r``, ``K1`` and
        ``K2`` by ``1 - x``, ``1 - r``, ``1/K2`` and ``1/K1`` negates f.
        """
        root_axis = ParamAxis("r", 0.0, 1.0, 0.05)
        return (
            ParamProductGrid(
                axes=(root_axis, ParamAxis("K1", 1.0, 2.0, 0.05), ParamAxis("K2", 0.5, 1.0, 0.05)),
                n_tuples=120,
                summary=(
                    "The 2 components evaporate about equally easily, so both poles lie far outside the interval and "
                    "the function is a gentle curve."
                ),
            ),
            ParamProductGrid(
                axes=(
                    root_axis,
                    ParamAxis("K1", 1.0, 40.0, 0.5, ParamNotation.POW2),
                    ParamAxis("K2", -40.0, -1.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=140,
                summary=(
                    "The 2 components differ in how easily they evaporate. The more they differ, the closer the poles "
                    "lie to the 2 bounds, in some test problems extremely close."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("r", -20.0, -5.0, 0.5, ParamNotation.POW2),
                    ParamAxis("K1", 10.0, 40.0, 0.5, ParamNotation.POW2),
                    ParamAxis("K2", 0.0, 1.0, 0.05),
                ),
                n_tuples=130,
                summary=(
                    "Only a small share of the mixture evaporates, so the root lies close to the lower bound, and a "
                    "pole lies just outside that bound. The closer the root to the bound, the harder the test problems."
                ),
            ),
        )

    def check_param_tuple_validity(self, r: float, K1: float, K2: float) -> ParamTupleValidity:  # noqa: N803
        """Check the conditions in `param_conditions`."""
        conditions = RachfordRiceEquationParamConditions
        if not _LOWEST_DISTANCE_FROM_BOUND <= r <= 1.0 - _LOWEST_DISTANCE_FROM_BOUND:
            return ParamTupleValidity.new_invalid(conditions.ROOT_IS_INSIDE_INTERVAL_AND_AWAY_FROM_BOUNDS)
        elif not (K1 > 1.0 and 0.0 < K2 < 1.0):
            return ParamTupleValidity.new_invalid(conditions.POLES_LIE_ON_BOTH_SIDES_OF_INTERVAL)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        # at K1 = 2 and K2 = 1/2, f is (r + c - x)/((1 + x)*(2 - x))
        FormulaTestCase.value(params={"r": 0.5, "K1": 2.0, "K2": 0.5}, x=0.5, c=0.0, expected=0.0),
        FormulaTestCase.value(params={"r": 0.5, "K1": 2.0, "K2": 0.5}, x=0.0, c=0.0, expected=0.25),
        FormulaTestCase.value(params={"r": 0.5, "K1": 2.0, "K2": 0.5}, x=1.0, c=0.0, expected=-0.25),
        # c moves the root to r + c, and changes no pole
        FormulaTestCase.value(params={"r": 0.5, "K1": 2.0, "K2": 0.5}, x=0.75, c=0.25, expected=0.0),
        FormulaTestCase.value(params={"r": 0.5, "K1": 2.0, "K2": 0.5}, x=0.0, c=0.25, expected=0.375),
        FormulaTestCase.value(params={"r": 0.5, "K1": 2.0, "K2": 0.5}, x=1.0, c=0.25, expected=-0.125),
        # the pole lies so close to the upper bound that 1 - K2 rounds to 1
        FormulaTestCase.value(params={"r": 0.5, "K1": 2.0, "K2": 2.0**-60}, x=1.0, c=0.0, expected=-(2.0**58)),
        FormulaTestCase.invalid(params={"r": 0.0, "K1": 2.0, "K2": 0.5}),  # the root on a bound
        FormulaTestCase.invalid(params={"r": 1.0, "K1": 2.0, "K2": 0.5}),
        FormulaTestCase.invalid(params={"r": 2.0**-21, "K1": 2.0, "K2": 0.5}),  # the root too close to a bound
        FormulaTestCase.invalid(params={"r": 1.0 - 2.0**-21, "K1": 2.0, "K2": 0.5}),
        FormulaTestCase.invalid(params={"r": 0.5, "K1": 1.0, "K2": 0.5}),
        FormulaTestCase.invalid(params={"r": 0.5, "K1": 2.0, "K2": 0.0}),  # a pole on the upper bound
        FormulaTestCase.invalid(params={"r": 0.5, "K1": 2.0, "K2": 1.0}),
        FormulaTestCase.interval_bounds(params={"r": 0.5, "K1": 2.0, "K2": 0.5}, expected=(0.0, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class RachfordRiceEquationPresentation(FormulaPresentation, formula=RachfordRiceEquation):
    """This class declares what a reader sees of `RachfordRiceEquation`."""

    param_presentations = (
        ParamPresentation(
            "r",
            latex_symbol="r",
            meaning=(
                r"The location of the root at $\c = 0$: the share of the mixture that evaporates. The share $\tmp{z}$ "
                r"of the 1st component follows from $\param{r}$."
            ),
        ),
        ParamPresentation(
            "K1",
            latex_symbol="K_1",
            meaning=(
                r"The 1st component's share in the vapor divided by its share in the liquid. This component evaporates "
                r"more easily than the 2nd. The pole left of the interval lies at $-\frac{1}{\param{K1} - 1}$."
            ),
        ),
        ParamPresentation(
            "K2",
            latex_symbol="K_2",
            meaning=(
                r"The 2nd component's share in the vapor divided by its share in the liquid. The pole right of the "
                r"interval lies at $\frac{1}{1 - \param{K2}}$."
            ),
        ),
    )
    definitions = (
        (
            r"\tmp{z}",
            r"\frac{(1 + (\param{r} + \c) (\param{K1} - 1)) (1 - \param{K2})}{\param{K1} - \param{K2}}",
        ),
    )
    expression = (
        r"\frac{\tmp{z} (\param{K1} - 1)}{1 + \x (\param{K1} - 1)} "
        r"+ \frac{(1 - \tmp{z}) (\param{K2} - 1)}{1 + \x (\param{K2} - 1)}"
    )
    interval = "[0, 1]"
    summary = (
        "The Rachford-Rice equation for the share of a mixture that evaporates, with 1 root. The function always "
        "falls, and has a pole on each side of the interval."
    )
    notes = (
        r"Chemical engineers solve this equation for the share $\x$ of a mixture that evaporates. The equation is "
        r"usually written as $$\sum_i \frac{z_i (K_i - 1)}{1 + \x (K_i - 1)} = 0,$$ where $z_i$ is the share of "
        r"component $i$ in the mixture, and the constant $K_i$ is the component's share in the vapor divided by its "
        r"share in the liquid.",
        r"The mixture of this formula has 2 components, with the shares $\tmp{z}$ and $1 - \tmp{z}$.",
        r"The root lies at $\x = \param{r} + \c$. $\c$ changes the shares of the 2 components in the mixture, so each "
        r"$\c$ gives another curve, and both poles stay where they are, outside the interval. If $\c$ shifted the "
        r"curve instead, a pole just outside the interval would move into it.",
        offset_from_root_note(r"\param{r}"),
        r"$f$ is computed as $$-\frac{\Delta (\param{K1} - 1) (1 - \param{K2})}"
        r"{(1 + \x (\param{K1} - 1)) ((1 - \x) + \x \param{K2})},$$ because the 2 terms of the sum cancel next to the "
        r"root. The factor $(1 - \x) + \x \param{K2}$ equals $1 + \x (\param{K2} - 1)$, and keeps full precision next "
        r"to $\x = 1$ also for a small $\param{K2}$.",
    )
    effect_of_c = OtherEffectOfC(
        sentence="Changes the shares of the 2 components, which moves the root and leaves both poles in place."
    )
