"""This package holds the elementary functions that `math` lacks."""

from .elementary_functions import (
    HIGHEST_ABS_FUNCTION_VALUE,
    HIGHEST_N_DECADES_OF_FUNCTION_VALUES,
    TINY_LINEAR_TERM_SLOPE,
    abs_value_difference,
    argument_minus_sine,
    expm1_minus_argument,
    log1p_minus_argument,
    log_position_ratio,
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
    "HIGHEST_ABS_FUNCTION_VALUE",
    "HIGHEST_N_DECADES_OF_FUNCTION_VALUES",
    "TINY_LINEAR_TERM_SLOPE",
    "abs_value_difference",
    "argument_minus_sine",
    "expm1_minus_argument",
    "log1p_minus_argument",
    "log_position_ratio",
    "real_root",
    "sign",
    "signed_power",
    "split_power",
    "split_slope",
    "tiny_linear_term",
    "topologists_sine",
    "topologists_sine_maximum_x",
]
