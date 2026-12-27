"""This category holds steps and waves: functions with jumps, waves with kinks, and smooth approximations of a step.

The steps and waves give behaviors absent from the other families:

- a sign change at a jump between 2 finite levels, where the function has no root;
- many jumps in 1 interval, alone or between roots on linear ramps;
- many kinks in 1 interval, with a root on each straight line between them;
- a function that is exactly constant up to a kink, with a root extremely close to that kink;
- a smooth step with a parameter that sets its steepness, up to a steepness at which float64 cannot tell it from a
  jump, with ripples, an overshoot or exactly constant plateaus beside it;
- many steep climbs in 1 interval, joined by falling lines, on which a root can be a triple root.

A formula with a level ``d`` subtracts ``d`` from its function. The level sets:

- on a smooth step, where the root lies between the 2 plateaus;
- at a jump, the ratio of the 2 levels beside the jump;
- on the triangle wave and the rectified sine wave, how far the roots lie from the kinks;
- on the sawtooth wave's Fourier partial sum, how high on each climb and each falling line the roots lie.

Every formula shifts ``x`` by a multiple of ``c``:

- **`FloorFunction` and `Smoothstep` scale the shift by ``n`` or ``b``,** the parameter that sets the interval's
  width, so that their c-ranges barely depend on it.
- **The others shift ``x`` by ``c`` itself,** for 1 of 2 reasons:

  - The interval of `HeavisideStep`, `SquareWaveFourierPartialSum`, `ButterworthFilterGain` and `ChebyshevFilterGain`
    does not grow with a parameter.
  - `SawtoothWave`, `PulseWave`, `TriangleWave`, `RectifiedSineWave` and `SawtoothWaveFourierPartialSum` are periodic,
    so the distance from a bound to the nearest sign change, which sets their c-ranges, stays below 1 period however
    wide the interval is.
"""

from sunnbear._core.problems.core import FormulaCategory

from . import (
    f01_heaviside_step,
    f02_floor_function,
    f03_sawtooth_wave,
    f04_pulse_wave,
    f05_triangle_wave,
    f06_rectified_sine_wave,
    f07_fourier_partial_sum_of_the_square_wave,
    f08_fourier_partial_sum_of_the_sawtooth_wave,
    f09_butterworth_filter_gain,
    f10_chebyshev_filter_gain,
    f11_smoothstep,
)


class StepsAndWaves(FormulaCategory):
    """`StepsAndWaves` is the category of steps, waves with jumps or kinks, and smooth approximations of a step."""

    number = (2, 12)
    name = "Steps and waves"
    description = (
        "Functions with jumps, such as the Heaviside step, the floor function and the sawtooth and pulse waves; the "
        "triangle wave and the rectified sine wave, which have kinks; and smooth approximations of a step: the "
        "Fourier partial sums of the square wave and the sawtooth wave, the gains of the Butterworth and Chebyshev "
        "filters, and the smoothstep. At a jump, the function changes sign without a root; a smooth step can be "
        "steeper than float64 resolves, with ripples, an overshoot or exactly constant plateaus beside it."
    )
