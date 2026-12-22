"""This module holds formula f1.99.4.1.2, the modified version of the published formula f1.4.1.2.

A change of formula f1.4.1.2 may need a matching change of this module.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe, ParamTable
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY


class ModifiedAtkinson1989Equation136(Formula):
    """This formula is the modified version of formula f1.4.1.2, from Atkinson (1989).

    The survey writes the source's function as ``x^3 - 3*x^2 + 3*x - 1``; the published intervals are `[0, 2]` (Figure
    1.1); `[0.998, 1.002]` (Figure 1.2).

    Equals `(x - 1)^3`. Chapter 1 evaluates it in single precision: Figure 1.1 graphs it on `[0, 2]`, where it looks
    smooth; at 640 points of `[0.998, 1.002]` the values form a band around 0 (Figure 1.2).

    The formula evaluates ``x**3``, equal to the published function at ``x + 1``, on the published interval shifted by
    -1, which lies around 0: ``[-1, 1]`` for ``[0, 2]``, and ``[-0.002, 0.002]`` for ``[0.998, 1.002]``.

    ``c`` shifts x by the rule of category 1, with ``c_scale`` the rounded width of the new interval.

    On ``[0, 2]``, the form ``x**3`` alone makes the test problem satisfy the benchmark suite inclusion conditions;
    the formula shifts that interval by -1 only so that both test problems share the form ``x**3``.

    The published test problem on ``[0.998, 1.002]`` does not satisfy the benchmark suite inclusion conditions, because
    its interval is narrow around the root at 1: the ratio of the interval's largest bound to its width, about 250, is
    above the conditions' limit of 100.

    The published test problem on ``[0, 2]``, and the published function evaluated at ``x + 1`` on either new interval,
    do not satisfy the conditions either, because the conditions require bisection to spend a fixed number of
    evaluations, and bisection stops early where a midpoint lands on an exact 0 of f.

    Near the root, the terms of the published form cancel, so that f is exactly 0 at many x-values within about 1e-5 of
    the root; ``x**3`` has no terms that cancel.

    On ``[-0.002, 0.002]``, the modification changes what the test problem tests: the source uses the interval
    ``[0.998, 1.002]`` to show the band of noise that rounding gives f around the root (Figure 1.2), and ``x**3`` has no
    such band. The published function evaluated at ``x + 1`` keeps the noise.
    """

    number = (1, 99, 4, 1, 2)
    name = "Equation (1.3.6)"
    stable_id = "tm5me91r"
    param_names = ("a", "b", "c_scale")

    @staticmethod
    def parametrized_fun(x: float, c: float, a: float, b: float, c_scale: float) -> float:
        """Evaluate the published function at ``x - c_scale*c + 1``, as ``(x - c_scale*c)**3``.

        Category 1 states the rule for ``c_scale``.
        """
        x = x - c_scale * c
        return x**3

    def interval_bounds(self, a: float, b: float, c_scale: float) -> tuple[float, float]:
        """Return the interval of the tuple, its parameters ``a`` and ``b``."""
        return (a, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the parameter values of the modified test problems."""
        return (
            ParamTable(
                names=("a", "b", "c_scale"),
                rows=(
                    (-1.0, 1.0, 1.0),
                    (-0.002, 0.002, 0.01),
                ),
                summary="The published intervals, shifted by $-1$.",
            ),
        )

    test_cases = (
        FormulaTestCase.interval_bounds(params={"a": -1.0, "b": 1.0, "c_scale": 1.0}, expected=(-1.0, 1.0)),
        FormulaTestCase.value(
            params={"a": -1.0, "b": 1.0, "c_scale": 1.0}, x=-0.4, c=0.5, expected=-0.7290000000000001
        ),
        FormulaTestCase.interval_bounds(params={"a": -0.002, "b": 0.002, "c_scale": 0.01}, expected=(-0.002, 0.002)),
        FormulaTestCase.value(params={"a": -0.002, "b": 0.002, "c_scale": 0.01}, x=-0.0008, c=0.1, expected=-5.832e-09),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class ModifiedAtkinson1989Equation136Presentation(FormulaPresentation, formula=ModifiedAtkinson1989Equation136):
    """This class declares what a reader sees of `ModifiedAtkinson1989Equation136`."""

    param_presentations = (
        ParamPresentation("a", latex_symbol="a"),
        ParamPresentation("b", latex_symbol="b"),
        ParamPresentation("c_scale", latex_symbol="s"),
    )
    location_in_publication = "Eq. (1.3.6)"
    definitions = ((r"\tmp{u}", r"\x - \param{c_scale} \c"),)
    expression = r"\tmp{u}^{3}"
    interval = r"[\param{a}, \param{b}]"
    summary = "A cube, which stays below $10^{-7}$ in magnitude across the narrow interval."
    notes = (
        (
            r"The expression is the published function, $\x^3 - 3 \x^2 + 3 \x - 1$, evaluated at $\x + "
            "1$ without the cancellation of its terms, on the published intervals shifted by $-1$."
        ),
        (
            "The intervals are shifted because the largest bound of the published interval $[0.998, "
            "1.002]$ is about 250 times its width, more than the benchmark suite inclusion conditions "
            "allow."
        ),
        (
            "This changes what the test problem tests on $[-0.002, 0.002]$: the source uses $[0.998, "
            "1.002]$ to show the published function's band of rounding noise around its root, and the "
            "expression has no such band."
        ),
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=lambda c_scale: c_scale)
