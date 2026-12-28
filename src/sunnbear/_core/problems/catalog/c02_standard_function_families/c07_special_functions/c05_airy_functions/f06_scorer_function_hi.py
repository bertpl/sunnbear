"""This formula is the Scorer function Hi minus its value at the root, ``Hi(u) - Hi(r)``."""

from sunnbear._core.problems.catalog.c02_standard_function_families.shift_or_stretch_helpers import (
    POSITION_SHIFTED_OR_STRETCHED_ABOUT_UPPER_BOUND_LATEX,
    SHIFT_OR_STRETCH_ABOUT_UPPER_BOUND_EFFECT_OF_C,
    position_and_offset_shifted_or_stretched_about_upper_bound,
    shifted_or_stretched_offset_from_root_note,
    stretch_about_upper_bound_note,
)
from sunnbear._core.problems.catalog.presentation_notes import root_moves_by_c_note
from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamConditionsEnum,
    ParamNotation,
    ParamRecipe,
    ParamSubsetGrid,
    ParamTupleValidity,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation
from sunnbear._core.utils.math_functions import scorer_hi_difference

from .parameter_limits import HIGHEST_X_WITH_SQUARABLE_VALUES


class ScorerFunctionHiParamConditions(ParamConditionsEnum):
    """`ScorerFunctionHiParamConditions` holds the conditions on the parameters of `ScorerFunctionHi`."""

    ROOT_IS_INSIDE_INTERVAL = r"$\param{a} < \param{r} < \param{b}$, so that the root lies inside the interval"
    FUNCTION_VALUES_ARE_SQUARABLE = (
        r"$\param{b} \le 64$, because some solvers square the function's values, which are about $3 \cdot 10^{147}$ "
        r"at 64, and further right these squares would soon overflow"
    )


