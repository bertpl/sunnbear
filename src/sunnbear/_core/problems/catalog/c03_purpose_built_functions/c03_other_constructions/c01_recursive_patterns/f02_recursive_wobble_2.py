"""This formula is recursive wobble 1 with a cube root in its last step, so that it is infinitely steep at each root."""

import numpy as np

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


class RecursiveWobble2(Formula):
    """`RecursiveWobble2` is ``v(s*g)/s`` on ``[-3, 3]``, with ``v(t) = cbrt(t*(t - 1)*(t + 1))`` and ``s = q^(n-1)``.

    ``g`` is ``g_(n-1)(x - c)``: the first ``n - 1`` steps are those of `RecursiveWobble1`, as `apply_wobble_steps`
    computes them, and the last step uses ``v``.

    ``v`` has the same roots as the ``w`` of `RecursiveWobble1`, so both formulas have the same roots at the same ``n``
    and ``q``. At each of them, this formula crosses 0 like a cube root.

    - ``n`` is the number of steps, an integer of at least 1.
    - ``q`` is the ratio between the scales of 2 steps in a row, at least 2.

    The cube root stands in the last step only. Next to a root of ``v``, ``v`` is infinitely steep, so with ``v`` in
    every step, the new roots would lie at about the cube of the intended distance, and from the 4th step on the wobbles
    would be too narrow for a solver to resolve.

    ``c`` shifts x, so the center of the pattern, which is a root for every ``n``, lies at ``x = c``.
    """

    number = (3, 3, 1, 2)
    name = "Recursive wobble 2"
    param_names = ("n", "q")

    @staticmethod
    def parametrized_fun(x: float, c: float, n: float, q: float) -> float:
        """Evaluate ``v(s*g)/s`` at ``g = g_(n-1)(x - c)`` and ``s = q^(n-1)``."""
        n_steps_before_last = int(n) - 1
        scale = q**n_steps_before_last
        t = scale * apply_wobble_steps(x - c, n_steps_before_last, q)
        return np.cbrt(t * (t - 1.0) * (t + 1.0)) / scale

    def interval_bounds(self, n: float, q: float) -> tuple[float, float]:
        """Return the interval ``[-3, 3]``."""
        return (-3.0, 3.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the 4 recipes of `recursive_wobble_recipes`.

        At a medium and a large ``q``, ``n`` ends at fewer steps than for `RecursiveWobble1`. With more steps, the cube
        root acts only within wobbles that the solvers do not resolve, and the test problem gives the same evaluation
        counts as that of `RecursiveWobble1`.
        """
        return recursive_wobble_recipes(highest_n_at_medium_q=8.0, highest_n_at_large_q=4.0)

    def is_param_tuple_valid(self, n: float, q: float) -> bool:
        """Check the parameter conditions listed in the presentation's `param_conditions`."""
        return is_recursive_wobble_param_tuple_valid(n, q)

    test_cases = (
        FormulaTestCase.value(params={"n": 1.0, "q": 2.0}, x=2.0, c=0.0, expected=6.0 ** (1.0 / 3.0)),  # v(2)
        FormulaTestCase.value(params={"n": 1.0, "q": 2.0}, x=1.0, c=0.0, expected=0.0),  # an outer root
        # v(1/2) = cbrt(-3/8)
        FormulaTestCase.value(params={"n": 1.0, "q": 2.0}, x=0.75, c=0.25, expected=-(0.375 ** (1.0 / 3.0))),
        # g_1 = 6/5, and v(12/5)/2 = cbrt((12/5)*(119/25))/2
        FormulaTestCase.value(
            params={"n": 2.0, "q": 2.0}, x=2.0, c=0.0, expected=0.5 * 11.424 ** (1.0 / 3.0), rtol=1e-14
        ),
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
class RecursiveWobble2Presentation(FormulaPresentation, formula=RecursiveWobble2):
    """This class declares what a reader sees of `RecursiveWobble2`."""

    param_presentations = RECURSIVE_WOBBLE_PARAM_PRESENTATIONS
    definitions = (
        (r"\fn{w}(\x)", r"\frac{\x (\x - 1) (\x + 1)}{1 + \x^2}"),
        (r"\fn{v}(\x)", r"\sqrt[3]{\x (\x - 1) (\x + 1)}"),
        (r"\fn{h}_i(\x)", r"\frac{\fn{w}(\param{q}^{i - 1} \, \x)}{\param{q}^{i - 1}}"),
        (r"\tmp{g}", r"(\fn{h}_{\param{n} - 1} \circ \cdots \circ \fn{h}_1)(\x - \c)"),
    )
    expression = r"\frac{\fn{v}(\param{q}^{\param{n} - 1} \, \tmp{g})}{\param{q}^{\param{n} - 1}}"
    interval = "[-3, 3]"
    summary = (
        "A line that gets a wobble at every step, each smaller than the last, and crosses 0 like a cube root at each "
        "of its many roots."
    )
    notes = (
        r"Step $i$ applies $\fn{h}_i$, and the last step has $\fn{v}$ in place of $\fn{w}$. At $\param{n} = 1$, the "
        r"last step is the only one, and $\tmp{g}$ is $\x - \c$.",
        r"$\fn{w}$ and $\fn{v}$ both have the roots $-1$, 0 and 1, and stay close to the line $\x$ away from them.",
        NUMBER_OF_ROOTS_NOTE,
        r"The cube root stands in the last step only: in every step, it would place the new roots so close together "
        r"that a solver could not resolve them from the 4th step on.",
    )
    param_conditions = RECURSIVE_WOBBLE_PARAM_CONDITIONS
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
