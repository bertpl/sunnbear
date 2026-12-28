"""This formula is a signed power of recursive wobble 1, so that the formula's roots are all steep or all flat."""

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
from sunnbear._core.utils.math_functions import HIGHEST_N_DECADES_OF_FUNCTION_VALUES, signed_power

from .helpers import (
    FAST_SHRINKING_WOBBLES_SENTENCE,
    RECURSIVE_WOBBLE_EXPRESSION,
    RECURSIVE_WOBBLE_NOTES,
    RECURSIVE_WOBBLE_PARAM_PRESENTATIONS,
    RECURSIVE_WOBBLE_STEP_DEFINITIONS,
    SLOWLY_SHRINKING_WOBBLES_SENTENCE,
    RecursiveWobbleParamConditions,
    apply_wobble_steps,
    check_recursive_wobble_param_tuple_validity,
)


class RecursiveWobble2ParamConditions(ParamConditionsEnum):
    """`RecursiveWobble2ParamConditions` holds the conditions on the parameters of `RecursiveWobble2`."""

    P_IS_POSITIVE_AND_FUNCTION_VALUE_RATIOS_ARE_IN_FLOAT_RANGE = (
        r"$0 < \param{p}$ and $\param{p} \log_{10}(w \, \param{q}^{\param{n}-1}) \le 300$, with $w$ the width of the "
        r"interval, so that the values of $f$ span at most about 300 decades"
    )
    P_IS_NOT_1 = r"$\param{p} \ne 1$"


