"""This formula is the wrapped Cauchy density minus its value at the root, ``p(x - c) - p(r)``."""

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
    interval_around_root,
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
from sunnbear._core.utils.math_functions import (
    offset_from_root,
    wrapped_cauchy_density_difference,
    wrapped_cauchy_log_density,
)

from .helpers import periodic_recipes


class WrappedCauchyDensityParamConditions(ParamConditionsEnum):
    """`WrappedCauchyDensityParamConditions` holds the conditions on the parameters of `WrappedCauchyDensity`."""

    GAMMA_IS_POSITIVE = r"$\param{gamma} > 0$"


class WrappedCauchyDensity(Formula):
    """`WrappedCauchyDensity` is ``p(x - c) - p(r)``, with ``p(u) = 1/(sinh(gamma/2)^2 + sin(u/2)^2)``.

    ``p`` is the wrapped Cauchy density, with its mode at 0. ``gamma`` is the scale of the Cauchy density that ``p``
    wraps around the circle: a narrow peak when small, a flat wave when large. The category's docstring describes the
    form and the other parameters.

    With ``offset = x - c - r`` from `offset_from_root`, the formula computes the difference of the 2 values of
    ``p`` as 1 product, by `wrapped_cauchy_density_difference`.
    """

    number = (2, 8, 3, 5)
    name = "Wrapped Cauchy density"
    stable_id = "z8obg11e"
    param_names = ("gamma", *ROOT_AND_DISTANCE_PARAM_NAMES)
    param_conditions = (WrappedCauchyDensityParamConditions, PeriodicDensityParamConditions, DensityParamConditions)

    @staticmethod
    def parametrized_fun(x: float, c: float, gamma: float, r: float, d1: float, d2: float) -> float:
        """Evaluate ``p(x - c) - p(r)`` as 1 product."""
        offset = offset_from_root(x, c, r)
        return wrapped_cauchy_density_difference(offset, r, gamma)

    def interval_bounds(self, gamma: float, r: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[r - d1*|r|, r + d2*|r|]``."""
        return interval_around_root(r, d1, d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the 2 recipes: the interval before the mode, and past it."""
        return periodic_recipes(
            shape_axis=ParamAxis("gamma", -2.0, 0.0, 0.05, ParamNotation.POW10),
            n_tuples_before_mode=200,
            n_tuples_past_mode=200,
            remark="The hardest test problems have an interval that extends far beyond the root.",
        )

    def check_param_tuple_validity(self, gamma: float, r: float, d1: float, d2: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = WrappedCauchyDensityParamConditions
        if not gamma > 0.0:
            return ParamTupleValidity.invalid(conditions.GAMMA_IS_POSITIVE)
        elif not 0.0 < r < math.pi:
            return ParamTupleValidity.invalid(PeriodicDensityParamConditions.ROOT_LIES_ON_FALLING_FLANK)
        elif not (d1 + d2) * r < math.tau:
            return ParamTupleValidity.invalid(PeriodicDensityParamConditions.INTERVAL_IS_SHORTER_THAN_PERIOD)
        else:
            return check_density_param_tuple_validity(
                self._compiled_formula(),
                (gamma, r, d1, d2),
                interval=self.interval_bounds(gamma, r, d1, d2),
                log_density_at_root=wrapped_cauchy_log_density(r, gamma),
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
        FormulaTestCase.invalid(params={"gamma": 0.5, "r": 4.0, "d1": 0.5, "d2": 0.5}),  # r > pi
        FormulaTestCase.invalid(params={"gamma": 0.5, "r": 1.5, "d1": 0.0, "d2": 0.5}),  # d1 <= 0
        # the density at the root, below 2^-1000
        FormulaTestCase.invalid(params={"gamma": 700.0, "r": 1.5, "d1": 0.5, "d2": 0.5}),
        FormulaTestCase.interval_bounds(params={"gamma": 0.5, "r": 1.0, "d1": 1.0, "d2": 1.5}, expected=(0.0, 2.5)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class WrappedCauchyDensityPresentation(FormulaPresentation, formula=WrappedCauchyDensity):
    """This class declares what a reader sees of `WrappedCauchyDensity`."""

    param_presentations = (
        ParamPresentation(
            "gamma",
            latex_symbol=r"\gamma",
            meaning=r"The scale of the wrapped Cauchy density: a narrow peak when small, a flat wave when large.",
        ),
        *ROOT_AND_DISTANCE_PARAM_PRESENTATIONS,
    )
    definitions = ((r"\fn{p}(\x)", r"\frac{1}{\sinh^2(\param{gamma}/2) + \sin^2(\x/2)}"),)
    expression = r"\fn{p}(\x - \c) - \fn{p}(\param{r})"
    interval = INTERVAL_AROUND_ROOT_LATEX
    summary = (
        r"The wrapped Cauchy density, the Cauchy density wrapped around a circle, a periodic peak around its mode "
        r"at 0, shifted down by its value at the root, which lies on the falling flank."
    )
    notes = (
        r"$\fn{p}$ is the density of the wrapped Cauchy distribution without its normalizing constant "
        r"$\sinh(\param{gamma}) / (4 \pi)$.",
        ROOT_MOVES_BY_C_NOTE,
        OFFSET_FROM_ROOT_NOTE,
        r"$f$ is computed as the product $$-\sin\left(\frac{\Delta}{2}\right) \sin\left(\param{r} + "
        r"\frac{\Delta}{2}\right) \fn{p}(\param{r} + \Delta) \fn{p}(\param{r}),$$ which keeps full precision next to "
        r"the root, where $\Delta$ is small.",
        r"A periodic density has no ends: $\c$ only shifts it.",
        r"The recipes split where the lower bound lies on the mode, $\x = 0$: the interval ends before the mode, "
        r"$\param{d1} \le 1$, or extends past it.",
        r"The wrapped Cauchy density's test problems lie close to those of the von Mises and Cauchy densities; they "
        r"stay in the catalog, because the selection of the benchmark suites handles near-duplicates.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
