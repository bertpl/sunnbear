"""This formula repeats a wobble with 3 simple roots on the line ``x - c``, ``q`` times as small at every step."""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY

from .helpers import (
    NUMBER_OF_ROOTS_NOTE,
    RECURSIVE_WOBBLE_PARAM_CONDITIONS,
    RECURSIVE_WOBBLE_PARAM_PRESENTATIONS,
    apply_wobble_steps,
    is_recursive_wobble_param_tuple_valid,
    recursive_wobble_recipes,
)


class RecursiveWobble1(Formula):
    """`RecursiveWobble1` is ``g_n(x - c)`` on ``[-3, 3]``, with ``g_n`` the recursion of `apply_wobble_steps`.

    Step ``i`` replaces the line through 0 by ``w(s*u)/s``, with ``w(t) = t*(t - 1)*(t + 1)/(1 + t^2)`` and the scale
    ``s = q^(i-1)``, which has the 3 roots ``-1/s``, 0 and ``1/s``.

    - ``n`` is the number of steps, an integer of at least 1.
    - ``q`` is the ratio between the scales of 2 steps in a row, at least 2. It decides which roots a step splits:
      below 3.33 only the root at 0, above 4.24 every root.

    ``c`` shifts x, so the center of the pattern, which is a root for every ``n``, lies at ``x = c``.

    The first step's wobble has the roots -1, 0 and 1 for every ``q``, and the later steps move the outermost root to at
    most about 1.73, so the interval ``[-3, 3]`` holds all roots.
    """

    number = (3, 3, 1, 1)
    name = "Recursive wobble 1"
    param_names = ("n", "q")

    @staticmethod
    def parametrized_fun(x: float, c: float, n: float, q: float) -> float:
        """Evaluate ``g_n(x - c)``."""
        return apply_wobble_steps(x - c, int(n), q)

    def interval_bounds(self, n: float, q: float) -> tuple[float, float]:
        """Return the interval ``[-3, 3]``."""
        return (-3.0, 3.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the 4 recipes of `recursive_wobble_recipes`."""
        return recursive_wobble_recipes(highest_n_at_medium_q=12.0, highest_n_at_large_q=5.0)

    def is_param_tuple_valid(self, n: float, q: float) -> bool:
        """Check the parameter conditions listed in the presentation's `param_conditions`."""
        return is_recursive_wobble_param_tuple_valid(n, q)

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
    definitions = (
        (r"\fn{w}(\x)", r"\frac{\x (\x - 1) (\x + 1)}{1 + \x^2}"),
        (r"\fn{h}_i(\x)", r"\frac{\fn{w}(\param{q}^{i - 1} \, \x)}{\param{q}^{i - 1}}"),
    )
    expression = r"(\fn{h}_{\param{n}} \circ \cdots \circ \fn{h}_1)(\x - \c)"
    interval = "[-3, 3]"
    summary = (
        "A line that gets a wobble at every step, each smaller than the last, so that it has many roots, down to "
        "spacings that a solver cannot resolve."
    )
    notes = (
        r"Step $i$ applies $\fn{h}_i$. $\fn{w}$ has the roots $-1$, 0 and 1, and stays close to the line $\x$ away "
        r"from them.",
        NUMBER_OF_ROOTS_NOTE,
    )
    param_conditions = RECURSIVE_WOBBLE_PARAM_CONDITIONS
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
