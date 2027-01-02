"""`ParamTupleSubsetProblem` defines 2 distances between combinations, an objective, and constraints on the values."""

import mpmath
import numpy as np
import pytest

from sunnbear._core.problems.core import ParamAxis, ParamProductGrid, ParamTable
from sunnbear._core.problems.core.param_tuple_building import ParamTupleSubsetProblem
from sunnbear._core.problems.core.param_tuple_building.param_tuple_subset_problem import (
    _distance_along_params,
    _distance_over_all_params,
)

from .helpers import build_pool

# The values of `a` have the shares 1/2, 1/4 and 1/4, and those of `b` the shares 1/4 and 3/4.
_TABLE = ParamTable(names=("a", "b"), rows=((0.0, 1.0), (0.0, 2.0), (3.0, 2.0), (4.0, 2.0)), n_tuples=4)


def _problem(recipe) -> ParamTupleSubsetProblem:
    """Return the problem of picking the recipe's `n_tuples` from its pool."""
    return ParamTupleSubsetProblem(pool=build_pool(recipe), n_tuples=recipe.n_tuples)


def _mean_distance_within_range(width: float) -> float:
    """Return the mean of ``sqrt(t*(1 - t))`` over the distance `t` between 2 random points in a range, from mpmath."""
    integral = mpmath.quad(lambda t: (width - t) * mpmath.sqrt(t * (1 - t)), [0, width])
    return float(2 * integral / mpmath.mpf(width) ** 2)


def test_the_vectors_hold_the_3_numbers_of_each_value():
    """A vector holds the position, the center and the same-value distance of each parameter's value."""
    # --- act --------------------------
    vectors = _problem(_TABLE).compute_vectors()

    # --- assert -----------------------
    half, quarter, three_quarters = (_mean_distance_within_range(share) for share in (0.5, 0.25, 0.75))
    assert vectors.dtype == np.float32
    assert vectors.tolist() == [
        pytest.approx([0.0, 0.0, 0.25, 0.125, half, quarter], rel=1e-6),
        pytest.approx([0.0, 1.0, 0.25, 0.625, half, three_quarters], rel=1e-6),
        pytest.approx([0.5, 1.0, 0.625, 0.625, quarter, three_quarters], rel=1e-6),
        pytest.approx([1.0, 1.0, 0.875, 0.625, quarter, three_quarters], rel=1e-6),
    ]


@pytest.mark.parametrize("share", [1e-4, 0.01, 0.3, 0.999])
def test_the_same_value_distance_is_the_mean_distance_within_the_range_of_a_value(share):
    """The closed form agrees with the integral that defines it, also for the smallest share in a pool of 10,000."""
    # --- act --------------------------
    distance = ParamTupleSubsetProblem._compute_same_value_distance(np.array([share]))[0]

    # --- assert -----------------------
    assert distance == pytest.approx(_mean_distance_within_range(share), rel=1e-5)


def test_the_distance_over_all_params_is_the_euclidean_distance_between_positions():
    """The distance reads only the positions."""
    # --- arrange ----------------------
    vectors = _problem(_TABLE).compute_vectors()

    # --- act / assert -----------------
    assert _distance_over_all_params(vectors[0], vectors[2]) == pytest.approx(np.sqrt(0.5**2 + 1.0**2), rel=1e-6)
    assert _distance_over_all_params(vectors[1], vectors[1]) == 0.0


def test_the_distance_along_the_params_adds_1_distance_per_parameter():
    """Different values add a distance between their centers, and equal values add their same-value distance."""
    # --- arrange ----------------------
    vectors = _problem(_TABLE).compute_vectors()

    # --- act / assert -----------------
    # `a` has the centers 0.25 and 0.625, and `b` has the centers 0.125 and 0.625
    expected = np.sqrt(0.375 * 0.625) + np.sqrt(0.5 * 0.5)
    assert _distance_along_params(vectors[0], vectors[2]) == pytest.approx(expected, rel=1e-6)
    # `a` has the centers 0.625 and 0.875, and `b` has the same value twice, with a share of 3/4
    expected = np.sqrt(0.25 * 0.75) + _mean_distance_within_range(0.75)
    assert _distance_along_params(vectors[2], vectors[3]) == pytest.approx(expected, rel=1e-6)
    assert _distance_along_params(vectors[3], vectors[3]) == 0.0


def test_the_constraints_are_on_the_end_values_and_on_inner_values_with_a_share_of_1_tuple():
    """Each end value gets a constraint with a large weight. An inner value gets a constraint with a small weight, if an
    even spread has at least 1 tuple with that value."""
    # --- arrange ----------------------
    # an even spread of 4 tuples gives 1 tuple to the value 1 of `a`, and half a tuple to each of the values 2 and 3
    table = ParamTable(names=("a",), rows=((0.0,), (1.0,), (1.0,), (2.0,), (3.0,), (4.0,), (4.0,), (4.0,)), n_tuples=4)

    # --- act --------------------------
    constraints = _problem(table).constraints()

    # --- assert -----------------------
    assert [(sorted(c.int_set), c.min_count, c.max_count, c.weight) for c in constraints] == [
        ([0], 1, 4, 10.0),
        ([1, 2], 1, 4, 1.0),
        ([5, 6, 7], 1, 4, 10.0),
    ]


def test_the_objective_weighs_the_spread_along_the_params_by_half_the_number_of_tuples():
    """The 2 terms of the objective have the weights 1 and ``n/2``."""
    # --- arrange ----------------------
    problem = _problem(ParamProductGrid(axes=(ParamAxis("a", 0.0, 9.0, 1.0),), n_tuples=5))

    # --- act / assert -----------------
    assert problem.diversity_metric().weights == (1.0, 2.5)
