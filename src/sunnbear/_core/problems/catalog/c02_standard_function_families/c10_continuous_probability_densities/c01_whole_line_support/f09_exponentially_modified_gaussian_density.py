"""This formula is the exponentially modified Gaussian density minus its value at the root, ``p(x - c) - p(r)``."""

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
from sunnbear._core.utils.math_functions import normal_log_cdf, normal_log_cdf_ratio, normal_mills_ratio

from .helpers import whole_line_recipes

_LOG_SQRT_2PI = 0.5 * math.log(2.0 * math.pi)

# Below this y - lambda, `_log_density` writes Phi as the normal density times the Mills ratio, and leaves out the large
# terms of log p(y) that cancel.
_LOWEST_ARGUMENT_OF_PLAIN_LOG = -5.0


class ExponentiallyModifiedGaussianDensity(Formula):
    """`ExponentiallyModifiedGaussianDensity` is ``p(x - c) - p(r)``, with ``p`` the EMG density.

    ``p(y) = exp(lambda^2/2 - lambda*y)*Phi(y - lambda)`` is the density of a standard normal variable plus an
    exponential one of rate ``lambda``, at ``mu = 0`` and ``sigma = 1``, without its factor ``lambda``; ``Phi`` is the
    CDF of the standard normal distribution.

    The usual form, ``(lambda/2)*exp(...)*erfc(...)``, overflows: ``exp`` of a large argument times a tiny ``erfc``.

    The category's docstring describes the form and the other parameters. With ``u = x - c - r`` from
    `offset_from_root`, the formula computes ``p(r)*expm1(D)``, with
    ``D = -lambda*u + log(Phi(r + u - lambda)/Phi(r - lambda))``, whose 2nd term `normal_log_cdf_ratio` gives with full
    precision.
    """

    number = (2, 10, 1, 9)
    name = "Exponentially modified Gaussian density"
    params = (
        FormulaParam(
            "lambda_",
            latex_symbol=r"\lambda",
            meaning=(
                "The rate of the exponential variable added to a standard normal one: a long right tail for a small "
                "value, the normal density as it grows."
            ),
        ),
        *ROOT_AND_DISTANCE_PARAMS,
    )
    presentation = FormulaPresentation(
        definitions=(
            (r"\fn{\Phi}(\x)", r"\frac{1}{2} \operatorname{erfc}\left(-\frac{\x}{\sqrt{2}}\right)"),
            (r"\fn{p}(\x)", r"e^{\param{lambda_} (\param{lambda_} / 2 - \x)} \fn{\Phi}(\x - \param{lambda_})"),
            (r"\tmp{u}", r"\x - \c - \param{r}"),
            (
                r"\tmp{D}",
                r"-\param{lambda_} \tmp{u} + "
                r"\ln\left(\frac{\fn{\Phi}(\param{r} + \tmp{u} - \param{lambda_})}"
                r"{\fn{\Phi}(\param{r} - \param{lambda_})}\right)",
            ),
        ),
        expression=r"\fn{p}(\param{r}) \left(e^{\tmp{D}} - 1\right)",
        interval=INTERVAL_AROUND_ROOT_LATEX,
        summary=(
            r"The exponentially modified Gaussian density, a bell with a long exponential tail on the right, shifted "
            r"down by its value at the root, which lies on either flank."
        ),
        notes=(
            r"$\fn{\Phi}$ is the cumulative distribution function of the standard normal distribution, and "
            r"$\fn{p}$ the density of the sum of a standard normal and an exponential variable of rate "
            r"$\param{lambda_}$, without its factor $\param{lambda_}$.",
            LOG_RATIO_NOTE,
            OFFSET_FROM_ROOT_NOTE,
            r"The logarithm of the ratio of the 2 values of $\fn{\Phi}$ is computed with full precision next to the "
            r"root, also far in the left tail of $\fn{\Phi}$, where $\fn{\Phi}$ itself underflows; there, the large "
            r"terms of $\ln(\fn{p})$ that cancel are left out.",
            r"The rate $\param{lambda_}$, as statistics references write it; chromatography writes the time constant "
            r"$\tau = 1 / \param{lambda_}$.",
            r"The recipes split at the origin $\x - \c = 0$, not at the mode, which moves with $\param{lambda_}$.",
        ),
        param_conditions=(r"$\param{lambda_} > 0$", *DENSITY_PARAM_CONDITIONS),
    )
    effect_of_c = EffectOfC.SHIFTS_X

    @staticmethod
    def parametrized_fun(x: float, c: float, lambda_: float, r: float, d1: float, d2: float) -> float:
        """Evaluate ``p(x - c) - p(r)`` as ``p(r)*expm1(D)``."""
        u = offset_from_root(x, c, r)
        log_ratio = -lambda_ * u + normal_log_cdf_ratio(r - lambda_, u)
        return density_difference(_log_density(r, lambda_), _log_density(r + u, lambda_), log_ratio)

    def interval_bounds(self, lambda_: float, r: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[r - d1*|r|, r + d2*|r|]``."""
        return interval_around_root(r, d1, d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the 4 recipes of both flanks, with ``lambda_`` from 10^-2 to 10^1."""
        return whole_line_recipes(
            shape_axes=(ParamAxis("lambda_", -2.0, 1.0, 0.02, ParamNotation.POW10),),
            n_tuples_left=(200, 200),
            n_tuples_right=(200, 200),
            origin_name="the origin",
        )

    def is_param_tuple_valid(self, lambda_: float, r: float, d1: float, d2: float) -> bool:
        """Check the parameter conditions listed in the presentation's `param_conditions`."""
        if not lambda_ > 0.0:
            return False
        else:
            log_level = _log_density(r, lambda_)
            return is_density_param_tuple_valid(
                self._compiled_formula(),
                (lambda_, r, d1, d2),
                interval=self.interval_bounds(lambda_, r, d1, d2),
                log_level=log_level,
            )

    test_cases = (
        FormulaTestCase.value(params={"lambda_": 1.0, "r": -1.5, "d1": 1.0, "d2": 0.5}, x=-1.0, c=0.5, expected=0.0),
        # p(1) - p(-1) at lambda = 1: e^(-1/2)*Phi(0) - e^(3/2)*Phi(-2)
        FormulaTestCase.value(
            params={"lambda_": 1.0, "r": -1.0, "d1": 1.0, "d2": 1.5},
            x=1.5,
            c=0.5,
            expected=0.5 * math.exp(-0.5) - math.exp(1.5) * 0.5 * math.erfc(math.sqrt(2.0)),
            rtol=1e-13,
        ),
        FormulaTestCase.invalid(params={"lambda_": 0.0, "r": -1.0, "d1": 1.0, "d2": 1.5}),
        FormulaTestCase.invalid(params={"lambda_": 1.0, "r": -1.0, "d1": -0.5, "d2": 1.5}),  # d1 < 0
        FormulaTestCase.invalid(params={"lambda_": 1.0, "r": -1.0, "d1": 1.0, "d2": 6.0}),  # the 2nd root, inside
        FormulaTestCase.interval_bounds(params={"lambda_": 1.0, "r": -1.0, "d1": 1.0, "d2": 1.5}, expected=(-2.0, 0.5)),
    )


# ==================================================================================================
#  Helpers
# ==================================================================================================
# A module-level function, because numba cannot compile methods.
@numba.njit
def _log_density(y: float, lambda_: float) -> float:
    """Return ``log p(y) = lambda^2/2 - lambda*y + log Phi(y - lambda)``.

    Below ``w = y - lambda = -5``, ``Phi(w) = phi(w)*M(-w)``, with ``phi`` the normal density and ``M`` the Mills ratio,
    and the terms ``lambda^2/2 - lambda*y - w^2/2`` of the logarithm sum to ``-y^2/2``; the function writes that sum
    directly, because its large terms would cancel.
    """
    w = y - lambda_
    if w < _LOWEST_ARGUMENT_OF_PLAIN_LOG:
        return -0.5 * y * y - _LOG_SQRT_2PI + math.log(normal_mills_ratio(-w))
    else:
        return lambda_ * (0.5 * lambda_ - y) + normal_log_cdf(w)
