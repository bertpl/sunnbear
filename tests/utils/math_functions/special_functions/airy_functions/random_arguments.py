"""This module holds the random arguments that the tests of the Airy and Scorer functions share."""

import math
import random


def random_arguments(low: float, high: float, n: int) -> list[float]:
    """Return ``n`` random values from ``low`` to ``high``, the same ones on every call.

    If the range has 1 sign and spans more than a factor of 100, the values are spread evenly on a log scale.
    """
    rng = random.Random(low)
    smallest, largest = sorted((abs(low), abs(high)))
    if low * high > 0.0 and largest > 100.0 * smallest:
        sign = math.copysign(1.0, low)
        return [sign * math.exp(rng.uniform(math.log(smallest), math.log(largest))) for _ in range(n)]
    else:
        return [rng.uniform(low, high) for _ in range(n)]
