"""`NearEdgePower` and `NearPolePower` accept the same pairs of ``p`` and ``d``: those that give a root inside
``[d, 1]``."""

import itertools

import numpy as np

from sunnbear._core.problems.core import FormulaRegistry


def test_near_edge_power_and_near_pole_power_accept_the_same_pairs_of_power_and_distance():
    """At powers from 10^-3 to 10^6 and distances from 10^-12 to 10^-1, both formulas accept the same pairs
    ``(p, d)``."""
    # --- arrange ----------------------
    near_edge_formula = FormulaRegistry.formula_from_number((2, 3, 3))
    near_pole_formula = FormulaRegistry.formula_from_number((2, 3, 4))
    pairs = list(itertools.product(np.logspace(-3, 6, 37).tolist(), np.logspace(-12, -1, 23).tolist()))

    # --- act --------------------------
    pairs_accepted_by_near_edge_formula = {
        pair for pair in pairs if near_edge_formula.check_param_tuple_validity(*pair)
    }
    pairs_accepted_by_near_pole_formula = {
        pair for pair in pairs if near_pole_formula.check_param_tuple_validity(*pair)
    }

    # --- assert -----------------------
    assert 0 < len(pairs_accepted_by_near_edge_formula) < len(pairs)
    assert pairs_accepted_by_near_edge_formula == pairs_accepted_by_near_pole_formula
