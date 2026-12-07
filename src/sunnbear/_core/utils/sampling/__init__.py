"""This package holds the sampling helpers of sunnbear: random values of high entropy, and samplers of a grid.

**Random values of high entropy** (`high_entropy`): `sample_high_entropy_floats` draws uniform random float64 values
whose entropy, as `compute_entropy_bits` measures it, is at least a given number of bits. The entropy of a value is the
length of its shortest exact description, so such a value has no short binary, decimal or rational form. Use it where a
value that a short formula reproduces would make a test or a set of values less random than it looks, as for the
values of the MC tuple set.

**Samplers of a grid**, each with its own properties:

- `spread_evenly_over_grid` is random: it assigns each of a number of items to a cell of a 2-D grid, with every cell,
  row and column holding the same number of items, give or take 1. Use it for a random population that covers a grid
  evenly, as the MC tuple construction's populations do.
- `select_spread_grid_cells` is deterministic: it picks distinct cells of a grid of any dimension, spread evenly over
  it, with each index of each axis used about equally often, and the grid's corners on request. Use it for a fixed,
  evenly spread subset of the combinations of several axes, as the subset grids of the recipes do.
- `sample_shifted_spread_grid_cells` is random: it gives samples of the cells of `select_spread_grid_cells`, each
  sample moved by its own random shift, which wraps around the grid's edges. Each sample keeps the even spread and the
  counts per index, and each of its cells is equally likely to be any cell of the grid. Use it for many random samples
  that each cover a grid evenly, as the candidates of the MC tuple construction's refinement solve do.
- `select_edge_biased_indices` is deterministic: it picks indices into a sorted array, closer together near both ends
  than in the middle. Use it to sample an ordered range whose ends matter most, as validation's snuffled check does.
- `compute_r_d_points` is deterministic: it gives the points of Roberts' R_d sequence, which cover the unit cube more
  evenly than random points. `select_spread_grid_cells` builds on it; use it for a new sampler that needs evenly
  spread points in place of cells.
"""

from .compute_r_d_points import compute_generalized_golden_ratio, compute_r_d_points
from .high_entropy import (
    compute_binary_entropy_bits,
    compute_decimal_entropy_bits,
    compute_entropy_bits,
    compute_rational_entropy_bits,
    sample_high_entropy_floats,
)
from .sample_shifted_spread_grid_cells import sample_shifted_spread_grid_cells
from .select_edge_biased_indices import select_edge_biased_indices
from .select_spread_grid_cells import select_spread_grid_cells
from .spread_evenly_over_grid import spread_evenly_over_grid
