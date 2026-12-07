"""This module measures the entropy of a float64 value: the length, in bits, of the shortest description of the value.

Here the entropy of a value is not the Shannon entropy of a distribution, and not the 64 bits of storage that every
float64 value takes: it is the information that the value holds. A value has low entropy when a short description
reproduces it exactly: a few binary digits, a few decimal digits, or a fraction with a small numerator and denominator.

Each measure returns the length of the shortest such description in bits. A random float64 value scores about 51 to
54 bits in each representation, and a value such as 0.1 or 3/7 far less:

- `compute_binary_entropy_bits`: the binary description;
- `compute_decimal_entropy_bits`: the decimal description;
- `compute_rational_entropy_bits`: the rational description;
- `compute_entropy_bits`: the smallest of the 3.

A multiple of a constant such as π or e does not count as a short description, because there are too many such
constants to check. Each measure takes a finite value, and returns 0 for 0.
"""

import math

LOG2_10 = math.log2(10)


# ==================================================================================================
#  Measures
# ==================================================================================================
def compute_binary_entropy_bits(x: float) -> float:
    """Return the number of significant bits of `x`, the bit length of the odd integer `m` in `|x| = m · 2^e`.

    `x` must be finite.
    """
    m = abs(x.as_integer_ratio()[0])
    if m > 0:
        # The numerator of an even integer still has trailing zero bits; shifting them out leaves the odd `m`.
        m >>= (m & -m).bit_length() - 1
    return float(m.bit_length())


def compute_decimal_entropy_bits(x: float) -> float:
    """Return the number of significant digits of the shortest decimal that rounds back to `x`, times log2(10).

    `x` must be finite.
    """
    # Python's repr of a float is the shortest decimal that rounds back to the float; without the sign, the exponent,
    # the point and the leading and trailing zeros, its digits are the significant digits.
    digits = repr(abs(x)).split("e")[0].replace(".", "").strip("0")
    return len(digits) * LOG2_10


def compute_rational_entropy_bits(x: float) -> float:
    """Return log2(p) + log2(q) for the fraction p/q that rounds to `|x|` and has the smallest q.

    The fraction rounds to `|x|` when it lies between the midpoints between `|x|` and its 2 float64 neighbors; both
    midpoints count as inside, whichever way a tie would round. `x` must be finite.
    """
    x = abs(x)
    if x == 0:
        return 0.0
    else:
        p, q = _simplest_fraction_between(*_rounding_interval(x))
        return math.log2(p) + math.log2(q)


def compute_entropy_bits(x: float) -> float:
    """Return the entropy of `x`: the smallest of its binary, decimal and rational entropies.

    `x` must be finite.
    """
    return min(compute_binary_entropy_bits(x), compute_decimal_entropy_bits(x), compute_rational_entropy_bits(x))


# ==================================================================================================
#  Helpers
# ==================================================================================================
def _rounding_interval(x: float) -> tuple[int, int, int, int]:
    """Return the interval of reals that round to the positive `x`, as the fractions `a/b` and `c/d`.

    The interval's bounds are the midpoints between `x` and its 2 float64 neighbors. `x` and its 2 float64 neighbors are
    dyadic fractions, so the bounds are exact over a common power-of-2 denominator. The bounds are computed on
    integers, because `fractions.Fraction` arithmetic makes `compute_rational_entropy_bits` about 3 times slower.
    """
    ratios = [value.as_integer_ratio() for value in (math.nextafter(x, 0.0), x, math.nextafter(x, math.inf))]
    denominator = max(den for _, den in ratios)
    below_numerator, at_numerator, above_numerator = (num * (denominator // den) for num, den in ratios)
    return below_numerator + at_numerator, 2 * denominator, at_numerator + above_numerator, 2 * denominator


def _simplest_fraction_between(a: int, b: int, c: int, d: int) -> tuple[int, int]:
    """Return the fraction p/q with the smallest q, then the smallest p, such that `a/b <= p/q <= c/d`.

    The search follows the continued fraction of the 2 bounds:

    - if the interval holds an integer, the smallest such integer is the answer;
    - otherwise both bounds share their integer part `n`, and the answer is `n + 1/y`, where `y` is the simplest
      fraction between the reciprocals of the bounds' fractional parts.

    `0 <= a/b < c/d` is required.
    """
    n = a // b
    if n * b == a:
        return n, 1
    elif (n + 1) * d <= c:
        return n + 1, 1
    else:
        p, q = _simplest_fraction_between(d, c - n * d, b, a - n * b)
        return n * p + q, p
