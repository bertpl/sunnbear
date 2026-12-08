"""This package holds the elementary functions that `math` lacks.

The formulas, the special functions and the distributions call them.
"""

from .elementary_functions import abs_value_difference, expm1_minus_argument, log1p_minus_argument, real_root, sign

__all__ = ["abs_value_difference", "expm1_minus_argument", "log1p_minus_argument", "real_root", "sign"]
