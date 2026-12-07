"""This package holds the sampling helpers: random draws, and deterministic selections of cells and indices.

- `draw_floats_with_min_n_bits` draws random floats that hold at least a given number of bits of information, as
  `n_bits` measures it;
- `spread_evenly_over_grid` spreads items at random over the cells of a grid, as evenly as the grid allows;
- `select_spread_grid_cells` selects distinct cells spread evenly over a grid, at the points of Roberts' R_d sequence;
- `compute_r_d_points` computes the points of Roberts' R_d sequence;
- `select_edge_biased_indices` selects indices into a sorted array, closer together near both ends.
"""

from .float_bits import draw_floats_with_min_n_bits, n_bits, n_bits_binary, n_bits_decimal, n_bits_rational
from .r_d_sequence import compute_generalized_golden_ratio, compute_r_d_points
from .select_edge_biased_indices import select_edge_biased_indices
from .select_spread_grid_cells import select_spread_grid_cells
from .spread_evenly_over_grid import spread_evenly_over_grid
