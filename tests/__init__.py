"""This package holds the test suite.

Importing it loads max-div with numba's JIT on, before any other module can import max-div.
"""

from .max_div_jit import import_max_div_with_jit

import_max_div_with_jit()
