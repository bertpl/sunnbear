"""These tests assert that every variant of `ZhangStage` converges to a root of the example functions, and takes at most
2 evaluations per halving of the interval, plus the 2 at the interval bounds."""

import math

import pytest

from sunnbear.solvers import SolveStatus, ZhangStage, ZhangStageVariant
from tests.solvers.example_functions import CONVERGENCE_TEST_CASES


@pytest.mark.parametrize("variant", ZhangStageVariant)
@pytest.mark.parametrize("f, a, b, root", CONVERGENCE_TEST_CASES)
def test_a_function_converges_to_its_root_with_at_most_2_evaluations_per_halving(f, a, b, root, variant):
    """Every variant returns an x-value within ``xtol`` of the root on each function of `CONVERGENCE_TEST_CASES`, and
    takes at most 2 evaluations per halving that bisection needs, plus the 2 at the interval bounds."""
    # --- arrange ----------------------
    xtol = 1e-10
    n_halvings = math.ceil(math.log2((b - a) / (2.0 * xtol)))

    # --- act --------------------------
    result = ZhangStage(variant=variant).solve(f, a, b, xtol=xtol, max_fevals=500)

    # --- assert -----------------------
    assert result.status is SolveStatus.CONVERGED
    assert abs(result.x - root) <= xtol
    assert result.n_fevals <= 2 + 2 * n_halvings