class RecursiveWobble2(Formula):
    """`RecursiveWobble2` is ``sign(g)*abs(g)^p`` on ``[-3, 3]``, with ``g = g_n(x - c)`` as in `RecursiveWobble1`.

    `RecursiveWobble2` has the roots of `RecursiveWobble1` at the same ``n``, ``q`` and ``c``, and the power ``p`` sets
    how `RecursiveWobble2` crosses 0 at each of them:

    - for ``0 < p < 1``, its slope is infinite at every root;
    - for ``p > 1``, it is flat at every root;
    - ``p = 1`` would give `RecursiveWobble1` itself, so it is not a valid value.

    ``n`` and ``q`` are the parameters of `RecursiveWobble1`: the number of steps, an integer of at least 1, and the
    ratio between the scales of 2 steps in a row, at least 2.

    ``c`` shifts x, so the center of the pattern, which is a root for every ``n``, lies at ``x = c``.
    """

    number = (3, 3, 1, 2)
    name = "Recursive wobble 2"
    stable_id = "ltdteop3"
    param_names = ("n", "q", "p")
    param_conditions = (RecursiveWobbleParamConditions, RecursiveWobble2ParamConditions)

    @staticmethod
    def parametrized_fun(x: float, c: float, n: float, q: float, p: float) -> float:
        """Evaluate the signed power of ``g_n(x - c)``."""
        return signed_power(apply_wobble_steps(x - c, int(n), q), p)

    def interval_bounds(self, n: float, q: float, p: float) -> tuple[float, float]:
        """Return the interval ``[-3, 3]``."""
        return (-3.0, 3.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 3 recipes: 1 step, and more steps at a small and at a medium to large ``q``.

        - Every recipe sweeps ``p`` over the same values, below 1 for steep roots and above 1 for flat roots. The sweep
          passes ``p = 1``, which `check_param_tuple_validity` drops.
        - At ``n = 1`` the function does not depend on ``q``, so ``q`` has 1 value there.
        - At a medium to large ``q``, the wobbles fall below the solvers' tolerance after fewer steps than at a small
          ``q``, so ``n`` ends at 5 there and at 40 at a small ``q``.
        """
        p_axis = ParamAxis("p", -3.0, 4.0, 0.25, ParamNotation.POW2)
        return (
            ParamProductGrid(
                axes=(ParamAxis("n", 1.0, 1.0, 1.0), ParamAxis("q", 2.0, 2.0, 1.0), p_axis),
                summary=(
                    "A single wobble, with 3 roots that are all steep or all flat. Test problems get harder toward "
                    "both extremes, most of all toward the flattest roots."
                ),
            ),
            ParamSubsetGrid(
                axes=(ParamAxis("n", 2.0, 40.0, 1.0), ParamAxis("q", 2.0, 3.0, 0.05), p_axis),
                n_tuples=220,
                summary=(
                    f"{SLOWLY_SHRINKING_WOBBLES_SENTENCE} More wobbles make steep roots harder, but very flat "
                    "roots easier."
                ),
            ),
            ParamSubsetGrid(
                axes=(ParamAxis("n", 2.0, 5.0, 1.0), ParamAxis("q", 2.0, 10.0, 0.25, ParamNotation.POW2), p_axis),
                n_tuples=130,
                summary=(
                    f"{FAST_SHRINKING_WOBBLES_SENTENCE} The difficulty depends on how steep or flat the "
                    "roots are, and hardly on the number of wobbles."
                ),
            ),
        )

    def check_param_tuple_validity(self, n: float, q: float, p: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = RecursiveWobble2ParamConditions
        validity_of_n_and_q = check_recursive_wobble_param_tuple_validity(n, q)
        if not validity_of_n_and_q:
            return validity_of_n_and_q

        if p == 1.0:
            return ParamTupleValidity.new_invalid(conditions.P_IS_NOT_1)

        # A solver that divides 1 value of f by another, such as Ridders' method, overflows once 2 values lie more than
        # about 308 decades apart. So the values of f may span at most HIGHEST_N_DECADES_OF_FUNCTION_VALUES decades.
        # They span about p*log10((b - a)*q^(n-1)) decades, because:
        # - the largest abs(g) is at most b - a, the interval's width, while the center x = c lies on the interval;
        # - away from the roots, the smallest abs(g) is about 1/q^(n-1), the size of the last step's wobble;
        # - f = sign(g)*abs(g)^p multiplies the decades that g spans by p.
        a, b = self.interval_bounds(n, q, p)
        if not (p > 0.0 and p * math.log10((b - a) * q ** (n - 1.0)) <= HIGHEST_N_DECADES_OF_FUNCTION_VALUES):
            return ParamTupleValidity.new_invalid(conditions.P_IS_POSITIVE_AND_FUNCTION_VALUE_RATIOS_ARE_IN_FLOAT_RANGE)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(
            params={"n": 1.0, "q": 2.0, "p": 2.0}, x=2.0, c=0.0, expected=1.44, rtol=1e-14
        ),  # (6/5)^2
        FormulaTestCase.value(params={"n": 1.0, "q": 2.0, "p": 0.5}, x=1.0, c=0.0, expected=0.0),  # an outer root
        # g_1(1/2) = -3/10
        FormulaTestCase.value(params={"n": 1.0, "q": 2.0, "p": 2.0}, x=0.75, c=0.25, expected=-0.09, rtol=1e-14),
        # g_2(2) = 714/845
        FormulaTestCase.value(
            params={"n": 2.0, "q": 2.0, "p": 0.5}, x=2.0, c=0.0, expected=(714.0 / 845.0) ** 0.5, rtol=1e-14
        ),
        FormulaTestCase.value(
            params={"n": 40.0, "q": 2.0, "p": 0.5}, x=0.5, c=0.5, expected=0.0
        ),  # the center is a root
        FormulaTestCase.invalid(params={"n": 0.0, "q": 2.0, "p": 2.0}),
        FormulaTestCase.invalid(params={"n": 1.5, "q": 2.0, "p": 2.0}),
        FormulaTestCase.invalid(params={"n": 2.0, "q": 1.5, "p": 2.0}),
        FormulaTestCase.invalid(params={"n": 40.0, "q": 1000.0, "p": 2.0}),  # the scale 10^117 is too large
        FormulaTestCase.invalid(params={"n": 2.0, "q": 2.0, "p": 0.0}),
        FormulaTestCase.invalid(params={"n": 2.0, "q": 2.0, "p": 1.0}),  # p = 1 gives recursive wobble 1
        FormulaTestCase.invalid(params={"n": 2.0, "q": 2.0, "p": 400.0}),
        # The values of f span about 310 decades, more than `HIGHEST_N_DECADES_OF_FUNCTION_VALUES`.
        FormulaTestCase.invalid(params={"n": 40.0, "q": 3.0, "p": 16.0}),
        # The values of f span about 238 decades, below the limit, so this tuple is valid; the center is a root, so f is
        # 0 there.
        FormulaTestCase.value(params={"n": 31.0, "q": 2.95, "p": 16.0}, x=0.0, c=0.0, expected=0.0),
        FormulaTestCase.interval_bounds(params={"n": 2.0, "q": 2.0, "p": 2.0}, expected=(-3.0, 3.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class RecursiveWobble2Presentation(FormulaPresentation, formula=RecursiveWobble2):
    """This class declares what a reader sees of `RecursiveWobble2`."""

    param_presentations = (*RECURSIVE_WOBBLE_PARAM_PRESENTATIONS, ParamPresentation("p", latex_symbol="p"))
    definitions = RECURSIVE_WOBBLE_STEP_DEFINITIONS
    expression = rf"\signedpower{{\left[{RECURSIVE_WOBBLE_EXPRESSION}\right]}}{{\param{{p}}}}"
    interval = "[-3, 3]"
    summary = (
        r"Recursive wobble 1, a line that gets a smaller wobble at every step, raised to a power with its sign kept. "
        r"The power keeps the many roots of recursive wobble 1, and makes them all steep for $\param{p} < 1$ and all "
        r"flat for $\param{p} > 1$."
    )
    notes = (
        *RECURSIVE_WOBBLE_NOTES,
        r"$\param{p} = 1$ would give recursive wobble 1, so it is not a valid value.",
        r"The upper limit on $\param{p}$ keeps the values of $f$ within about 300 decades of each other, so that a "
        r"solver that divides 1 value of $f$ by another, such as Ridders' method, does not overflow.",
        r"Away from the roots, recursive wobble 1 is at most the width of the interval and at least about "
        r"$\param{q}^{1-\param{n}}$, the size of the last step's wobble.",
        r"The power multiplies the number of decades between the largest and the smallest value of recursive wobble 1 "
        r"by $\param{p}$.",
        r"Up to $\param{p} = 2^4$, the largest power in the recipes, $f$ underflows to 0 only next to each root, on a "
        r"band far narrower than the solvers' tolerance, so $f$ needs no tiny linear term there.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
