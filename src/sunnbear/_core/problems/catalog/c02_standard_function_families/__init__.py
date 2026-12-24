"""This category holds standard function families.

The families come in this order: the elementary functions, then the special functions and the probability
distributions, then the functions that machine learning and engineering use, and the pathological functions last.
"""

from sunnbear._core.problems.core import FormulaCategory

from . import (
    c01_polynomials,
    c02_power_functions,
    c03_exponential_and_logarithm,
    c04_trigonometric_functions,
    c05_hyperbolic_functions,
    c06_special_functions,
    c07_continuous_probability_densities,
    c08_continuous_cumulative_distributions,
    c09_activation_functions,
    c10_steps_and_waves,
    c11_pathological_classical_functions,
)


class StandardFunctionFamilies(FormulaCategory):
    """`StandardFunctionFamilies` is the top-level category of standard function families."""

    number = (2,)
    name = "Standard function families"
    description = (
        "Families of standard functions, such as polynomials, powers and the hyperbolic functions. Their parameters "
        "set what a solver has to deal with, such as roots close together, an infinite slope, a pole, a jump or "
        "exponential growth."
    )
    is_builtin_only = True
