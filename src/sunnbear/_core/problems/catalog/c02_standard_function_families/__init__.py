"""This category holds standard function families.

The families come in this order:

- the elementary functions;
- the special functions and the probability distributions;
- the functions of machine learning and engineering;
- the equations of science, engineering and finance;
- the functions for testing minimizers;
- the pathological functions.
"""

from sunnbear._core.problems.core import FormulaCategory

from . import (
    c01_polynomials,
    c02_rational_functions,
    c03_power_functions,
    c04_exponential_and_logarithm,
    c05_trigonometric_functions,
    c06_hyperbolic_functions,
    c07_special_functions,
    c08_continuous_probability_densities,
    c09_continuous_cumulative_distributions,
    c10_quantile_functions,
    c11_activation_functions,
    c12_steps_and_waves,
    c13_wavelets_windows_and_signals,
    c14_science_engineering_and_finance,
    c15_optimization_test_functions,
    c16_pathological_classical_functions,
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
