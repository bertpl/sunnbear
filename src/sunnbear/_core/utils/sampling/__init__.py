"""This package holds the sampling helpers: random draws, and deterministic selections of cells and indices.

It also holds what these build on: the bit measures of a float, and Roberts' R_d sequence.
"""

from .float_bits import draw_floats_with_min_n_bits, n_bits, n_bits_binary, n_bits_decimal, n_bits_rational
from .r_d_sequence import compute_generalized_golden_ratio, compute_r_d_points
from .select_edge_biased_indices import select_edge_biased_indices
from .select_spread_grid_cells import select_spread_grid_cells
from .spread_evenly_over_grid import spread_evenly_over_grid
