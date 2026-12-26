"""This module holds the locations of the extrema of the gamma function, and the offset of the poles in the formulas.

The digamma function and ``ln|Gamma|`` have the poles of the gamma function, at 0, -1, -2, ... Each extremum of
``ln|Gamma|`` is an extremum of the gamma function, and a zero of the digamma function.
"""

from sunnbear._core.utils.double_double import DoubleDouble

# `EXTREMUM_LOCATIONS[n]` is the float64 nearest to the location of an extremum of the gamma function: at n = 0 its
# minimum on x > 0, and for n >= 1 its extremum between the poles at -n and 1 - n. Each is the zero of the digamma
# function psi = Gamma'/Gamma on that range, which mpmath's `findroot` of `digamma` gave at 40 digits.
EXTREMUM_LOCATIONS = (
    1.4616321449683622,
    -0.5040830082644554,
    -1.5734984731623904,
    -2.6107208684441447,
    -3.635293366436901,
    -4.653237761743142,
    -5.6671624415568855,
    -6.678418213073427,
    -7.687788325031626,
    -8.695764163816401,
    -9.702672540001863,
    -10.708740838254144,
    -11.714133061228955,
    -12.718971025749207,
    -13.723347457363827,
    -14.727334416018529,
    -15.730988906332882,
)

# A formula whose interval can hold poles of its function moves the function right by `POLE_OFFSET`.
# The formula is then finite at every x, because no float64 lies on a moved pole:
#
# - an offset of 2^-60 alone would be enough for the poles at -1, -2, ..., but 2^-60 itself is a float64, so x could lie
#   on the pole that was moved there from 0;
# - the sum 2^-60 + 2^-120 has 61 significant bits, and a float64 has 53.
POLE_OFFSET = DoubleDouble(2.0**-60, 2.0**-120)
