"""This package holds the Bessel functions of the 1st and 2nd kind of real order, ``J_nu(x)`` and ``Y_nu(x)``.

`bessel_jv` and `bessel_yv` take a real order ``nu`` from 0 to 20 and an ``x`` up to 1e12, because they are verified
only there. Only `bessel_jv` takes a negative ``x``, down to -1e12 and at an integer order.

Both functions keep their relative accuracy, within 6 ulps for ``J_nu`` and 8 for ``Y_nu``, down to a relative distance
of 1e-12 from a zero, although the terms of the sum or the recurrence that gives the value cancel there.

Closer to a zero, their absolute error stays below 1e-25, so their sign stays right.

- `first_kind`: ``J_nu(x)``, its value at ``r + offset`` without rounding the sum to a float64, and the difference of 2
  of its values;
- `second_kind`: ``Y_nu(x)`` and its zeros.

These modules serve the 2 modules above:

- `miller_recurrence`: Miller's backward recurrence, for a moderate ``x``;
- `hankel_expansion`: Hankel's expansion, for a large ``x``;
- `argument_limits`: the largest order and argument.

The package calls `gamma_function`, not numba's `math.gamma`, whose accuracy differs between platforms. It still calls
functions of the platform's math library, such as `math.pow` and `math.sin`, whose errors differ between platforms,
so the last bits of its results can differ too.

The module `bessel` holds faster Bessel functions of orders 0 and 1, which suit a formula that needs no relative
accuracy next to a zero; this package suits a formula that needs that accuracy, or a Bessel function of another order.
"""

from .first_kind import bessel_jv, bessel_jv_difference, bessel_jv_of_sum
from .second_kind import bessel_yv, bessel_yv_zero

__all__ = ["bessel_jv", "bessel_jv_difference", "bessel_jv_of_sum", "bessel_yv", "bessel_yv_zero"]
