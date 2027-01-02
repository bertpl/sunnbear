"""`ParamTupleSubsetProblem` defines which subset of a pool of parameter tuples is spread most evenly.

A good subset is spread in 2 ways: its tuples lie far apart over all parameters together, and they are spread evenly
along each parameter on its own. For each of these 2 ways, the problem has 1 distance and 1 objective term. The library
max-div solves the problem.

In the formulas below, a subset has `n` combinations. Each value of a parameter has 3 numbers:

- **its position `x`**, its rank among the parameter's values, scaled so that the lowest value in the pool is at 0 and
  the highest at 1;
- **its share `m`**, the fraction of the pool's combinations that have this value. An even spread gives the value
  ``n*m`` tuples;
- **its center `u`**, the middle of the value's range. Each value of a parameter has a range as wide as its share, and
  these ranges, in the ascending order of the values, fill [0, 1].

**The distance over all parameters** is the Euclidean distance between the positions of 2 combinations::

    e(i, j) = sqrt( sum over the parameters a of (x_ia - x_ja)^2 )

**The distance along the parameters** is a sum of 1 distance per parameter::

    D(i, j) = sum over the parameters a of k_a(i, j)

    k_a(i, j) = sqrt( t*(1 - t) ),  with t = |u_ia - u_ja|     for 2 different values
    k_a(i, j) = c(m)                                           for 2 combinations with the same value, of share m

- When the 2 ends of [0, 1] are joined into a circle, `t` and ``1 - t`` are the lengths of the 2 arcs between the
  centers, and ``sqrt(t*(1 - t))`` is their geometric mean.
- A circle has no ends and no middle, so the objective favors neither the ends nor the middle of a parameter's range.
- The distance between 2 centers depends on how many combinations have the values in between, not on how many values
  there are. So a value with a small share gets few tuples.
- ``c(m)`` is the mean of ``sqrt(t*(1 - t))`` between 2 uniformly random points in the value's range. If ``c(m)`` were
  0, the values with a large share would get too few tuples.

**The objective** combines the 2 distances::

    maximize G * P^(n/2)

- `G` comes from the distance `e`: each tuple has a distance to its nearest other tuple, and `G` is the geometric mean
  of these distances.
- `P` is the mean of the distance `D` over all pairs of tuples.
- The larger `n` is, the smaller the fraction by which moving 1 tuple changes `P`. The exponent grows with `n` to
  compensate for this smaller fraction.

**The constraints** ask for a subset that uses the values of each parameter. At least 1 tuple should have each of these
values:

- the lowest value in the pool;
- the highest value in the pool;
- each value in between with ``n*m >= 1``.
"""

from dataclasses import dataclass

import numba
import numpy as np
from max_div import Constraint
from max_div.metrics import DistanceMetric, DiversityMetric, HybridDiversityMetric

from .param_tuple_pool import ParamTuplePool

# Where the subset can't meet all constraints, max-div meets those with the larger weight first.
_WEIGHT_OF_END_VALUE = 10.0
_WEIGHT_OF_INNER_VALUE = 1.0


