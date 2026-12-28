"""This formula is the von Mises density minus its value at the root, ``p(x - c) - p(r)``."""

import math

from sunnbear._core.problems.catalog.c02_standard_function_families.distribution_formula_helpers import (
    INTERVAL_AROUND_ROOT_LATEX,
    OFFSET_FROM_ROOT_NOTE,
    ROOT_AND_DISTANCE_PARAM_NAMES,
    ROOT_AND_DISTANCE_PARAM_PRESENTATIONS,
    ROOT_MOVES_BY_C_NOTE,
    DensityParamConditions,
    PeriodicDensityParamConditions,
    check_density_param_tuple_validity,
    density_difference,
    interval_around_root,
    log_density_ratio_note,
)
from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamConditionsEnum,
    ParamNotation,
    ParamRecipe,
    ParamTupleValidity,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY
from sunnbear._core.utils.math_functions import offset_from_root, von_mises_log_density, von_mises_log_density_ratio

from .helpers import periodic_recipes


class VonMisesDensityParamConditions(ParamConditionsEnum):
    """`VonMisesDensityParamConditions` holds the conditions on the parameters of `VonMisesDensity`."""

    KAPPA_IS_POSITIVE = r"$\param{kappa} > 0$"


class VonMisesDensity(Formula):
    """`VonMisesDensity` is ``p(x - c) - p(r)``, with ``p(u) = exp(kappa*(cos(u) - 1))``, the von Mises density.

    ``p`` takes its mode, 1, at 0. ``kappa`` is the concentration: a flat wave when small, a narrow bell around the
    mode when large. The category's docstring describes the form and the other parameters.
    """

    number = (2, 8, 3, 2)
    name = "Von Mises density"
    stable_id = "wcc0egrq"
    param_names = ("kappa", *ROOT_AND_DISTANCE_PARAM_NAMES)
    param_conditions = (VonMisesDensityParamConditions, PeriodicDensityParamConditions, DensityParamConditions)

    @staticmethod
    def parametrized_fun(x: float, c: float, kappa: float, r: float, d1: float, d2: float) -> float:
        """Evaluate ``p(x - c) - p(r)`` as ``p(r)*expm1(D)``."""
        offset = offset_from_root(x, c, r)
        return density_difference(
            von_mises_log_density(r, kappa),
            von_mises_log_density(r + offset, kappa),
            von_mises_log_density_ratio(offset, r, kappa),
        )

    def interval_bounds(self, kappa: float, r: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[r - d1*|r|, r + d2*|r|]``."""
        return interval_around_root(r, d1, d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the 2 recipes: the interval before the mode, and past it."""
        return periodic_recipes(
            shape_axis=ParamAxis("kappa", 0.0, 2.5, 0.02, ParamNotation.POW10),
            n_tuples_before_mode=200,
            n_tuples_past_mode=350,
            remark="The hardest test problems have a narrow peak and a root far from it.",
        )

    def check_param_tuple_validity(self, kappa: float, r: float, d1: float, d2: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = VonMisesDensityParamConditions
        if not kappa > 0.0:
            return ParamTupleValidity.invalid(conditions.KAPPA_IS_POSITIVE)
        elif not 0.0 < r < math.pi:
            return ParamTupleValidity.invalid(PeriodicDensityParamConditions.ROOT_LIES_ON_FALLING_FLANK)
        elif not (d1 + d2) * r < math.tau:
            return ParamTupleValidity.invalid(PeriodicDensityParamConditions.INTERVAL_IS_SHORTER_THAN_PERIOD)
        else:
            return check_density_param_tuple_validity(
                self._compiled_formula(),
                (kappa, r, d1, d2),
                interval=self.interval_bounds(kappa, r, d1, d2),
                log_density_at_root=von_mises_log_density(r, kappa),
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
        FormulaTestCase.invalid(params={"kappa": 2.0, "r": 4.0, "d1": 0.5, "d2": 0.5}),  # r > pi
        FormulaTestCase.invalid(params={"kappa": 2.0, "r": 1.5, "d1": 0.0, "d2": 0.5}),  # d1 <= 0
        FormulaTestCase.interval_bounds(params={"kappa": 2.0, "r": 1.0, "d1": 1.0, "d2": 1.5}, expected=(0.0, 2.5)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class VonMisesDensityPresentation(FormulaPresentation, formula=VonMisesDensity):
    """This class declares what a reader sees of `VonMisesDensity`."""

    param_presentations = (
        ParamPresentation(
            "kappa",
            latex_symbol=r"\kappa",
            meaning=r"The concentration: a flat wave when small, a narrow bell around the mode when large.",
        ),
        *ROOT_AND_DISTANCE_PARAM_PRESENTATIONS,
    )
    definitions = ((r"\fn{p}(\x)", r"e^{\param{kappa} (\cos(\x) - 1)}"),)
    expression = r"\fn{p}(\x - \c) - \fn{p}(\param{r})"
    interval = INTERVAL_AROUND_ROOT_LATEX
    summary = (
        r"The von Mises density, a periodic bell around its mode at 0, shifted down by its value at the root, "
        r"which lies on the falling flank."
    )
    notes = (
        r"$\fn{p}$ is the density of the von Mises distribution without its normalizing constant $e^{\param{kappa}} / "
        r"(2 \pi I_0(\param{kappa}))$, so that its mode is 1.",
        ROOT_MOVES_BY_C_NOTE,
        log_density_ratio_note(
            r"-2 \param{kappa} \sin\left(\frac{\Delta}{2}\right) \sin\left(\param{r} + \frac{\Delta}{2}\right)"
        ),
        OFFSET_FROM_ROOT_NOTE,
        r"A periodic density has no ends: $\c$ only shifts it.",
        r"The recipes split where the lower bound lies on the mode, $\x = 0$: the interval ends before the mode, "
        r"$\param{d1} \le 1$, or extends past it.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
