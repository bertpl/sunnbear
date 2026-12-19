"""This category holds functions whose values are pseudo-random over most of the interval.

The noise depends only on x and the parameters, so a formula returns the same value each time that a solver evaluates it
at the same x.
"""

from sunnbear._core.problems.core import FormulaCategory

from . import (
    f01_log_uniform_noise_steps,
    f02_line_with_noise,
    f03_log_scale_smooth_noise_additive,
    f04_log_scale_smooth_noise_multiplicative,
    f05_log_scale_smooth_noise_power,
)


class Noise(FormulaCategory):
    """`Noise` is the category of functions whose values are pseudo-random over most of the interval."""

    number = (3, 2, 2)
    name = "Noise"
    description = (
        "Functions whose values are pseudo-random, so the size of a value gives little information about where the "
        "function changes sign. The value is the same at every evaluation of the same x."
    )
