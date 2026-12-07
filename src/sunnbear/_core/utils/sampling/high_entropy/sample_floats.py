"""This module samples random float64 values of high entropy, as `compute_entropy_bits` measures it."""

import numpy as np

from .entropy import compute_entropy_bits


def sample_high_entropy_floats(
    lows: np.ndarray, highs: np.ndarray, *, min_entropy_bits: float, rng: np.random.Generator
) -> np.ndarray:
    """Return 1 uniform random value in each open interval `(lows[i], highs[i])`, of high entropy.

    Each value has an entropy of at least `min_entropy_bits`. A value on an edge of its open interval (from a random
    draw of exactly 0, or from rounding), or with a lower entropy, is drawn again until it fits, so the call never
    returns if an interval holds no such value. At 50 bits, about 1 draw in 4 to 7 is drawn again.
    """
    values = np.empty(lows.size)
    needs_draw = np.ones(lows.size, dtype=bool)
    while needs_draw.any():
        indices = np.flatnonzero(needs_draw)
        values[indices] = lows[indices] + (highs[indices] - lows[indices]) * rng.random(indices.size)
        for i in indices.tolist():
            if lows[i] < values[i] < highs[i]:
                needs_draw[i] = compute_entropy_bits(float(values[i])) < min_entropy_bits
            else:
                needs_draw[i] = True
    return values
