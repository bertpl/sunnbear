"""This module holds the shared recipe axes of the power function formulas.

Every formula of the category sweeps its power ``p`` on a logarithmic scale (`power_axis`), with ``log10(p)`` in steps
of `LOG10_POWER_STEP` by default; a recipe that needs more or fewer values of ``p`` sets its own step, such as
`FINE_LOG10_POWER_STEP`.

The formulas on ``[d, 1]`` share the axis of the distances ``d`` (`distance_axis`); each recipe sets how close to 0 the
interval starts, and the axis's step.
"""

from sunnbear._core.problems.core import ParamAxis, ParamNotation

# A recipe of the category sweeps ``log10(p)`` in steps of this size, unless it sets its own step.
LOG10_POWER_STEP = 0.1

# A recipe that needs more values of ``p``, such as one whose formula's behavior changes most per step of ``p``, sweeps
# ``log10(p)`` in steps of this finer size.
FINE_LOG10_POWER_STEP = 0.05


def power_axis(
    lowest_log10_power: float, highest_log10_power: float, *, log10_power_step: float = LOG10_POWER_STEP
) -> ParamAxis:
    """Return the axis of the powers ``p`` from ``10^lowest_log10_power`` to ``10^highest_log10_power``."""
    return ParamAxis("p", lowest_log10_power, highest_log10_power, log10_power_step, ParamNotation.POW10)


def distance_axis(*, lowest_log10_distance: float, log10_distance_step: float) -> ParamAxis:
    """Return the axis of the distances ``d`` from ``10^lowest_log10_distance`` to 10^-1."""
    return ParamAxis("d", lowest_log10_distance, -1.0, log10_distance_step, ParamNotation.POW10)
