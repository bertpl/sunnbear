"""`sample_high_entropy_floats` draws a uniform random value strictly inside each interval, with an entropy of at least
the given number of bits, and draws again a value that falls short."""

import numpy as np

from sunnbear._core.utils.sampling.high_entropy import compute_entropy_bits, sample_high_entropy_floats


def test_sample_high_entropy_floats_draws_inside_each_open_interval_with_at_least_min_entropy_bits():
    """Every value lies strictly inside its own interval, including the interval that starts at 0, and has an entropy of
    at least `min_entropy_bits`."""
    # --- arrange ----------------------
    lows = np.repeat([0.0, 0.25, 0.999], 500)
    highs = lows + np.repeat([1 / 1024, 0.5, 0.001], 500)

    # --- act --------------------------
    values = sample_high_entropy_floats(lows, highs, min_entropy_bits=50, rng=np.random.default_rng(1))

    # --- assert -----------------------
    assert np.all((values > lows) & (values < highs))
    assert min(compute_entropy_bits(float(value)) for value in values) >= 50


def test_sample_high_entropy_floats_draws_again_a_value_on_the_edge_of_its_interval():
    """A random draw of exactly 0 puts a value on the lower edge of its open interval, so it is drawn again."""

    # --- arrange ----------------------
    class _ZeroFirst:
        """`_ZeroFirst` stands in for a random generator whose first `random` call returns only zeros."""

        def __init__(self) -> None:
            """Start the stand-in before its first call."""
            self._rng = np.random.default_rng(2)
            self._is_first_call = True

        def random(self, n: int) -> np.ndarray:
            """Return zeros on the first call, then uniform random values."""
            if self._is_first_call:
                self._is_first_call = False
                return np.zeros(n)
            else:
                return self._rng.random(n)

    lows, highs = np.array([0.25, 0.5]), np.array([0.5, 0.75])

    # --- act --------------------------
    values = sample_high_entropy_floats(lows, highs, min_entropy_bits=50, rng=_ZeroFirst())  # type: ignore[arg-type]

    # --- assert -----------------------
    assert np.all((values > lows) & (values < highs))
