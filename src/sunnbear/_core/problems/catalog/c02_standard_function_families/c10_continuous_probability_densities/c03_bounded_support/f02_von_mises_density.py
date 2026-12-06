"""This formula is the von Mises density minus its value at the root, ``p(x - c) - p(r)``."""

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

from .helpers import PERIODIC_PARAM_CONDITION, is_periodic_root_and_interval_valid, periodic_recipes


class VonMisesDensity(Formula):
    """`VonMisesDensity` is ``p(x - c) - p(r)``, with ``p(y) = exp(kappa*(cos(y) - 1))``, the von Mises density.

    ``p`` takes its mode, 1, at 0. ``kappa`` is the concentration: a flat wave when small, a narrow bell around the
    mode when large. The category's docstring describes the form and the other parameters.

    With ``u = x - c - r`` from `offset_from_root`, the formula computes ``p(r)*expm1(D)``, with
    ``D = -2*kappa*sin(u/2)*sin(r + u/2)``, from ``cos(r + u) - cos(r) = -2*sin(u/2)*sin(r + u/2)``.
    """

    number = (2, 10, 3, 2)
    name = "Von Mises density"
    params = (
        FormulaParam(
            "kappa",
            latex_symbol=r"\kappa",
            meaning=r"The concentration: a flat wave when small, a narrow bell around the mode when large.",
        ),
        *ROOT_AND_DISTANCE_PARAMS,
    )
    presentation = FormulaPresentation(
        definitions=(
            (r"\fn{p}(\x)", r"e^{\param{kappa} (\cos(\x) - 1)}"),
            (r"\tmp{u}", r"\x - \c - \param{r}"),
            (
                r"\tmp{D}",
                r"-2 \param{kappa} \sin\left(\frac{\tmp{u}}{2}\right) \sin\left(\param{r} + \frac{\tmp{u}}{2}\right)",
            ),
        ),
        expression=r"\fn{p}(\param{r}) \left(e^{\tmp{D}} - 1\right)",
        interval=INTERVAL_AROUND_ROOT_LATEX,
        summary=(
            r"The von Mises density, a periodic bell around its mode at 0, shifted down by its value at the root, "
            r"which lies on the falling flank."
        ),
        notes=(
            r"$\fn{p}$ is the density of the von Mises distribution without its normalizing constant "
            r"$e^{\param{kappa}} / (2 \pi I_0(\param{kappa}))$, so that its mode is 1.",
            LOG_RATIO_NOTE,
            OFFSET_FROM_ROOT_NOTE,
            r"A periodic density has no ends: $\c$ only shifts it.",
            r"The recipes split where the lower bound lies on the mode, $\x = 0$: the interval ends before the mode, "
            r"$\param{d1} \le 1$, or extends past it.",
        ),
        param_conditions=(
            r"$\param{kappa} > 0$",
            r"$0 < \param{r} < \pi$, the root on the falling flank",
            PERIODIC_PARAM_CONDITION,
            *DENSITY_PARAM_CONDITIONS,
        ),
    )
    effect_of_c = EffectOfC.SHIFTS_X

    @staticmethod
    def parametrized_fun(x: float, c: float, kappa: float, r: float, d1: float, d2: float) -> float:
        """Evaluate ``p(x - c) - p(r)`` as ``p(r)*expm1(D)``."""
        u = offset_from_root(x, c, r)
        log_ratio = -2.0 * kappa * math.sin(0.5 * u) * math.sin(r + 0.5 * u)
        log_density = _log_density(r + u, kappa)
        return density_difference(_log_density(r, kappa), log_density, log_ratio)

    def interval_bounds(self, kappa: float, r: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[r - d1*|r|, r + d2*|r|]``."""
        return interval_around_root(r, d1, d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the 2 recipes: the interval before the mode, and past it."""
        return periodic_recipes(
            shape_axis=ParamAxis("kappa", 0.0, 2.5, 0.02, ParamNotation.POW10),
            n_tuples_before_mode=200,
            n_tuples_past_mode=200,
        )

    def is_param_tuple_valid(self, kappa: float, r: float, d1: float, d2: float) -> bool:
        """Check the parameter conditions listed in the presentation's `param_conditions`."""
        if not (kappa > 0.0 and is_periodic_root_and_interval_valid(r, d1, d2)):
            return False
        else:
            return is_density_param_tuple_valid(
                self._compiled_formula(),
                (kappa, r, d1, d2),
                interval=self.interval_bounds(kappa, r, d1, d2),
                log_density_at_root=_log_density(r, kappa),
            )

    test_cases = (
        # the root, at c = 0.5
        FormulaTestCase.value(params={"kappa": 2.0, "r": 1.5, "d1": 0.5, "d2": 0.5}, x=2.0, c=0.5, expected=0.0),
        # p(0) - p(pi/2) = 1 - exp(-kappa), at kappa = 2
        FormulaTestCase.value(
            params={"kappa": 2.0, "r": 0.5 * math.pi, "d1": 1.5, "d2": 0.5},
            x=0.0,
            c=0.0,
            expected=-math.expm1(-2.0),
            rtol=1e-14,
        ),
        # p(pi) - p(pi/2) = exp(-2*kappa) - exp(-kappa), at kappa = 2, with x - c = pi
        FormulaTestCase.value(
            params={"kappa": 2.0, "r": 0.5 * math.pi, "d1": 0.5, "d2": 1.5},
            x=math.pi + 0.5,
            c=0.5,
            expected=math.exp(-4.0) - math.exp(-2.0),
            rtol=1e-14,
        ),
        FormulaTestCase.invalid(params={"kappa": 0.0, "r": 1.0, "d1": 0.5, "d2": 0.5}),
        FormulaTestCase.invalid(params={"kappa": 2.0, "r": 1.0, "d1": 2.5, "d2": 0.5}),  # the 2nd root, at -1, inside
        # the interval [0.5, 8], over 1 period, holds 3 roots, so f has opposite signs at its bounds
        FormulaTestCase.invalid(params={"kappa": 2.0, "r": 1.0, "d1": 0.5, "d2": 7.0}),
        # the level exp(-2*kappa*sin(1.5)^2), below 2^-1000 at kappa = 1000
        FormulaTestCase.invalid(params={"kappa": 1000.0, "r": 3.0, "d1": 0.01, "d2": 0.01}),
        FormulaTestCase.interval_bounds(params={"kappa": 2.0, "r": 1.0, "d1": 1.0, "d2": 1.5}, expected=(0.0, 2.5)),
    )


# ==================================================================================================
#  Helpers
# ==================================================================================================
# This function is module-level, because numba cannot compile methods.
@numba.njit
def _log_density(y: float, kappa: float) -> float:
    """Return ``log p(y) = kappa*(cos(y) - 1)``, computed as ``-2*kappa*sin(y/2)^2``."""
    return -2.0 * kappa * math.sin(0.5 * y) ** 2
