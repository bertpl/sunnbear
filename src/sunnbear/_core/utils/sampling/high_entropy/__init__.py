"""This package samples random float64 values of high entropy, and measures the entropy of a value.

The entropy of a value is the length, in bits, of its shortest exact description (`entropy`), so a value of high
entropy has no short binary, decimal or rational form.
"""

from .entropy import (
    compute_binary_entropy_bits,
    compute_decimal_entropy_bits,
    compute_entropy_bits,
    compute_rational_entropy_bits,
)
from .sample_floats import sample_high_entropy_floats
