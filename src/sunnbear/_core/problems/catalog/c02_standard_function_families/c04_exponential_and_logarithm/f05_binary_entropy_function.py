"""This formula is the binary entropy function minus its value at the root, ``H(y) - H(1/2 - d)``."""

import math

from sunnbear._core.problems.catalog.c02_standard_function_families.shift_or_stretch_helpers import (
    position_in_two_ended_domain_latex,
    shifted_or_stretched_position_and_offsets,
    shifted_or_stretched_position_and_offsets_note,
    shifts_or_stretches_x_note,
)
from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamNotation,
    ParamProductGrid,
    ParamRecipe,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsOrStretchesX
from sunnbear._core.utils.math_functions import log_position_ratio


class BinaryEntropyFunction(Formula):
    """`BinaryEntropyFunction` is ``H(y) - H(r)`` on ``[a, 1/2]``, with ``r = 1/2 - d``.

    ``H(y) = -y*log(y) - (1 - y)*log(1 - y)`` is the uncertainty, in nats, of a coin flip that gives heads with the
    probability ``y``.

    ``H`` rises from 0 at ``y = 0``, where its slope is infinite, to its maximum ``log(2)`` at ``y = 1/2``, and falls
    back to 0 at ``y = 1``. The interval ends at the maximum, because the right half is the mirror image of the left
    half.

    - ``d`` is the distance from the root to the maximum, at ``c = 0``. The smaller ``d``, the flatter the function at
      the root.
    - ``a`` is the lower bound of the interval, from 0 up to the root.

    ``c`` moves the root to ``x = r + c``. ``y`` is x, stretched about 0 for ``c > 0`` and about 1 for ``c < 0``, so
    that neither end of the domain ``[0, 1]`` of ``H`` moves into the interval;
    `shifted_or_stretched_position_and_offsets` computes ``y``.

    With ``u = y - r``, the formula computes the difference as::

        u*log((1 - r)/r) - y*log(y/r) - (1 - y)*log((1 - y)/(1 - r))

    Every term is 0 at the root, so next to the root, the result has no rounding error of the size of ``H(r)``.

    References:
        - Shannon, C. E. (1948). A Mathematical Theory of Communication. Bell System Technical Journal, 27(3), 379-423.
          https://doi.org/10.1002/j.1538-7305.1948.tb01338.x
    """

    number = (2, 4, 5)
    name = "Binary entropy function"
    stable_id = "rpbr2lmn"
    param_names = ("d", "a")

    @staticmethod
    def parametrized_fun(x: float, c: float, d: float, a: float) -> float:
        """Evaluate ``H(y) - H(r)`` as a sum of 3 terms that are 0 at the root, and as ``-H(r)`` at ``y = 0``."""
        r = 0.5 - d
        y, one_minus_y, u = shifted_or_stretched_position_and_offsets(x, c, r, 1.0)
        if y == 0.0:
            return r * math.log(r) + (1.0 - r) * math.log1p(-r)
        else:
            return (
                u * math.log1p(2.0 * d / r)
                - y * log_position_ratio(y, u, r)
                - one_minus_y * log_position_ratio(one_minus_y, -u, 1.0 - r)
            )

    def interval_bounds(self, d: float, a: float) -> tuple[float, float]:
        """Return the interval ``[a, 1/2]``."""
        return (a, 0.5)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 2 recipes: roots next to the maximum, and roots further left, where ``H`` rises steeply.

        - Next to the maximum: ``d`` from 2^-19 to 2^-3, with the lower bound at 0 and at 0.3. The lower bound hardly
          changes the difficulty, so 2 values cover it.
        - Further left: ``d`` from 0.2 to 0.49, with the lower bound at 0.
        """
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("d", -19.0, -3.0, 0.25, ParamNotation.POW2),
                    ParamAxis("a", 0.0, 0.3, 0.3),
                ),
                summary=(
                    "The root lies left of the maximum, at a moderate to an extremely small distance. The closer the "
                    "root is to the maximum, the harder the test problems."
                ),
            ),
            ParamProductGrid(
                axes=(ParamAxis("d", 0.2, 0.49, 0.01), ParamAxis("a", 0.0, 0.0, 1.0)),
                summary=(
                    "The root lies where the function rises steeply, away from the maximum, and the interval starts at "
                    "0, where the slope is infinite."
                ),
            ),
        )

    def is_param_tuple_valid(self, d: float, a: float) -> bool:
        """Check the parameter conditions listed in the presentation's `param_conditions`."""
        return d > 0.0 and 0.0 <= a < 0.5 - d

    test_cases = (
        FormulaTestCase.value(params={"d": 0.25, "a": 0.0}, x=0.25, c=0.0, expected=0.0),
        # H(1/2) - H(1/4) = log(2) - (2*log(2) - 3/4*log(3))
        FormulaTestCase.value(
            params={"d": 0.25, "a": 0.0}, x=0.5, c=0.0, expected=0.75 * math.log(3.0) - math.log(2.0), rtol=1e-14
        ),
        # -H(1/4), at the end of the domain
        FormulaTestCase.value(
            params={"d": 0.25, "a": 0.0}, x=0.0, c=0.0, expected=0.75 * math.log(3.0) - 2.0 * math.log(2.0), rtol=1e-14
        ),
        # c = 1/4 stretches x about 0 by the factor 1/2, so x = 1/2 is y = 1/4, the root
        FormulaTestCase.value(params={"d": 0.25, "a": 0.0}, x=0.5, c=0.25, expected=0.0),
        # c = -1/8 stretches x about 1 by the factor 6/7, so x = 5/12 is y = 1/2, the maximum
        FormulaTestCase.value(
            params={"d": 0.25, "a": 0.0},
            x=5.0 / 12.0,
            c=-0.125,
            expected=0.75 * math.log(3.0) - math.log(2.0),
            rtol=1e-14,
        ),
        FormulaTestCase.invalid(params={"d": 0.0, "a": 0.0}),  # the root on the maximum
        FormulaTestCase.invalid(params={"d": 0.5, "a": 0.0}),  # the root at the end of the domain
        FormulaTestCase.invalid(params={"d": 0.25, "a": 0.25}),  # the root on the lower bound
        FormulaTestCase.invalid(params={"d": 0.25, "a": -0.1}),  # the lower bound outside the domain
        FormulaTestCase.interval_bounds(params={"d": 0.25, "a": 0.125}, expected=(0.125, 0.5)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class BinaryEntropyFunctionPresentation(FormulaPresentation, formula=BinaryEntropyFunction):
    """This class declares what a reader sees of `BinaryEntropyFunction`."""

    param_presentations = (
        ParamPresentation(
            "d", latex_symbol="d", meaning=r"The distance from the root to the maximum at $1/2$, at $\c = 0$."
        ),
        ParamPresentation("a", latex_symbol="a"),
    )
    definitions = (
        (r"\fn{H}(\x)", r"-\x \ln(\x) - (1 - \x) \ln(1 - \x)"),
        (r"\tmp{r}", r"\frac{1}{2} - \param{d}"),
        (r"\tmp{y}", position_in_two_ended_domain_latex("1", root_latex=r"\tmp{r}")),
        (r"\tmp{u}", r"\tmp{y} - \tmp{r}"),
    )
    expression = r"\fn{H}(\tmp{y}) - \fn{H}(\tmp{r})"
    interval = r"\left[\param{a}, \frac{1}{2}\right]"
    summary = (
        "The binary entropy function minus a level, with 1 root, on an interval that ends at its maximum. The "
        "function starts with an infinite slope at 0 and flattens toward the maximum."
    )
    notes = (
        r"$\fn{H}(\x)$ is the uncertainty of a coin flip that gives heads with the probability $\x$, from information "
        r"theory. With the logarithm to base 2, $\fn{H}(\x)$ would be in bits.",
        r"The interval ends at the maximum, because the right half of $\fn{H}$ is the mirror image of the left half.",
        shifts_or_stretches_x_note(root_latex=r"\tmp{r}"),
        r"The difference is computed as $$\tmp{u} \ln\left(\frac{1 - \tmp{r}}"
        r"{\tmp{r}}\right) - \tmp{y} \ln\left(\frac{\tmp{y}}{\tmp{r}}\right) - (1 - \tmp{y}) "
        r"\ln\left(\frac{1 - \tmp{y}}{1 - \tmp{r}}\right),$$ in which every term is 0 at the root.",
        shifted_or_stretched_position_and_offsets_note(root_latex=r"\tmp{r}"),
    )
    param_conditions = (
        r"$\param{d} > 0$, so that the root lies left of the maximum",
        r"$0 \le \param{a} < \frac{1}{2} - \param{d}$, so that the root lies inside the interval",
    )
    effect_of_c = ShiftsOrStretchesX()
