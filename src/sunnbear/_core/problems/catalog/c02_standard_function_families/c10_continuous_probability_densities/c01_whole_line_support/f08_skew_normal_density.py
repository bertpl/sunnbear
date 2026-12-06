"""This formula is the skew normal density minus its value at the root, ``p(x - c) - p(r)``."""

import math

import numba

from sunnbear._core.problems.catalog.c02_standard_function_families.c10_continuous_probability_densities.helpers import (  # noqa: E501
    DENSITY_PARAM_CONDITIONS,
    INTERVAL_AROUND_ROOT_LATEX,
    LOG_RATIO_NOTE,
    OFFSET_FROM_ROOT_NOTE,
    ROOT_AND_DISTANCE_PARAMS,
    density_difference,
    interval_around_root,
    is_density_param_tuple_valid,
    offset_from_root,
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
from sunnbear._core.utils.math_functions import normal_log_cdf, normal_log_cdf_ratio

from .helpers import whole_line_recipes


class SkewNormalDensity(Formula):
    """`SkewNormalDensity` is ``p(x - c) - p(r)``, with ``p(y) = exp(-y^2/2)*Phi(alpha*y)``.

    ``Phi`` is the CDF of the standard normal distribution. ``alpha`` is the skewness: the normal density at 0, the
    half-normal density as it grows.

    The category's docstring describes the form and the other parameters. With
    ``u = x - c - r`` from `offset_from_root`, the formula computes ``p(r)*expm1(D)``, with
    ``D = -u*(2*r + u)/2 + log(Phi(alpha*(r + u))/Phi(alpha*r))``, whose 2nd term `normal_log_cdf_ratio` gives with
    full precision.
    """

    number = (2, 10, 1, 8)
    name = "Skew normal density"
    params = (
        FormulaParam(
            "alpha",
            latex_symbol=r"\alpha",
            meaning="The skewness: the normal density at 0, the half-normal density as it grows.",
        ),
        *ROOT_AND_DISTANCE_PARAMS,
    )
    presentation = FormulaPresentation(
        definitions=(
            (r"\fn{\Phi}(\x)", r"\frac{1}{2} \operatorname{erfc}\left(-\frac{\x}{\sqrt{2}}\right)"),
            (r"\fn{p}(\x)", r"e^{-\x^2/2} \fn{\Phi}(\param{alpha} \x)"),
            (r"\tmp{u}", r"\x - \c - \param{r}"),
            (
                r"\tmp{D}",
                r"-\frac{1}{2} \tmp{u} (2 \param{r} + \tmp{u}) + "
                r"\ln\left(\frac{\fn{\Phi}(\param{alpha} (\param{r} + \tmp{u}))}"
                r"{\fn{\Phi}(\param{alpha} \param{r})}\right)",
            ),
        ),
        expression=r"\fn{p}(\param{r}) \left(e^{\tmp{D}} - 1\right)",
        interval=INTERVAL_AROUND_ROOT_LATEX,
        summary=(
            r"The skew normal density, a Gaussian bell skewed to the right, shifted down by its value at the root, "
            r"which lies on either flank."
        ),
        notes=(
            r"$\fn{\Phi}$ is the cumulative distribution function of the standard normal distribution, and "
            r"$\fn{p}$ the density of the skew normal distribution without its normalizing constant 2 / "
            r"$\sqrt{2 \pi}$.",
            LOG_RATIO_NOTE,
            OFFSET_FROM_ROOT_NOTE,
            r"The logarithm of the ratio of the 2 values of $\fn{\Phi}$ is computed with full precision next to the "
            r"root, also far in the left tail of $\fn{\Phi}$, where $\fn{\Phi}$ itself underflows.",
            r"The normal density, at $\param{alpha} = 0$, is not on the logarithmic axis of $\param{alpha}$; it has "
            r"a formula of its own.",
            r"The recipes split at the origin $\x - \c = 0$, where a distance of 1 puts a bound, not at the mode, "
            r"which moves with $\param{alpha}$.",
            r"$\param{alpha}$ ends at $10^{1.5}$, where the left flank's level falls below $2^{-1000}$ for most "
            r"$\param{r}$.",
        ),
        param_conditions=DENSITY_PARAM_CONDITIONS,
    )
    effect_of_c = EffectOfC.SHIFTS_X

    @staticmethod
    def parametrized_fun(x: float, c: float, alpha: float, r: float, d1: float, d2: float) -> float:
        """Evaluate ``p(x - c) - p(r)`` as ``p(r)*expm1(D)``."""
        u = offset_from_root(x, c, r)
        log_ratio = -0.5 * u * (2.0 * r + u) + normal_log_cdf_ratio(alpha * r, alpha * u)
        return density_difference(_log_density(r, alpha), _log_density(r + u, alpha), log_ratio)

    def interval_bounds(self, alpha: float, r: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[r - d1*|r|, r + d2*|r|]``."""
        return interval_around_root(r, d1, d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the 4 recipes of both flanks."""
        return whole_line_recipes(
            shape_axes=(ParamAxis("alpha", -1.0, 1.5, 0.02, ParamNotation.POW10),),
            n_tuples_left=(200, 200),
            n_tuples_right=(200, 200),
            origin_name="the origin",
        )

    def is_param_tuple_valid(self, alpha: float, r: float, d1: float, d2: float) -> bool:
        """Check the parameter conditions listed in the presentation's `param_conditions`."""
        log_density_at_root = _log_density(r, alpha)
        return is_density_param_tuple_valid(
            self._compiled_formula(),
            (alpha, r, d1, d2),
            interval=self.interval_bounds(alpha, r, d1, d2),
            log_density_at_root=log_density_at_root,
        )

    test_cases = (
        FormulaTestCase.value(params={"alpha": 2.0, "r": -1.5, "d1": 1.0, "d2": 0.5}, x=-1.0, c=0.5, expected=0.0),
        # p(0) - p(-1) at alpha = 0, the normal density: 1/2 - e^(-1/2)/2
        FormulaTestCase.value(
            params={"alpha": 0.0, "r": -1.0, "d1": 1.0, "d2": 1.5},
            x=0.0,
            c=0.0,
            expected=-0.5 * math.expm1(-0.5),
            rtol=1e-14,
        ),
        # p(1) - p(-1) at alpha = 1: e^(-1/2)*(Phi(1) - Phi(-1)), with x - c = 1
        FormulaTestCase.value(
            params={"alpha": 1.0, "r": -1.0, "d1": 1.0, "d2": 1.5},
            x=1.5,
            c=0.5,
            expected=math.exp(-0.5) * math.erf(math.sqrt(0.5)),
            rtol=1e-14,
        ),
        FormulaTestCase.invalid(params={"alpha": 2.0, "r": -1.0, "d1": -0.5, "d2": 1.5}),  # d1 < 0
        FormulaTestCase.invalid(params={"alpha": 0.0, "r": -1.0, "d1": 1.0, "d2": 3.0}),  # the 2nd root, at 1, inside
        FormulaTestCase.interval_bounds(params={"alpha": 2.0, "r": -1.0, "d1": 1.0, "d2": 1.5}, expected=(-2.0, 0.5)),
    )


# ==================================================================================================
#  Helpers
# ==================================================================================================
# This function is module-level, because numba cannot compile methods.
@numba.njit
def _log_density(y: float, alpha: float) -> float:
    """Return ``log p(y) = -y^2/2 + log Phi(alpha*y)``, also where ``Phi(alpha*y)`` underflows."""
    return -0.5 * y * y + normal_log_cdf(alpha * y)
