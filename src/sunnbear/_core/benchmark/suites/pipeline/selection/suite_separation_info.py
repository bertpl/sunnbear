"""`SuiteSeparationInfo` holds how far each test problem of a set lies from the nearest other one, under 2 distances."""

from dataclasses import asdict, dataclass
from typing import Any, Self

import numpy as np

from .candidate_pool import CandidatePool
from .formula_scaled_l1_distance import FormulaScaledL1Distance


# ==================================================================================================
#  SuiteSeparationInfo
# ==================================================================================================
@dataclass(frozen=True)
class SuiteSeparationInfo:
    """A `SuiteSeparationInfo` holds the separation of each test problem of a suite, and the suite's diversities.

    A test problem's separation is its distance to the nearest other test problem of the suite. The smallest
    separations mark the test problems that lie closest to another one, where replacing a test problem with a
    different candidate raises the suite's diversity the most.

    The 2 distances are the L1 distance between the scaled feature vectors, and the formula-scaled L1 distance of
    `FormulaScaledL1Distance`. The info needs no selection: `from_candidate_pool` computes it for any set of test
    problems.

    Attributes:
        l1_separations: Each test problem's separation under the L1 distance, in the order of the suite.
        formula_scaled_l1_separations: Each test problem's separation under the formula-scaled L1 distance, in the
            order of the suite.
    """

    l1_separations: tuple[float, ...]
    formula_scaled_l1_separations: tuple[float, ...]

    @property
    def l1_diversity(self) -> float:
        """Return the geometric mean of `l1_separations`."""
        return self._compute_geometric_mean(self.l1_separations)

    @property
    def formula_scaled_l1_diversity(self) -> float:
        """Return the geometric mean of `formula_scaled_l1_separations`."""
        return self._compute_geometric_mean(self.formula_scaled_l1_separations)

    def to_json_values(self) -> dict[str, Any]:
        """Return the info as JSON values, 1 key per attribute."""
        return asdict(self)

    # --------------------------------------------------------------------------
    #  Helpers
    # --------------------------------------------------------------------------
    @staticmethod
    def _compute_geometric_mean(separations: tuple[float, ...]) -> float:
        """Return the geometric mean of `separations`, which is 0 when any of them is 0."""
        if min(separations) <= 0.0:
            return 0.0
        else:
            return float(np.exp(np.mean(np.log(separations))))

    # --------------------------------------------------------------------------
    #  Factory methods
    # --------------------------------------------------------------------------
    @classmethod
    def from_candidate_pool(cls, candidate_pool: CandidatePool) -> Self:
        """Return the separations of the candidates of `candidate_pool`, each to the nearest other one of the pool.

        Raises:
            ValueError: If `candidate_pool` holds fewer than 2 candidates, so that none has a nearest other one.
        """
        n_candidates = len(candidate_pool.feature_matrix.problem_ids)
        if n_candidates < 2:
            raise ValueError(f"Separations need 2 or more test problems; the pool holds {n_candidates}.")
        else:
            l1_distances = FormulaScaledL1Distance.compute_l1_distances(candidate_pool, candidate_pool)
            # The L1 distances are computed once, for both separations.
            formula_scaled_l1_distances = l1_distances * FormulaScaledL1Distance.compute_formula_scale_factors(
                candidate_pool, candidate_pool
            )
            # A test problem's distance to itself is 0, and must not count as its separation.
            np.fill_diagonal(l1_distances, np.inf)
            np.fill_diagonal(formula_scaled_l1_distances, np.inf)
            return cls(
                l1_separations=tuple(l1_distances.min(axis=1).tolist()),
                formula_scaled_l1_separations=tuple(formula_scaled_l1_distances.min(axis=1).tolist()),
            )

    @classmethod
    def from_json_values(cls, json_values: dict[str, Any]) -> Self:
        """Return the info that the output of `to_json_values` holds."""
        return cls(
            l1_separations=tuple(json_values["l1_separations"]),
            formula_scaled_l1_separations=tuple(json_values["formula_scaled_l1_separations"]),
        )
