"""This formula is the Cauchy density minus its value at the root, ``p(x - c) - p(r)``, with ``p(y) = 1/(1 + y^2)``."""

import math

from sunnbear._core.problems.catalog.c02_standard_function_families.c10_continuous_probability_densities.helpers import (  # noqa: E501
    DENSITY_PARAM_CONDITIONS,
    INTERVAL_AROUND_ROOT_LATEX,
    OFFSET_FROM_ROOT_NOTE,
    ROOT_AND_DISTANCE_PARAMS,
    interval_around_root,
    is_density_param_tuple_valid,
    offset_from_root,
)
from sunnbear._core.problems.core import EffectOfC, Formula, FormulaPresentation, FormulaTestCase, ParamRecipe

from .helpers import SYMMETRIC_DENSITY_NOTE, whole_line_recipes


class CauchyDensity(Formula):
    """`CauchyDensity` is ``p(x - c) - p(r)``, with ``p(y) = 1/(1 + y^2)``, the Cauchy density.

    The category's docstring describes the form and its parameters. The difference of the 2 values of ``p`` is
    rational, so with ``u = x - c - r`` from `offset_from_root` and ``y = r + u``, the formula computes it as 1
    fraction, ``-u*(2*r + u)/((1 + r^2)*(1 + y^2))``.
    """

    number = (2, 10, 1, 3)
    name = "Cauchy density"
    params = ROOT_AND_DISTANCE_PARAMS
    presentation = FormulaPresentation(
        definitions=(
            (r"\fn{p}(\x)", r"\frac{1}{1 + \x^2}"),
            (r"\tmp{u}", r"\x - \c - \param{r}"),
        ),
        expression=r"-\frac{\tmp{u} (2 \param{r} + \tmp{u})}{(1 + \param{r}^2) (1 + (\param{r} + \tmp{u})^2)}",
        interval=INTERVAL_AROUND_ROOT_LATEX,
        summary=(
            r"The Cauchy density, a bell with tails that fall as $1 / \x^2$, shifted down by its value at the root, "
            r"which lies on a flank."
        ),
        notes=(
            r"$\fn{p}$ is the density of the standard Cauchy distribution without its normalizing constant $1 / \pi$.",
            r"The expression equals $$\fn{p}(\x - \c) - \fn{p}(\param{r}),$$ as 1 fraction, which keeps full "
            r"precision next to the root, where $\tmp{u}$ is small.",
            OFFSET_FROM_ROOT_NOTE,
            SYMMETRIC_DENSITY_NOTE,
            r"The Cauchy density is Student's t density at $\nu = 1$; it has a formula of its own because a reader "
            r"looks for it by name.",
        ),
        param_conditions=DENSITY_PARAM_CONDITIONS,
    )
    effect_of_c = EffectOfC.SHIFTS_X

    @staticmethod
    def parametrized_fun(x: float, c: float, r: float, d1: float, d2: float) -> float:
        """Evaluate ``p(x - c) - p(r)`` as 1 fraction."""
        u = offset_from_root(x, c, r)
        y = r + u
        return -u * (2.0 * r + u) / ((1.0 + r * r) * (1.0 + y * y))

    def interval_bounds(self, r: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[r - d1*|r|, r + d2*|r|]``."""
        return interval_around_root(r, d1, d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the 2 recipes of the left flank."""
        return whole_line_recipes(n_tuples_left=(200, 300))

    def is_param_tuple_valid(self, r: float, d1: float, d2: float) -> bool:
        """Check the parameter conditions listed in the presentation's `param_conditions`."""
        return is_density_param_tuple_valid(
            self._compiled_formula(),
            (r, d1, d2),
            interval=self.interval_bounds(r, d1, d2),
            log_density_at_root=-math.log1p(r * r),
        )

    test_cases = (
        FormulaTestCase.value(params={"r": -1.5, "d1": 1.0, "d2": 0.5}, x=-1.0, c=0.5, expected=0.0),  # the root
        FormulaTestCase.value(params={"r": -1.0, "d1": 1.0, "d2": 1.5}, x=0.0, c=0.0, expected=0.5),  # p(0) - p(-1)
        # p(-3) - p(-1), with x - c = -3
        FormulaTestCase.value(params={"r": -1.0, "d1": 3.0, "d2": 1.5}, x=-2.5, c=0.5, expected=0.1 - 0.5, rtol=1e-14),
        FormulaTestCase.invalid(params={"r": -1.0, "d1": -0.5, "d2": 1.5}),  # d1 < 0
        FormulaTestCase.invalid(params={"r": -1.0, "d1": 1.0, "d2": 3.0}),  # the 2nd root, at 1, inside
        FormulaTestCase.interval_bounds(params={"r": -1.0, "d1": 1.0, "d2": 1.5}, expected=(-2.0, 0.5)),
    )
