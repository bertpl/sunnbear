"""This package holds functions of finance, 1 module per function.

- `annuity_value`: the present value of a series of equal payments;
- `black_scholes_price`: the price of an option in the Black-Scholes model.
"""

from .annuity_value import annuity_value
from .black_scholes_price import black_scholes_price

__all__ = ["annuity_value", "black_scholes_price"]
