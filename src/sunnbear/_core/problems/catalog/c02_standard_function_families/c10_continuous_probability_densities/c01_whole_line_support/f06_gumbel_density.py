"""This formula is the Gumbel density minus its value at the root, ``p(x - c) - p(r)``."""

import math

from sunnbear._core.problems.catalog.c02_standard_function_families.c10_continuous_probability_densities.helpers import (  # noqa: E501
    DENSITY_PARAM_CONDITIONS,
    DISTANCE_FROM_ROOT_NOTE,
    LOG_RATIO_NOTE,
    ROOT_AND_BOUND_PARAMS,
    density_difference,
    distance_from_root,
    is_density_param_tuple_valid,
)
from sunnbear._core.problems.core import EffectOfC, Formula, FormulaPresentation, FormulaTestCase, ParamRecipe
from sunnbear._core.utils.math_functions import expm1_minus_argument

from .helpers import whole_line_recipes


class GumbelDensity(Formula):
    """`GumbelDensity` is ``p(x - c) - p(r)`` on ``[a, b]``, with ``p(y) = exp(-y - e^-y)``, the Gumbel density.

    The density falls doubly exponentially on the left and exponentially on the right of its mode at 0. The category's
    docstring describes the form and its parameters. With ``u = x - c - r`` from `distance_from_root`, the formula
    computes ``p(r)*expm1(D)``, with ``D = -u - e^-r*expm1(-u)`` written as
    ``u*expm1(-r) - e^-r*(expm1(-u) + u)``: next to the mode, the 2 linear terms of the 1st form cancel, and the 2nd
    form keeps full precision.
    """

    number = (2, 10, 1, 6)
    name = "Gumbel density"
    params = ROOT_AND_BOUND_PARAMS
    presentation = FormulaPresentation(
        definitions=(
            (r"\fn{p}(\x)", r"e^{-\x - e^{-\x}}"),
            (r"\tmp{u}", r"\x - \c - \param{r}"),
            (
                r"\tmp{D}",
                r"\tmp{u} \left(e^{-\param{r}} - 1\right) - e^{-\param{r}} \left(e^{-\tmp{u}} - 1 + \tmp{u}\right)",
            ),
        ),
        expression=r"\fn{p}(\param{r}) \left(e^{\tmp{D}} - 1\right)",
        interval=r"[\param{a}, \param{b}]",
        summary=(
            r"The Gumbel density, a skewed bell that falls doubly exponentially on the left and exponentially on the "
            r"right, shifted down by its value at the root, which lies on either flank."
        ),
        notes=(
            r"$\fn{p}$ is the density of the standard Gumbel distribution, which needs no normalizing constant.",
            LOG_RATIO_NOTE,
            DISTANCE_FROM_ROOT_NOTE,
            r"$\tmp{D}$ equals $-\tmp{u} - e^{-\param{r}} (e^{-\tmp{u}} - 1)$; next to the mode, its 2 linear terms "
            r"cancel, and the form of the expression keeps full precision.",
            r"Both flanks: the left one falls doubly exponentially, the right one exponentially.",
            r"On the left flank $\param{r}$ ends at $-10^{0.8}$: further out, the level $\fn{p}(\param{r})$ falls "
            r"below $2^{-1000}$.",
        ),
        param_conditions=DENSITY_PARAM_CONDITIONS,
    )
    effect_of_c = EffectOfC.SHIFTS_X

    @staticmethod
    def parametrized_fun(x: float, c: float, r: float, a: float, b: float) -> float:
        """Evaluate ``p(x - c) - p(r)`` as ``p(r)*expm1(D)``."""
        u = distance_from_root(x, c, r)
        y = r + u
        exp_minus_r = math.exp(-r)
        log_ratio = u * math.expm1(-r) - exp_minus_r * expm1_minus_argument(-u)
        return density_difference(-r - exp_minus_r, -y - math.exp(-y), log_ratio)

    def interval_bounds(self, r: float, a: float, b: float) -> tuple[float, float]:
        """Return the interval ``[a, b]``."""
        return (a, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the 4 recipes of both flanks, with ``|r|`` on the left flank up to 10^0.8.

        From ``r = -10^0.85`` on, the level ``p(r)`` lies below ``2^-1000``.
        """
        return whole_line_recipes(
            n_tuples_left=(200, 200), n_tuples_right=(300, 300), highest_log10_r_on_left_flank=0.8
        )

    def is_param_tuple_valid(self, r: float, a: float, b: float) -> bool:
        """Check the parameter conditions listed in the presentation's `param_conditions`."""
        return is_density_param_tuple_valid(self._compiled_formula(), (r, a, b), log_level=-r - math.exp(-r))

    test_cases = (
        FormulaTestCase.value(params={"r": -1.5, "a": -3.0, "b": -1.0}, x=-1.0, c=0.5, expected=0.0),  # the root
        # p(0) - p(1) = e^-1 - e^(-1 - e^-1)
        FormulaTestCase.value(
            params={"r": 1.0, "a": -0.5, "b": 3.0},
            x=0.0,
            c=0.0,
            expected=math.exp(-1.0) - math.exp(-1.0 - math.exp(-1.0)),
            rtol=1e-14,
        ),
        # p(-2) - p(-1), with x - c = -2
        FormulaTestCase.value(
            params={"r": -1.0, "a": -3.0, "b": 0.5},
            x=-1.5,
            c=0.5,
            expected=math.exp(2.0 - math.exp(2.0)) - math.exp(1.0 - math.exp(1.0)),
            rtol=1e-13,
        ),
        FormulaTestCase.invalid(params={"r": -1.0, "a": -0.5, "b": 0.5}),  # a > r
        FormulaTestCase.invalid(params={"r": -1.0, "a": -2.0, "b": 5.0}),  # the 2nd root, near 1.5, inside
        FormulaTestCase.invalid(params={"r": -7.0, "a": -8.0, "b": -6.0}),  # the level exp(7 - e^7), below 2^-1000
        FormulaTestCase.interval_bounds(params={"r": -1.0, "a": -2.0, "b": 0.5}, expected=(-2.0, 0.5)),
    )
