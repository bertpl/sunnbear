"""This module holds the data for checking the sign of the far-edge power function next to its root and far from it."""

import numpy as np

from tests.problems.helpers.sign_change import RootToCheck, SignChangeSpec

# The distances go up to 0.7, so that c + distance and c - distance stay inside [-1, 1] for each c.
DISTANCES = np.geomspace(1e-12, 0.7, 60).tolist()

SIGN_CHANGE_SPECS = (
    SignChangeSpec(
        formula_number=(2, 3, 7),
        c_values=(0.0, 0.25, -0.25),
        roots_to_check=lambda _problem, c: (RootToCheck(x=c, sign_right_of_root=1.0, requires_zero_value=True),),
        x_value_pairs_around_root=lambda _problem, root: [(root.x - d, root.x + d) for d in DISTANCES],
    ),
)
