"""The test suite. Importing this package comes before every other import of a test run, so max-div is loaded here."""

from .max_div_jit import import_max_div_with_jit

import_max_div_with_jit()
