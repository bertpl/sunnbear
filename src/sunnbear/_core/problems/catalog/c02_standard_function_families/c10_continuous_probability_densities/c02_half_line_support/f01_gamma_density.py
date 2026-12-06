"""This formula is the gamma density minus its value at the root, ``p(y) - p(r)``, with ``p(y) = y^(k - 1)*exp(-y)``."""

import math

import numba

from sunnbear._core.problems.catalog.c02_standard_function_families.c10_continuous_probability_densities.helpers import (  # noqa: E501
    DENSITY_PARAM_CONDITIONS,
    DOMAIN_AWARE_LOG_RATIO_NOTE,
    DOMAIN_AWARE_NOTE,
    DOMAIN_AWARE_OFFSET_NOTE,
    INTERVAL_AROUND_ROOT_LATEX,
    ROOT_AND_DISTANCE_PARAMS,
    SUPPORT_END_NOTE,
    SUPPORT_END_PARAM_CONDITIONS,
    density_difference,
    density_difference_off_support,
    domain_aware_position_and_offsets,
    interval_around_root,
    is_density_param_tuple_valid,
    log_position_ratio,
    power_limit_at_end,
)
from sunnbear._core.problems.core import (
    EffectOfC,
    Formula,
    FormulaParam,
    FormulaPresentation,
    FormulaTestCase,
    ParamAxis,
    ParamNotation,
    ParamRecipe,
)

from .helpers import HALF_LINE_POSITION_LATEX, half_line_recipes


