"""This module holds what the power function formulas share: the axes of their recipes.

Every formula of the category sweeps its power ``p`` on a logarithmic scale (`power_axis`), with 1 of 2 steps of
``log10(p)``:

- `LOG10_POWER_STEP` by default;
- `FINE_LOG10_POWER_STEP` for `NearEdgePower` and `SignedReciprocalPower`, where a step of ``p`` changes how many
  evaluations the solvers need at least twice as much as it does in the other formulas.

`NearEdgePower`, `NearPolePower` and `FarRootPower` share the sweep of the distances ``d`` (`distance_axis`).
"""

from sunnbear._core.problems.core import ParamAxis, ParamNotation

# A recipe of the category sweeps ``log10(p)`` in steps of this size, unless it takes `FINE_LOG10_POWER_STEP`.
LOG10_POWER_STEP = 0.1

# The finer step of ``log10(p)``, for the formulas whose behavior changes most per step of ``p``.
FINE_LOG10_POWER_STEP = 0.05


def power_axis(
    lowest_log10_power: float, highest_log10_power: float, *, log10_step: float = LOG10_POWER_STEP
) -> ParamAxis:
    """Return the axis of the powers ``p`` from ``10^lowest_log10_power`` to ``10^highest_log10_power``.

    ``log10(p)`` runs in steps of `log10_step`.
    """
    return ParamAxis("p", lowest_log10_power, highest_log10_power, log10_step, ParamNotation.POW10)


def distance_axis() -> ParamAxis:
    """Return the axis of the distances ``d`` from 10^-9 to 10^-1, with ``log10(d)`` in steps of 0.5."""
    return ParamAxis("d", -9.0, -1.0, 0.5, ParamNotation.POW10)
