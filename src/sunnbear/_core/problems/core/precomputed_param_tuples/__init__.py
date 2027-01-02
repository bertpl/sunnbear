"""This package stores the precomputed parameter tuples of the shipped formulas, as a data artifact (`artifacts`).

Precomputed tuples are those that the library max-div picked once, on 1 machine, for the recipes with an `n_tuples`. The
tuples that max-div picks can differ slightly between platforms, and between versions of max-div and numba, so sunnbear
ships the stored ones, which are the same in every installation.

- `PrecomputedParamTuplesEntry` holds the tuples of 1 recipe of 1 formula, and `PrecomputedParamTuples` holds the
  entries of all formulas.
- `PrecomputedParamTuplesDeclaration` declares the data artifact `precomputed_param_tuples`, which stores these entries.
- `PrecomputedParamTuplesStore` loads and saves the artifact. No other code reads or writes the stored tuples.

This package only stores tuples: it imports nothing from the package `param_tuple_building`, which computes them.
"""

from .declaration import PrecomputedParamTuplesDeclaration
from .precomputed_param_tuples import PrecomputedParamTuples, PrecomputedParamTuplesEntry
from .store import PrecomputedParamTuplesStore
