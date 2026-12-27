"""This module holds the Lanczos kernel ``L_n(x) = sinc(x)*sinc(x/n)``, for ``|x| < n``, and 0 elsewhere.

``sinc`` is the normalized sinc function ``sin(pi*x)/(pi*x)``. ``L_n`` is 1 at 0 and 0 at the other integers. At
``|x| = n``, both factors are 0, so the kernel reaches 0 there with a slope of 0.

Image software uses this kernel to resize images.

Source: the double-double arithmetic of `sunnbear._core.utils.double_double`.
"""

import numba

from sunnbear._core.utils.double_double import DoubleDouble, dd_div_float, dd_mul

from .sinc import dd_sinc


@numba.njit
def dd_lanczos_kernel(x: DoubleDouble, n: float) -> DoubleDouble:
    """Return ``L_n(x)`` as a double-double, for an integer ``n`` above 0.

    The relative error is a few times 2^-106, also next to the zeros of the kernel, except next to ``|x| = n``: there,
    it is that error divided by ``1 - |x|/n``. The difference of 2 values therefore keeps its accuracy where the 2
    nearly cancel, such as next to the flat maximum at 0.

    The result is 0 also where ``|x|`` is below ``n`` and rounds to it as a float64; the kernel is below 2^-106 there.
    """
    if abs(x.hi) >= n:
        return DoubleDouble(0.0, 0.0)
    else:
        return dd_mul(dd_sinc(x), dd_sinc(dd_div_float(x, n)))