# ==================================================================================================
#  ParamTupleSubsetProblem
# ==================================================================================================
@dataclass(frozen=True, kw_only=True, eq=False)
class ParamTupleSubsetProblem:
    """`ParamTupleSubsetProblem` defines which subset of a pool is best: what max-div maximizes, and its constraints.

    The module docstring gives both distances, the objective and the constraints.

    Attributes:
        pool: The combinations to pick from.
        n_tuples: The number of combinations to pick, at most the number of combinations in the pool.
    """

    pool: ParamTuplePool
    n_tuples: int

    def compute_vectors(self) -> np.ndarray:
        """Return the input vectors of both distances, 1 row per combination of the pool.

        For `d` parameters, a row holds these values, in this order:

        - the `d` positions `x`;
        - the `d` centers `u`;
        - the `d` distances ``c(m)`` to another combination with the same value.
        """
        centers, same_value_distances = np.empty(self.pool.ranks.shape), np.empty(self.pool.ranks.shape)
        for i_column in range(self.pool.ranks.shape[1]):
            ranks = self.pool.ranks[:, i_column]
            share_per_rank = self.pool.compute_share_per_rank(i_column)
            centers[:, i_column] = (np.cumsum(share_per_rank) - share_per_rank / 2)[ranks]
            same_value_distances[:, i_column] = self._compute_same_value_distance(share_per_rank[ranks])
        # max-div computes in float32
        return np.hstack([self.pool.compute_positions(), centers, same_value_distances]).astype(np.float32)

    def distance_metric_over_all_params(self) -> DistanceMetric:
        """Return the distance `e`, which reads the vectors of `compute_vectors`."""
        return DistanceMetric.custom(_distance_over_all_params, label="distance over all parameters")

    def distance_metric_along_params(self) -> DistanceMetric:
        """Return the distance `D`, which reads the vectors of `compute_vectors`."""
        return DistanceMetric.custom(_distance_along_params, label="distance along the parameters")

    def diversity_metric(self) -> HybridDiversityMetric:
        """Return the objective ``G * P^(n/2)``, as a weighted geometric mean of `G` and `P`.

        `G` is computed over the distance metric of the max-div problem, `distance_metric_over_all_params`. max-div
        computes `G` with its own approximate logarithm. With the exact logarithm, whose last bits depend on the
        platform's math library, a solve could pick other combinations on another platform.
        """
        return HybridDiversityMetric.geomean_of(
            DiversityMetric.approx_geomean_separation(),
            DiversityMetric.mean_pairwise_distance().over(self.distance_metric_along_params()),
            weights=(1.0, self.n_tuples / 2),
        )

    def constraints(self) -> list[Constraint]:
        """Return the constraints on the lowest, the highest and the inner values of each parameter.

        max-div can leave a constraint unmet, for example where a recipe asks for few tuples. An unmet constraint is no
        error: it only makes the subset less even.
        """
        constraints = []
        for ranks in self.pool.ranks.T:
            end_ranks = (ranks.min(), ranks.max())
            for rank in np.unique(ranks):
                i_items = np.flatnonzero(ranks == rank).tolist()
                if rank in end_ranks:
                    constraints.append(Constraint(i_items, 1, self.n_tuples, weight=_WEIGHT_OF_END_VALUE))
                elif self.n_tuples * len(i_items) >= len(ranks):
                    constraints.append(Constraint(i_items, 1, self.n_tuples, weight=_WEIGHT_OF_INNER_VALUE))
        return constraints

    # --------------------------------------------------------------------------
    #  Helpers
    # --------------------------------------------------------------------------
    @staticmethod
    def _compute_same_value_distance(shares: np.ndarray) -> np.ndarray:
        """Return ``c(m)`` for each share `m`, in (0, 1).

        ``c(m)`` is the mean of ``sqrt(t*(1 - t))`` over the distance `t` between 2 uniformly random points in a range
        of width `m`::

            c(m) = 2/m^2 * (integral over t from 0 to m of (m - t) * sqrt(t*(1 - t)))

        The code evaluates the closed form of this integral.
        """
        z = 2 * shares - 1
        q = 2 * np.sqrt(shares * (1 - shares))
        integral = (shares - 0.5) * (z * q + np.arcsin(z) + np.pi / 2) / 8 + q**3 / 24
        return 2 / shares**2 * integral


# ==================================================================================================
#  Helpers
# ==================================================================================================
# numba compiles the 2 distances, which max-div calls, so they are module-level functions.


# these flags let the compiler reorder and fuse the additions, which is faster, but the last bits of the distance can
# then differ between platforms
@numba.njit(fastmath={"reassoc", "contract"})
def _distance_over_all_params(a: np.ndarray, b: np.ndarray) -> float:
    """Return the distance `e` between 2 vectors of `ParamTupleSubsetProblem.compute_vectors`."""
    total = 0.0
    for k in range(len(a) // 3):
        total += (a[k] - b[k]) ** 2
    return np.sqrt(total)


@numba.njit
def _distance_along_params(a: np.ndarray, b: np.ndarray) -> float:
    """Return the distance `D` between 2 vectors of `ParamTupleSubsetProblem.compute_vectors`.

    If the 2 vectors have the same value for every parameter, they belong to the same combination, so the distance is 0.
    """
    n_params = len(a) // 3
    total = 0.0
    is_same_combination = True
    for k in range(n_params, 2 * n_params):
        t = abs(a[k] - b[k])
        if t > 0.0:
            total += np.sqrt(t * (1.0 - t))
            is_same_combination = False
        else:
            total += a[k + n_params]
    if is_same_combination:
        return 0.0
    else:
        return total
