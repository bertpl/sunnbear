"""This package holds the elementary functions that `math` lacks."""

from .elementary_functions import (
    TINY_LINEAR_TERM_SLOPE,
    abs_value_difference,
    expm1_minus_argument,
    log1p_minus_argument,
    real_root,
    sign,
    signed_power,
    split_power,
    split_slope,
    tiny_linear_term,
    topologists_sine,
    topologists_sine_maximum_x,
)

__all__ = [
    "TINY_LINEAR_TERM_SLOPE",
    "abs_value_difference",
    "expm1_minus_argument",
    "log1p_minus_argument",
    "real_root",
    "sign",
    "signed_power",
    "split_power",
    "split_slope",
    "tiny_linear_term",
    "topologists_sine",
    "topologists_sine_maximum_x",
]
