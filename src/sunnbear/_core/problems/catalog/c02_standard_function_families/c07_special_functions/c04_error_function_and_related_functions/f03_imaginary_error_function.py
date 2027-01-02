"""This formula is the imaginary error function minus its value at the root, ``erfi(x - c) - erfi(r)``."""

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
from sunnbear._core.utils.math_functions import erfi_difference, offset_from_root


class ImaginaryErrorFunctionParamConditions(ParamConditionsEnum):
    """`ImaginaryErrorFunctionParamConditions` holds the conditions on the parameters of `ImaginaryErrorFunction`."""

    DISTANCES_ARE_POSITIVE = r"$\param{d1} > 0$ and $\param{d2} > 0$"


class ImaginaryErrorFunction(Formula):
    """`ImaginaryErrorFunction` is ``erfi(x - c) - erfi(r)`` on the interval ``[r - d1, r + d2]``.

    ``erfi(x)`` is ``2/sqrt(pi)`` times the integral of ``exp(t^2)`` over ``t`` from 0 to ``x``. It is odd and always
    rises: it is nearly a line around its zero at 0, and grows about as ``exp(x^2)/(sqrt(pi)*x)`` for a large ``x``.

    - ``r`` is the root at ``c = 0``.
    - ``d1`` and ``d2`` are the distances from the root to the lower and the upper bound.

    ``c`` shifts x, so the root lies at ``x = r + c``.

    The formula computes ``erfi(r + offset) - erfi(r)`` with `erfi_difference`, where ``offset = x - c - r``; next to
    the root, `erfi_difference` sums the Taylor series of ``erfi`` about ``r``, so that the difference does not cancel.

    References:
        - NIST Digital Library of Mathematical Functions, §7.2(ii), whose Dawson integral ``F(x)`` gives ``erfi(x)`` as
          ``2/sqrt(pi)*exp(x^2)*F(x)``. https://dlmf.nist.gov/7.2
    """

    number = (2, 7, 4, 3)
    name = "Imaginary error function"
    stable_id = "lsjuh0mv"
    param_names = ("r", "d1", "d2")
    param_conditions = (ImaginaryErrorFunctionParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, r: float, d1: float, d2: float) -> float:
        """Evaluate ``erfi(r + offset) - erfi(r)`` at ``offset = x - c - r``."""
        return erfi_difference(offset_from_root(x, c, r), r)

    def interval_bounds(self, r: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[r - d1, r + d2]``."""
        return (r - d1, r + d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 2 recipes: a root at the zero of erfi, and a root where erfi grows fast.

        - The zero: ``r = 0``, with both bounds at a distance of 1/16 to 16 from the root. ``erfi`` is nearly a line up
          to 1/16, and is about 1e110 at 16.
        - Where erfi grows fast: ``r`` from 1 to 8. The lower bound lies up to 16 from the root, so that it can lie far
          on the other side of the zero, and the upper bound up to 8, so that it is at most 16.
        """
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("r", 0.0, 0.0, 1.0),
                    ParamAxis("d1", -4.0, 4.0, 0.5, ParamNotation.POW2),
                    ParamAxis("d2", -4.0, 4.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=70,
                summary=(
                    "The root is the function's zero. Test problems get harder as the interval reaches further into "
                    "the fast growth on either side."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("r", 0.0, 3.0, 0.5, ParamNotation.POW2),
                    ParamAxis("d1", -4.0, 4.0, 0.5, ParamNotation.POW2),
                    ParamAxis("d2", -4.0, 3.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=200,
                summary=(
                    "The root lies on the function's growth. Test problems get harder the further out the root lies, "
                    "and the wider the interval is."
                ),
            ),
        )

    def check_param_tuple_validity(self, r: float, d1: float, d2: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = ImaginaryErrorFunctionParamConditions
        if not (d1 > 0.0 and d2 > 0.0):
            return ParamTupleValidity.new_invalid(conditions.DISTANCES_ARE_POSITIVE)
        else:
            return ParamTupleValidity.new_valid()

    # the expected values other than 0 are mpmath's, at 40 digits
    test_cases = (
        FormulaTestCase.value(params={"r": 0.0, "d1": 1.0, "d2": 4.0}, x=0.0, c=0.0, expected=0.0),
        FormulaTestCase.value(params={"r": 2.0, "d1": 1.0, "d2": 4.0}, x=2.5, c=0.5, expected=0.0),
        FormulaTestCase.value(params={"r": 0.0, "d1": 1.0, "d2": 4.0}, x=1.0, c=0.0, expected=1.6504257587975428),
        FormulaTestCase.value(params={"r": 2.0, "d1": 1.0, "d2": 4.0}, x=2.25, c=0.0, expected=27.17034772607838),
        FormulaTestCase.value(params={"r": 2.0, "d1": 4.0, "d2": 4.0}, x=-2.0, c=0.0, expected=-37.129604829151106),
        FormulaTestCase.invalid(params={"r": 0.0, "d1": 0.0, "d2": 1.0}),  # the root on a bound
        FormulaTestCase.invalid(params={"r": 0.0, "d1": 1.0, "d2": 0.0}),
        FormulaTestCase.interval_bounds(params={"r": 2.0, "d1": 1.0, "d2": 4.0}, expected=(1.0, 6.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class ImaginaryErrorFunctionPresentation(FormulaPresentation, formula=ImaginaryErrorFunction):
    """This class declares what a reader sees of `ImaginaryErrorFunction`."""

    param_presentations = (
        ParamPresentation("r", latex_symbol="r", meaning=r"The location of the root at $\c = 0$."),
        ParamPresentation("d1", latex_symbol="d_1", meaning="The distance from the root to the lower bound."),
        ParamPresentation("d2", latex_symbol="d_2", meaning="The distance from the root to the upper bound."),
    )
    expression = r"\operatorname{erfi}(\x - \c) - \operatorname{erfi}(\param{r})"
    interval = r"[\param{r} - \param{d1}, \param{r} + \param{d2}]"
    summary = (
        "The imaginary error function erfi minus a level, with 1 root: at its zero, or away from it. On both sides of "
        "the zero, the function's magnitude grows faster than an exponential."
    )
    notes = (
        r"$\operatorname{erfi}$ is the imaginary error function, $$\operatorname{erfi}(\x) = \frac{2}{\sqrt{\pi}} "
        r"\int_0^{\x} e^{t^2} \, dt.$$ It is odd, nearly a line around 0, and grows about as "
        r"$\frac{e^{\x^2}}{\sqrt{\pi} \x}$ for a large $\x$.",
        root_moves_by_c_note(r"\param{r}"),
        offset_from_root_note(r"\param{r}"),
        r"Next to the root, the formula sums the Taylor series of $\operatorname{erfi}$ about $\param{r}$ without its "
        r"constant term $\operatorname{erfi}(\param{r})$, so that it keeps full precision there.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