class GammaDensity(Formula):
    """`GammaDensity` is ``p(y) - p(r)``, with ``p(y) = y^(k - 1)*exp(-y)``, the gamma density.

    ``k`` is the shape: next to the support's end, ``p`` behaves as ``y^(k - 1)``, a pole for ``k < 1``. The category's
    docstring describes the form and the other parameters.

    With ``y`` and ``u = y - r`` from `domain_aware_position_and_offsets`, the formula computes ``p(r)*expm1(D)``, with
    ``D = (k - 1)*log(y/r) - u``.
    """

    number = (2, 10, 2, 1)
    name = "Gamma density"
    params = (
        FormulaParam(
            "k",
            latex_symbol="k",
            meaning=(
                r"The shape: next to the support's end $\fn{p}$ behaves as $\x^{\param{k} - 1}$, a pole for "
                r"$\param{k} < 1$; the mode lies at $\param{k} - 1$ for $\param{k} > 1$."
            ),
        ),
        *ROOT_AND_DISTANCE_PARAMS,
    )
    presentation = FormulaPresentation(
        definitions=(
            (r"\fn{p}(\x)", r"\x^{\param{k} - 1} e^{-\x}"),
            (r"\tmp{y}", HALF_LINE_POSITION_LATEX),
            (r"\tmp{u}", r"\tmp{y} - \param{r}"),
            (r"\tmp{D}", r"(\param{k} - 1) \ln\left(1 + \frac{\tmp{u}}{\param{r}}\right) - \tmp{u}"),
        ),
        expression=r"\fn{p}(\param{r}) \left(e^{\tmp{D}} - 1\right)",
        interval=INTERVAL_AROUND_ROOT_LATEX,
        summary=(
            r"The gamma density, a pole, an exponential or a skewed bell by its shape, shifted down by its value at "
            r"the root."
        ),
        notes=(
            r"$\fn{p}$ is the density of the gamma distribution without its normalizing constant "
            r"$1 / \Gamma(\param{k})$.",
            DOMAIN_AWARE_LOG_RATIO_NOTE,
            DOMAIN_AWARE_NOTE,
            DOMAIN_AWARE_OFFSET_NOTE,
            SUPPORT_END_NOTE,
            r"Named cases on the axis of $\param{k}$: the exponential density at $\param{k} = 1$, and the Erlang "
            r"density at each integer $\param{k}$ that is a power of 2. The Erlang density adds no shape that a nearby "
            r"$\param{k}$ lacks, so it has no recipe of its own.",
        ),
        param_conditions=(r"$\param{k} > 0$", *DENSITY_PARAM_CONDITIONS, *SUPPORT_END_PARAM_CONDITIONS),
    )
    effect_of_c = EffectOfC.SHIFTS_X_DOMAIN_AWARE

    @staticmethod
    def parametrized_fun(x: float, c: float, k: float, r: float, d1: float, d2: float) -> float:
        """Evaluate ``p(y) - p(r)`` as ``p(r)*expm1(D)``, and at or past the support's end from the limit of ``p``."""
        y, _, u = domain_aware_position_and_offsets(x, c, r, math.inf)
        log_density_at_root = _log_density(r, k)
        if 0.0 < y < math.inf:
            log_ratio = (k - 1.0) * log_position_ratio(y, u, r) - u
            return density_difference(log_density_at_root, _log_density(y, k), log_ratio)
        else:
            # p tends to 0 at y = inf, which y reaches when x - c overflows
            return density_difference_off_support(y == 0.0, power_limit_at_end(k - 1.0), log_density_at_root)

    def interval_bounds(self, k: float, r: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[r - d1*r, r + d2*r]``."""
        return interval_around_root(r, d1, d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the 2 recipes, with the bound at the support's end and inside the support."""
        return half_line_recipes(
            shape_axes_at_end=(ParamAxis("k", 0.0, 5.0, 0.05, ParamNotation.POW2),),
            shape_axes_inside=(ParamAxis("k", -1.0, 5.0, 0.05, ParamNotation.POW2),),
            n_tuples_at_end=200,
            n_tuples_inside=200,
            highest_log10_r_at_end=1.5,
            reason_at_end=r"$\param{k}$ starts at 1, so that the density has no pole on the bound.",
        )

    def is_param_tuple_valid(self, k: float, r: float, d1: float, d2: float) -> bool:
        """Check the parameter conditions listed in the presentation's `param_conditions`."""
        if not k > 0.0:
            return False
        else:
            return is_density_param_tuple_valid(
                self._compiled_formula(),
                (k, r, d1, d2),
                interval=self.interval_bounds(k, r, d1, d2),
                log_density_at_root=_log_density(r, k),
                support=(0.0, math.inf),
                has_pole_at_lower_end=k < 1.0,
            )

    test_cases = (
        FormulaTestCase.value(params={"k": 2.0, "r": 1.5, "d1": 0.5, "d2": 1.0}, x=2.0, c=0.5, expected=0.0),  # root
        # p(3) - p(2) = 3*e^-3 - 2*e^-2, at c = 1, where y = x*r/(r + c) = 4.5*2/3
        FormulaTestCase.value(
            params={"k": 2.0, "r": 2.0, "d1": 0.5, "d2": 1.0},
            x=4.5,
            c=1.0,
            expected=3.0 * math.exp(-3.0) - 2.0 * math.exp(-2.0),
            rtol=1e-14,
        ),
        # p(3) - p(2) = 3*e^-3 - 2*e^-2, at c = -1, where y = x - c
        FormulaTestCase.value(
            params={"k": 2.0, "r": 2.0, "d1": 0.5, "d2": 1.0},
            x=2.0,
            c=-1.0,
            expected=3.0 * math.exp(-3.0) - 2.0 * math.exp(-2.0),
            rtol=1e-14,
        ),
        FormulaTestCase.invalid(params={"k": -1.0, "r": 1.0, "d1": 0.5, "d2": 0.5}),  # k <= 0
        FormulaTestCase.invalid(params={"k": 0.5, "r": 1.0, "d1": 1.0, "d2": 1.0}),  # the bound on the pole at 0
        FormulaTestCase.invalid(params={"k": 2.0, "r": 0.5, "d1": 0.5, "d2": 4.0}),  # the 2nd root, near 1.8, inside
        FormulaTestCase.invalid(params={"k": 2.0, "r": 1000.0, "d1": 0.1, "d2": 0.1}),  # the level, below 2^-1000
        FormulaTestCase.interval_bounds(params={"k": 2.0, "r": 1.0, "d1": 1.0, "d2": 1.5}, expected=(0.0, 2.5)),
    )


# ==================================================================================================
#  Helpers
# ==================================================================================================
# This function is module-level, because numba cannot compile methods.
@numba.njit
def _log_density(y: float, k: float) -> float:
    """Return ``log p(y) = (k - 1)*log(y) - y``, for ``y > 0``."""
    return (k - 1.0) * math.log(y) - y
