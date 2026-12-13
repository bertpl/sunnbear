"""This module holds what the power function formulas share: the axes of their recipes.

Every formula of the category sweeps its power ``p`` on a logarithmic scale (`power_axis`), with 1 of 2 steps of
``log10(p)``:

- `LOG10_POWER_STEP` by default;
- `FINE_LOG10_POWER_STEP` for the formulas in which the number of evaluations that the solvers need changes most per
  step of ``p``.

The formulas on ``[d, 1]`` share the sweep of the distances ``d`` (`distance_axis`).
"""

from sunnbear._core.problems.core import ParamAxis, ParamNotation

# A recipe of the category sweeps ``log10(p)`` in steps of this size, unless it takes `FINE_LOG10_POWER_STEP`.
LOG10_POWER_STEP = 0.1

# A recipe that needs more values of ``p``, such as one whose formula changes most per step of ``p``, sweeps
# ``log10(p)`` in steps of this finer size.
FINE_LOG10_POWER_STEP = 0.05


def power_axis(
    lowest_log10_power: float, highest_log10_power: float, *, log10_power_step: float = LOG10_POWER_STEP
) -> ParamAxis:
    """Return the axis of the powers ``p`` from ``10^lowest_log10_power`` to ``10^highest_log10_power``."""
    return ParamAxis("p", lowest_log10_power, highest_log10_power, log10_power_step, ParamNotation.POW10)


def distance_axis(*, log10_distance_step: float = 0.5) -> ParamAxis:
    """Return the axis of the distances ``d`` from 10^-9 to 10^-1, with ``log10(d)`` in `log10_distance_step` steps."""
    return ParamAxis("d", -9.0, -1.0, log10_distance_step, ParamNotation.POW10)
