"""This formula is a step function that changes sign at ``x = c``, with steps of pseudo-random, log-uniform size."""

import math

from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamNotation,
    ParamRecipe,
    ParamSubsetGrid,
)
from sunnbear._core.problems.presentation import FormulaPresentation, OtherEffectOfC, ParamPresentation
from sunnbear._core.utils.math_functions import uniform_noise

# A cell, the x-values with the same ``floor(n*x)``, is 1 wide in ``n*x``. Up to this ``n``, float64 rounds ``n*x`` by
# less than 1/10.
_HIGHEST_N_CELLS_PER_UNIT = 1e15
# ``abs(f)`` lies within ``10^(-decades/2)`` and ``10^(decades/2)``, which stay far from underflow and overflow.
_HIGHEST_N_DECADES = 600.0


class LogUniformNoiseSteps(Formula):
    """`LogUniformNoiseSteps` is ``sign(x - c)*10^(decades*(h(k) - 1/2))`` with ``k = floor(n*x)``, on ``[-1, 1]``.

    ``h`` is `uniform_noise`, which gives every integer ``k`` its own fixed value in [0, 1). So ``abs(f)`` is constant
    on each cell of width ``1/n``, and over the cells its base-10 logarithm is spread evenly from ``-decades/2`` to
    ``decades/2``.

    A solver learns from the sign of f on which side of the sign change x lies, but the size of f does not depend on how
    far x is from the sign change. What the solver meets depends on ``n``:

    - at a small ``n``, the solver's bracket soon spans 2 cells only, on which f is a jump between 2 constants;
    - from about ``n = 10^12`` on, a cell is narrower than the smallest tolerance, so nearly every evaluation returns
      a different size.

    ``c`` moves the sign change, and leaves the cells and their sizes in place. At ``x = c``, f is positive, so it has
    no root, only a change of sign, which a bracketing solver finds as it finds a root.
    """

    number = (3, 2, 2, 1)
    name = "Log-uniform noise steps"
    param_names = ("n", "decades")

    @staticmethod
    def parametrized_fun(x: float, c: float, n: float, decades: float) -> float:
        """Evaluate the size of the cell that holds x, with the sign of ``x - c``, which counts as positive at 0."""
        k = float(math.floor(n * x))
        return math.copysign(10.0 ** (decades * (uniform_noise(k) - 0.5)), x - c)

    def interval_bounds(self, n: float, decades: float) -> tuple[float, float]:
        """Return the interval ``[-1, 1]``."""
        return (-1.0, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 2 recipes: 1 that sweeps both parameters widely, and 1 at very many cells and many decades.

        - The second recipe holds the hardest test problems: more cells and more decades both make f harder.
        - ``decades`` starts at 1, because at fewer decades f is close to a jump between 2 constants.
        """
        return (
            ParamSubsetGrid(
                axes=(
                    ParamAxis("n", 1.0, 14.0, 0.25, ParamNotation.POW10),
                    ParamAxis("decades", 0.0, 2.4, 0.2, ParamNotation.POW10),
                ),
                n_tuples=160,
                summary=(
                    r"Few to very many steps, few to many decades: $\param{n}$ from 10 to $10^{14}$, and "
                    r"$\param{decades}$ from 1 to $10^{2.4}$."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("n", 11.0, 14.0, 0.1, ParamNotation.POW10),
                    ParamAxis("decades", 1.0, 2.4, 0.1, ParamNotation.POW10),
                ),
                n_tuples=100,
                summary=(
                    r"Very many steps, many decades: $\param{n}$ from $10^{11}$ to $10^{14}$, and $\param{decades}$ "
                    r"from 10 to $10^{2.4}$."
                ),
            ),
        )

    def is_param_tuple_valid(self, n: float, decades: float) -> bool:
        """Check the parameter conditions listed in the presentation's `param_conditions`."""
        return 1.0 <= n <= _HIGHEST_N_CELLS_PER_UNIT and 0.0 < decades <= _HIGHEST_N_DECADES

    test_cases = (
        FormulaTestCase.value(
            params={"n": 4.0, "decades": 6.0}, x=0.3, c=0.0, expected=10.0 ** (6.0 * (uniform_noise(1.0) - 0.5))
        ),
        # The next 2 cases lie in the same cell, right and left of the sign change.
        FormulaTestCase.value(
            params={"n": 4.0, "decades": 6.0}, x=0.45, c=0.4, expected=10.0 ** (6.0 * (uniform_noise(1.0) - 0.5))
        ),
        FormulaTestCase.value(
            params={"n": 4.0, "decades": 6.0}, x=0.3, c=0.4, expected=-(10.0 ** (6.0 * (uniform_noise(1.0) - 0.5)))
        ),
        FormulaTestCase.value(
            params={"n": 4.0, "decades": 6.0}, x=-0.3, c=0.0, expected=-(10.0 ** (6.0 * (uniform_noise(-2.0) - 0.5)))
        ),
        FormulaTestCase.invalid(params={"n": 0.5, "decades": 1.0}),
        FormulaTestCase.invalid(params={"n": 1e16, "decades": 1.0}),
        FormulaTestCase.invalid(params={"n": 10.0, "decades": 0.0}),
        FormulaTestCase.invalid(params={"n": 10.0, "decades": 700.0}),
        FormulaTestCase.interval_bounds(params={"n": 4.0, "decades": 6.0}, expected=(-1.0, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class LogUniformNoiseStepsPresentation(FormulaPresentation, formula=LogUniformNoiseSteps):
    """This class declares what a reader sees of `LogUniformNoiseSteps`."""

    param_presentations = (
        ParamPresentation(
            "n", latex_symbol="n", meaning=r"The number of steps per unit of x, each $\frac{1}{\param{n}}$ wide."
        ),
        ParamPresentation("decades", latex_symbol="D", meaning=r"The number of decades that the sizes $|f|$ span."),
    )
    definitions = ((r"\tmp{k}", r"\left\lfloor \param{n} \x \right\rfloor"),)
    expression = (
        r"\operatorname{sgn}(\x - \c) \cdot 10^{\param{decades} \left(\operatorname{h}(\tmp{k}) - \frac{1}{2}\right)}"
    )
    interval = "[-1, 1]"
    summary = (
        "Steps of pseudo-random size that change sign once, without a root: the size of each step is log-uniform, and "
        "does not depend on how far the step is from the change of sign."
    )
    notes = (
        r"$\operatorname{h}(\tmp{k})$ is a pseudo-random number, uniform in $[0, 1)$, that depends only on the integer "
        r"$\tmp{k}$, so the function returns the same value at every evaluation of the same $\x$.",
    )
    param_conditions = (
        r"$1 \le \param{n} \le 10^{15}$",
        r"$0 < \param{decades} \le 600$, so that $f$ neither underflows nor overflows",
    )
    effect_of_c = OtherEffectOfC(sentence="Shifts the change of sign along the x-axis, and leaves the steps in place.")
