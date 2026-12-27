"""This category holds wavelets, windows and signals: functions of signal processing, minus a level.

They give these behaviors:

- a function that is exactly constant on both sides of its rise or fall, with a smooth or a rough curve in between;
- a hump that ends with a jump, in which the function changes sign without a root;
- a rough curve that is continuous, but looks jagged at every scale;
- a smooth hump or dip beside a tail that soon gets extremely flat;
- a wave whose amplitude decays by many orders of magnitude over the interval.

Every formula is ``F(x - c) - d``: ``d`` is the level, and ``c`` shifts x by ``c`` itself. No formula has a scale
parameter for x: scaling x and the interval together gives the same test problem, because the benchmark's ``xtol`` is a
fixed fraction of the interval's width.

The upper bound ``b`` sets that width. On a wide interval, the window or the wavelet takes up only a tiny part of it,
and the wave of `DampedOscillation` has many periods, so a wider interval gives harder test problems, up to a width of
about 2^28 to 2^34.

On an even wider interval, the test problems become easier again, because ``xtol`` is then no longer small beside the
window, the wavelet or a period of the wave. So no recipe goes beyond 2^30.

Where the function changes sign in the jump at the end of a window, the difficulty of a test problem depends more on how
low the level lies than on the interval's width.
"""

from sunnbear._core.problems.core import FormulaCategory

from . import (
    f01_tukey_window,
    f02_daubechies_d4_scaling_function,
    f03_daubechies_d4_wavelet,
    f04_damped_oscillation,
    f05_ricker_wavelet,
    f06_morlet_wavelet,
    f07_cosine_sum_window,
    f08_kaiser_window,
)


class WaveletsWindowsAndSignals(FormulaCategory):
    """`WaveletsWindowsAndSignals` is the category of wavelets, windows and signals."""

    number = (2, 13)
    name = "Wavelets, windows and signals"
    description = (
        "Functions of signal processing, each minus a level: the Tukey window, with a flat top and a cosine taper on "
        "both sides; the Daubechies D4 scaling function and wavelet, which are continuous but look jagged at every "
        "scale; a damped oscillation, a wave whose amplitude decays exponentially; the Ricker wavelet, a hump between "
        "2 dips; the Morlet wavelet, a wave under a bell curve; and the cosine-sum windows and the Kaiser window, "
        "humps of which some end with a jump. The Ricker and Morlet wavelets soon get extremely flat."
    )