class ScorerFunctionHi(Formula):
    """`ScorerFunctionHi` is ``Hi(u) - Hi(r)`` on ``[a, b]``.

    ``Hi`` solves ``y'' = x*y + 1/pi``. It is positive everywhere, and always rises: for ``x < 0`` slowly, like
    ``-1/(pi*x)``, and for ``x > 0`` faster than an exponential.

    - ``r`` is the root at ``c = 0``, which sets the level ``Hi(r)``.
    - ``a`` and ``b`` are the bounds of the interval, which holds the root.

    ``b`` is at most `HIGHEST_X_WITH_SQUARABLE_VALUES`. Some solvers square the function's values, and further right
    these values are so large that the squares would overflow.

    ``c`` moves the root to ``x = r + c``. ``u`` is ``x - c`` for ``c >= 0``. For ``c < 0``, ``u`` is x stretched about
    ``b``, because a shift could evaluate ``Hi`` so far right of ``b`` that ``Hi`` overflows.

    The formula computes the difference with `scorer_hi_difference`. Next to ``r``, that function sums the Taylor series
    of ``Hi`` about ``r``; for a large ``-r``, it subtracts 2 series in ``1/x`` term by term. In both cases, the
    difference does not cancel.

    References:
        - NIST Digital Library of Mathematical Functions, §9.12 for the Scorer functions. https://dlmf.nist.gov/9.12
    """

    number = (2, 7, 5, 6)
    name = "Scorer function Hi"
    stable_id = "zn1qj6j7"
    param_names = ("r", "a", "b")
    param_conditions = (ScorerFunctionHiParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, r: float, a: float, b: float) -> float:
        """Evaluate ``Hi(u) - Hi(r)``."""
        u, offset = position_and_offset_shifted_or_stretched_about_upper_bound(x, c, r, b)
        return scorer_hi_difference(u, offset, r)

    def interval_bounds(self, r: float, a: float, b: float) -> tuple[float, float]:
        """Return the interval ``[a, b]``."""
        return (a, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 4 recipes: 2 with a root left of 0, and 2 with a root on the growth.

        - Left of 0, up to far out on the slow rise: ``r`` from -2^30 to -1/4 and ``a`` from -2^40 to -4, with ``b``
          from 0 to 3.
        - Left of 0, with an interval that reaches far to the right, where ``Hi`` grows: the same ``r`` and ``a``, with
          ``b`` from 4 to 64.
        - On the growth: ``r`` from 0 to 64 and ``a`` from -8 to -1, with ``b`` from 4 to 64.
        - On the growth, with an interval that reaches far to the left, where ``Hi`` rises slowly: the same ``r`` and
          ``b``, with ``a`` from -2^40 to -16.

        ``r`` goes no lower than -2^30, because the test problems get easier from about -2^20 on: the distance
        from the root to the upper bound is then less extremely small compared with the interval's width.
        """
        r_left_of_0_axis = ParamAxis("r", -2.0, 30.0, 0.5, ParamNotation.NEG_POW2)
        r_on_growth_axis = ParamAxis("r", 0.0, 64.0, 1.0)
        a_up_to_minus_4_axis = ParamAxis("a", 2.0, 40.0, 0.5, ParamNotation.NEG_POW2)
        b_up_to_64_axis = ParamAxis("b", 4.0, 64.0, 4.0)
        return (
            ParamSubsetGrid(
                axes=(r_left_of_0_axis, a_up_to_minus_4_axis, ParamAxis("b", 0.0, 3.0, 1.0)),
                n_tuples=110,
                summary=(
                    "The root lies left of 0, up to extremely far out on the slow rise, where the function behaves "
                    "like -1/x, and the interval ends near 0. Wider intervals are harder, but a root extremely far out "
                    "is easier to find."
                ),
            ),
            ParamSubsetGrid(
                axes=(r_left_of_0_axis, a_up_to_minus_4_axis, b_up_to_64_axis),
                n_tuples=130,
                summary=(
                    "The root lies left of 0, up to extremely far out on the slow rise, and the interval also holds "
                    "the growth on the right, which is faster than any exponential. A root extremely far out is easier "
                    "to find."
                ),
            ),
            ParamSubsetGrid(
                axes=(r_on_growth_axis, ParamAxis("a", -8.0, -1.0, 1.0), b_up_to_64_axis),
                n_tuples=80,
                summary=(
                    "The root lies on the growth, up to where the function is extremely large, and the interval "
                    "starts near 0."
                ),
            ),
            ParamSubsetGrid(
                axes=(r_on_growth_axis, ParamAxis("a", 4.0, 40.0, 0.5, ParamNotation.NEG_POW2), b_up_to_64_axis),
                n_tuples=130,
                summary=(
                    "The root lies on the growth, and the interval also holds the slow rise, up to extremely far to "
                    "the left. Wider intervals are harder."
                ),
            ),
        )

    def check_param_tuple_validity(self, r: float, a: float, b: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = ScorerFunctionHiParamConditions
        if not a < r < b:
            return ParamTupleValidity.new_invalid(conditions.ROOT_IS_INSIDE_INTERVAL)
        elif not b <= HIGHEST_X_WITH_SQUARABLE_VALUES:
            return ParamTupleValidity.new_invalid(conditions.FUNCTION_VALUES_ARE_SQUARABLE)
        else:
            return ParamTupleValidity.new_valid()

    # the expected values other than 0 are mpmath's, at 40 digits
    test_cases = (
        FormulaTestCase.value(params={"r": 0.0, "a": -4.0, "b": 3.0}, x=0.0, c=0.0, expected=0.0),
        # Hi(1) - Hi(0)
        FormulaTestCase.value(params={"r": 0.0, "a": -4.0, "b": 3.0}, x=1.0, c=0.0, expected=0.5622540701784329),
        FormulaTestCase.value(params={"r": 0.0, "a": -4.0, "b": 3.0}, x=1.5, c=0.5, expected=0.5622540701784329),
        # c = -1 stretches x about b = 3 by the factor 3/4, so x = 1/3 is u = 1
        FormulaTestCase.value(params={"r": 0.0, "a": -4.0, "b": 3.0}, x=1.0 / 3.0, c=-1.0, expected=0.5622540701784329),
        # Hi(-2) - Hi(0)
        FormulaTestCase.value(params={"r": 0.0, "a": -4.0, "b": 3.0}, x=-2.0, c=0.0, expected=-0.2690020887225093),
        FormulaTestCase.invalid(params={"r": -4.0, "a": -4.0, "b": 3.0}),  # the root on the lower bound
        FormulaTestCase.invalid(params={"r": 3.0, "a": -4.0, "b": 3.0}),  # the root on the upper bound
        FormulaTestCase.invalid(params={"r": 0.0, "a": -4.0, "b": 65.0}),  # f is too large at the upper bound
        FormulaTestCase.interval_bounds(params={"r": 0.0, "a": -4.0, "b": 3.0}, expected=(-4.0, 3.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class ScorerFunctionHiPresentation(FormulaPresentation, formula=ScorerFunctionHi):
    """This class declares what a reader sees of `ScorerFunctionHi`."""

    param_presentations = (
        ParamPresentation("r", latex_symbol="r", meaning=r"The location of the root at $\c = 0$."),
        ParamPresentation("a", latex_symbol="a", meaning="The lower bound of the interval."),
        ParamPresentation("b", latex_symbol="b", meaning="The upper bound of the interval."),
    )
    definitions = (
        (
            r"\fn{\mathrm{Hi}}(\x)",
            r"\frac{1}{\pi} \int_0^{\infty} \exp\left(-\frac{t^3}{3} + \x t\right) \, dt",
        ),
        (r"\tmp{u}", POSITION_SHIFTED_OR_STRETCHED_ABOUT_UPPER_BOUND_LATEX),
    )
    expression = r"\fn{\mathrm{Hi}}(\tmp{u}) - \fn{\mathrm{Hi}}(\param{r})"
    interval = r"[\param{a}, \param{b}]"
    summary = (
        "The Scorer function Hi minus a level, with 1 root. The function is always positive and always rises: slowly "
        "on the left, where it behaves like -1/x, and faster than any exponential on the right."
    )
    notes = (
        r"$\fn{\mathrm{Hi}}$ is a solution of $y'' = \x y + \frac{1}{\pi}$.",
        root_moves_by_c_note(r"\param{r}"),
        stretch_about_upper_bound_note(r"\fn{\mathrm{Hi}}"),
        shifted_or_stretched_offset_from_root_note(),
        r"The formula computes the difference next to the root as a series in $\Delta$. For a root far to the left, it "
        r"subtracts 2 series in $\frac{1}{\x}$ term by term instead. Both ways keep full precision there.",
    )
    effect_of_c = SHIFT_OR_STRETCH_ABOUT_UPPER_BOUND_EFFECT_OF_C
