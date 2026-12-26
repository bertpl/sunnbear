"""This package holds the modified Bessel functions of the 1st and 2nd kind of real order, ``I_nu(x)`` and ``K_nu(x)``.

`bessel_iv` and `bessel_kv` take any ``x >= 0``, and a real order ``nu`` from 0 to 100, because they are verified only
for these orders. Both return a value within 2 ulps of the exact one, except below about 1e-290, where the value loses
digits.

`bessel_iv_difference` and `bessel_kv_difference` give the difference of 2 values of each function, without cancellation
where the 2 arguments lie close together.

- `first_kind`: ``I_nu(x)`` and the difference of 2 of its values;
- `second_kind`: ``K_nu(x)`` and the difference of 2 of its values.

These modules serve `first_kind`, `second_kind` or both:

- `taylor_series`: the difference of 2 values of either function as a Taylor series;
- `temme_g1_and_g2`: 2 combinations of ``1/Gamma(1 + v)`` and ``1/Gamma(1 - v)``, where ``v`` is the order minus its
  nearest integer;
- `exponential_factor`: the product of a double-double and an exponential;
- `limits_and_tolerance`: the largest order and argument, and the tolerance of the series and continued fractions in
  double-double arithmetic.

The functions compute each value in double-double arithmetic and round it to a float64 once, because in float64 the
terms of a series cancel or a recurrence accumulates rounding errors.
"""

from .first_kind import bessel_iv, bessel_iv_difference
from .second_kind import bessel_kv, bessel_kv_difference

__all__ = ["bessel_iv", "bessel_iv_difference", "bessel_kv", "bessel_kv_difference"]
