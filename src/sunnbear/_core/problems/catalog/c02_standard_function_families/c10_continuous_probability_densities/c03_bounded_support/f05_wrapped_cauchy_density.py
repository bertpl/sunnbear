"""This formula is the wrapped Cauchy density minus its value at the root, ``p(x - c) - p(r)``."""

import math

import numba

from sunnbear._core.problems.catalog.c02_standard_function_families.c10_continuous_probability_densities.helpers import (  # noqa: E501
    DENSITY_PARAM_CONDITIONS,
    INTERVAL_AROUND_ROOT_LATEX,
    OFFSET_FROM_ROOT_NOTE,
    ROOT_AND_DISTANCE_PARAMS,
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

from .helpers import PERIODIC_PARAM_CONDITION, is_periodic_root_and_interval_valid, periodic_recipes


class WrappedCauchyDensity(Formula):
    """`WrappedCauchyDensity` is ``p(x - c) - p(r)``, with ``p(y) = 1/(sinh(gamma/2)^2 + sin(y/2)^2)``.

    ``p`` is the wrapped Cauchy density, with its mode at 0. ``gamma`` is the scale of the Cauchy density that it wraps
    around the circle: a narrow peak when small, a flat wave when large. The category's docstring describes the form
    and the other parameters.

    The difference of the 2 values of ``p`` is a product, so with ``u = x - c - r`` from `offset_from_root` and
    ``y = r + u``, the formula computes it as ``-sin(u/2)*sin(r + u/2)*p(y)*p(r)``, from
    ``sin(r/2)^2 - sin(y/2)^2 = -sin(u/2)*sin(r + u/2)``, so that it keeps full precision next to the root, where ``u``
    is small.
    """

    number = (2, 10, 3, 5)
    name = "Wrapped Cauchy density"
    params = (
        FormulaParam(
            "gamma",
            latex_symbol=r"\gamma",
            meaning=r"The scale of the wrapped Cauchy density: a narrow peak when small, a flat wave when large.",
        ),
        *ROOT_AND_DISTANCE_PARAMS,
    )
    presentation = FormulaPresentation(
        definitions=(
            (r"\fn{p}(\x)", r"\frac{1}{\sinh^2(\param{gamma}/2) + \sin^2(\x/2)}"),
            (r"\tmp{u}", r"\x - \c - \param{r}"),
        ),
        expression=(
            r"-\sin\left(\frac{\tmp{u}}{2}\right) \sin\left(\param{r} + \frac{\tmp{u}}{2}\right) "
            r"\fn{p}(\param{r} + \tmp{u}) \fn{p}(\param{r})"
        ),
        interval=INTERVAL_AROUND_ROOT_LATEX,
        summary=(
            r"The wrapped Cauchy density, the Cauchy density wrapped around a circle, a periodic peak around its mode "
            r"at 0, shifted down by its value at the root, which lies on the falling flank."
        ),
        notes=(
            r"$\fn{p}$ is the density of the wrapped Cauchy distribution without its normalizing constant "
            r"$\sinh(\param{gamma}) / (4 \pi)$.",
            r"The expression equals $$\fn{p}(\x - \c) - \fn{p}(\param{r}),$$ as 1 product, which keeps full precision "
            r"next to the root, where $\tmp{u}$ is small.",
            OFFSET_FROM_ROOT_NOTE,
            r"A periodic density has no ends: $\c$ only shifts it.",
            r"The recipes split where the lower bound lies on the mode, $\x = 0$: the interval ends before the mode, "
            r"$\param{d1} \le 1$, or extends past it.",
            r"The wrapped Cauchy density's test problems lie close to those of the von Mises and Cauchy densities; "
            r"they stay in the catalog, because the selection of the benchmark suites handles near-duplicates.",
        ),
        param_conditions=(
            r"$\param{gamma} > 0$",
            r"$0 < \param{r} < \pi$, the root on the falling flank",
            PERIODIC_PARAM_CONDITION,
            *DENSITY_PARAM_CONDITIONS,
        ),
    )
    effect_of_c = EffectOfC.SHIFTS_X

    @staticmethod
    def parametrized_fun(x: float, c: float, gamma: float, r: float, d1: float, d2: float) -> float:
        """Evaluate ``p(x - c) - p(r)`` as 1 product."""
        u = offset_from_root(x, c, r)
        reciprocal_density_at_root = _reciprocal_density(r, gamma)
        reciprocal_density = _reciprocal_density(r + u, gamma)
        return -math.sin(0.5 * u) * math.sin(r + 0.5 * u) / (reciprocal_density * reciprocal_density_at_root)

    def interval_bounds(self, gamma: float, r: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[r - d1*|r|, r + d2*|r|]``."""
        return interval_around_root(r, d1, d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the 2 recipes: the interval before the mode, and past it."""
        return periodic_recipes(
            shape_axis=ParamAxis("gamma", -2.0, 0.0, 0.05, ParamNotation.POW10),
            n_tuples_before_mode=200,
            n_tuples_past_mode=200,
        )

    def is_param_tuple_valid(self, gamma: float, r: float, d1: float, d2: float) -> bool:
        """Check the parameter conditions listed in the presentation's `param_conditions`."""
        if not (gamma > 0.0 and is_periodic_root_and_interval_valid(r, d1, d2)):
            return False
        else:
            return is_density_param_tuple_valid(
                self._compiled_formula(),
                (gamma, r, d1, d2),
                interval=self.interval_bounds(gamma, r, d1, d2),
                log_density_at_root=-math.log(_reciprocal_density(r, gamma)),
            )

    # At gamma = 2*asinh(1), sinh(gamma/2)^2 = 1, so p(0) = 1, p(pi/2) = 2/3 and p(pi) = 1/2.
    test_cases = (
        # the root, at c = 0.5
        FormulaTestCase.value(params={"gamma": 0.5, "r": 1.5, "d1": 0.5, "d2": 0.5}, x=2.0, c=0.5, expected=0.0),
        # p(0) - p(pi/2) = 1 - 2/3
        FormulaTestCase.value(
            params={"gamma": 2.0 * math.asinh(1.0), "r": 0.5 * math.pi, "d1": 1.5, "d2": 0.5},
            x=0.0,
            c=0.0,
            expected=1.0 / 3.0,
            rtol=1e-14,
        ),
        # p(pi) - p(pi/2) = 1/2 - 2/3, with x - c = pi
        FormulaTestCase.value(
            params={"gamma": 2.0 * math.asinh(1.0), "r": 0.5 * math.pi, "d1": 0.5, "d2": 1.5},
            x=math.pi + 0.5,
            c=0.5,
            expected=-1.0 / 6.0,
            rtol=1e-14,
        ),
        FormulaTestCase.invalid(params={"gamma": 0.0, "r": 1.0, "d1": 0.5, "d2": 0.5}),
        FormulaTestCase.invalid(params={"gamma": 0.5, "r": 1.0, "d1": 2.5, "d2": 0.5}),  # the 2nd root, at -1, inside
        # the interval [0.5, 8], over 1 period, holds 3 roots, so f has opposite signs at its bounds
        FormulaTestCase.invalid(params={"gamma": 0.5, "r": 1.0, "d1": 0.5, "d2": 7.0}),
        FormulaTestCase.interval_bounds(params={"gamma": 0.5, "r": 1.0, "d1": 1.0, "d2": 1.5}, expected=(0.0, 2.5)),
    )


# ==================================================================================================
#  Helpers
# ==================================================================================================
# This function is module-level, because numba cannot compile methods.
@numba.njit
def _reciprocal_density(y: float, gamma: float) -> float:
    """Return ``1/p(y) = sinh(gamma/2)^2 + sin(y/2)^2``."""
    return math.sinh(0.5 * gamma) ** 2 + math.sin(0.5 * y) ** 2
