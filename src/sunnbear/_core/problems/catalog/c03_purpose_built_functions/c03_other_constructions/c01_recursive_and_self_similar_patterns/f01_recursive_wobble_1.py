"""This formula adds a wobble to the line ``x - c`` at every step, each ``q`` times as small as the one before."""

from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamNotation,
    ParamProductGrid,
    ParamRecipe,
    ParamSubsetGrid,
    ParamTable,
    ParamTupleValidity,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY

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


class RecursiveWobble1(Formula):
    """`RecursiveWobble1` is ``g_n(x - c)`` on ``[-3, 3]``, with ``g_n`` the recursion of `apply_wobble_steps`.

    Step ``i`` turns the value ``u`` of the step before, or ``x - c`` at the first step, into ``w(s*u)/s``, with
    ``w(t) = t*(t - 1)*(t + 1)/(1 + t^2)`` and the scale ``s = q^(i-1)``. As a function of ``u``, ``w(s*u)/s`` has the 3
    roots ``-1/s``, 0 and ``1/s``.

    - ``n`` is the number of steps, an integer of at least 1.
    - ``q`` is the ratio between the scales of 2 steps in a row, at least 2. It decides how many roots a step adds:
      - A step with scale ``s`` is at most ``0.3/s`` high between its 3 roots. The next step has the scale ``q*s``, so
        it adds a root wherever the function passes ``1/(q*s)`` or ``-1/(q*s)``. Below ``q = 3.33``, that level is
        higher than ``0.3/s``, so the next step adds only 1 root on each side, outside the outermost root.
      - Above ``q = 4.24``, the function reaches that level between every 2 neighboring roots at every step, so each
        step splits every root into 3.
      - In between, only the earlier steps split every root.

    ``c`` shifts x, so the center of the pattern, which is a root for every ``n``, lies at ``x = c``.

    The first step's wobble has the roots -1, 0 and 1 for every ``q``, and the later steps add roots up to about
    1.73 from the center, so the interval ``[-3, 3]`` holds all roots.
    """

    number = (3, 3, 1, 1)
    name = "Recursive wobble 1"
    stable_id = "vmmc3xes"
    param_names = ("n", "q")
    param_conditions = (RecursiveWobbleParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, n: float, q: float) -> float:
        """Evaluate ``g_n(x - c)``."""
        return apply_wobble_steps(x - c, int(n), q)

    def interval_bounds(self, n: float, q: float) -> tuple[float, float]:
        """Return the interval ``[-3, 3]``."""
        return (-3.0, 3.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 4 recipes: 1 step, and more steps at a small, a medium and a large ``q``.

        - At ``n = 1`` the function does not depend on ``q``, so 1 tuple holds that case.
        - The small ``q`` lie below 3.33, where each step after the first adds only 1 root on each side. ``n`` ends at
          40, where the scale ``q^(n-1)`` reaches about 10^12 at ``q = 2``: beyond that scale, the wobbles are smaller
          than the solvers' tolerance.
        - A larger ``q`` reaches that scale in fewer steps, so the sweep of ``n`` ends earlier.
        """
        return (
            ParamTable(
                names=("n", "q"),
                rows=((1.0, 2.0),),
                summary=(
                    "The line gets a single wobble, which gives 3 roots and the easiest test problem of this formula."
                ),
            ),
            ParamSubsetGrid(
                axes=(ParamAxis("n", 2.0, 40.0, 1.0), ParamAxis("q", 2.0, 3.0, 0.05)),
                n_tuples=130,
                summary=(
                    f"{SLOWLY_SHRINKING_WOBBLES_SENTENCE} More wobbles are much harder, up to the "
                    "hardest test problems of this formula."
                ),
            ),
            ParamSubsetGrid(
                axes=(ParamAxis("n", 2.0, 12.0, 1.0), ParamAxis("q", 4.0, 10.0, 0.1)),
                n_tuples=143,
                summary=f"{FAST_SHRINKING_WOBBLES_SENTENCE} More wobbles are harder.",
            ),
            ParamProductGrid(
                axes=(ParamAxis("n", 2.0, 5.0, 1.0), ParamAxis("q", 1.0, 3.0, 0.2, ParamNotation.POW10)),
                summary=(
                    "The wobbles shrink very fast, so each one splits every root into 3 that lie ever closer together. "
                    "More wobbles are harder."
                ),
            ),
        )

    def check_param_tuple_validity(self, n: float, q: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        return check_recursive_wobble_param_tuple_validity(n, q)

    test_cases = (
        FormulaTestCase.value(params={"n": 1.0, "q": 2.0}, x=2.0, c=0.0, expected=1.2),  # w(2) = 6/5
        FormulaTestCase.value(params={"n": 1.0, "q": 2.0}, x=1.0, c=0.0, expected=0.0),  # an outer root
        FormulaTestCase.value(params={"n": 1.0, "q": 2.0}, x=0.75, c=0.25, expected=-0.3),  # w(1/2) = -3/10
        # g_1 = 6/5, and w(12/5)/2 = (12/5)*(119/25)/(169/25)/2 = 714/845
        FormulaTestCase.value(params={"n": 2.0, "q": 2.0}, x=2.0, c=0.0, expected=714.0 / 845.0, rtol=1e-14),
        FormulaTestCase.value(params={"n": 40.0, "q": 2.0}, x=0.5, c=0.5, expected=0.0),  # the center is a root
        FormulaTestCase.invalid(params={"n": 0.0, "q": 2.0}),
        FormulaTestCase.invalid(params={"n": 1.5, "q": 2.0}),
        FormulaTestCase.invalid(params={"n": 2.0, "q": 1.5}),
        FormulaTestCase.invalid(params={"n": 40.0, "q": 1000.0}),  # the scale 10^117 is too large
        FormulaTestCase.interval_bounds(params={"n": 2.0, "q": 2.0}, expected=(-3.0, 3.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class RecursiveWobble1Presentation(FormulaPresentation, formula=RecursiveWobble1):
    """This class declares what a reader sees of `RecursiveWobble1`."""

    param_presentations = RECURSIVE_WOBBLE_PARAM_PRESENTATIONS
    definitions = RECURSIVE_WOBBLE_STEP_DEFINITIONS
    expression = RECURSIVE_WOBBLE_EXPRESSION
    interval = "[-3, 3]"
    summary = (
        "A line that gets a wobble at every step, each smaller than the last, so that it has many roots, some of them "
        "too close together for a solver to resolve."
    )
    notes = RECURSIVE_WOBBLE_NOTES
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
