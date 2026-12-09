"""`EdiBinMapping` gives the EDI bins of a pipeline run's benchmark suites, for every suite size.

The mapping takes a coordinate x from 0 to 1 to an empirical difficulty index (EDI). A suite of size N splits the
range of x into N equal bins, and the mapping turns each bin's bounds in x into bounds of the EDI.

Each difficulty tier takes a quarter of the range of x, in the order of `DifficultyTier`, so each tier holds a quarter
of a suite's bins. The mapping's lower and upper ends are its EDIs at x = 0 and x = 1.

With y = ln(EDI), the mapping is:

- **in tiers B and C** (x from 0.25 to 0.75): the line through the EDI bound of A with B and that of C with D, so
  every bin of B and C spans the same ratio of EDIs;
- **in tier A** (x below 0.25): that line plus `k_a*(x - 0.25)^2`, with `k_a` set so that x = 0 gives the mapping's
  lower end;
- **in tier D** (x above 0.75): that line plus `k_d*(x - 0.75)^2`, with `k_d` set so that x = 1 gives the mapping's
  upper end.

The quadratic terms and their slopes are 0 at x = 0.25 and x = 0.75, so there the EDI and the slope of y equal those of
the line, and the width of the bins changes gradually from tier to tier.

`EdiBinMapping.from_edis` sets the mapping's 2 ends to the smallest and the largest EDI of all candidates of the run,
so that the bins of A and D cover every candidate and nothing beyond them.

y only increases with x while the lower end stays below a limit and the upper end stays above another limit;
`EdiBinMapping.from_edis` describes how it keeps both ends within their limits.
"""

from dataclasses import asdict, dataclass
from typing import Any, Self

import numpy as np

from .difficulty_tier import DifficultyTier

# Each difficulty tier takes this share of the range of x, and so of a suite's bins.
_TIER_SHARE = 1 / len(DifficultyTier)


# ==================================================================================================
#  EdiBinMapping
# ==================================================================================================
@dataclass(frozen=True)
class EdiBinMapping:
    """An `EdiBinMapping` maps x in [0, 1] to the EDI, and gives the bin edges of a suite of a given size.

    The suite's size must split evenly over the difficulty tiers.

    Attributes:
        edi_lower_end: The EDI at x = 0, the lower bound of tier A's first bin.
        edi_upper_end: The EDI at x = 1, the upper bound of tier D's last bin.
        n_bisection_fevals: The `n_bisection_fevals` of the solves that gave the EDIs; the tiers' EDI ranges are set
            relative to it.
    """

    edi_lower_end: float
    edi_upper_end: float
    n_bisection_fevals: int

    # --------------------------------------------------------------------------
    #  Main API
    # --------------------------------------------------------------------------
    def compute_bin_edges(self, suite_size: int) -> np.ndarray:
        """Return the `suite_size + 1` EDI bounds of the bins of a suite of `suite_size`, in increasing order.

        Bin `i` spans the EDIs from edge `i`, included, to edge `i + 1`, excluded. The edges between 2 tiers are the
        exact bounds of `DifficultyTier.edi_range`, so every bin lies within 1 tier.

        Raises:
            ValueError: If `suite_size` is not a multiple of the number of difficulty tiers.
        """
        n_tier_bins = self.n_bins_per_tier(suite_size)
        edges = np.exp(self._compute_ln_edi(np.linspace(0.0, 1.0, suite_size + 1)))
        edges[0], edges[-1] = self.edi_lower_end, self.edi_upper_end
        for tier_index, tier in enumerate(list(DifficultyTier)[:-1]):
            edges[(tier_index + 1) * n_tier_bins] = tier.edi_range(self.n_bisection_fevals)[1]
        return edges

    def compute_bin_indices(self, edis: np.ndarray, *, suite_size: int) -> np.ndarray:
        """Return the index of the bin of each EDI of `edis`, among the bins of a suite of `suite_size`.

        An EDI below the mapping's lower end falls in the first bin, and one at or above its upper end in the last.

        Raises:
            ValueError: If `suite_size` is not a multiple of the number of difficulty tiers.
        """
        edges = self.compute_bin_edges(suite_size)
        return np.clip(np.searchsorted(edges, edis, side="right") - 1, 0, suite_size - 1)

    @staticmethod
    def n_bins_per_tier(suite_size: int) -> int:
        """Return the number of bins of each difficulty tier in a suite of `suite_size`: a quarter of its bins.

        Raises:
            ValueError: If `suite_size` is not a multiple of the number of difficulty tiers.
        """
        n_tier_bins, remainder = divmod(suite_size, len(DifficultyTier))
        if remainder:
            raise ValueError(
                f"A suite of {suite_size} test problems cannot give each of the {len(DifficultyTier)} difficulty tiers "
                "the same number of bins."
            )
        else:
            return n_tier_bins

    def to_json_values(self) -> dict[str, Any]:
        """Return the mapping as JSON values, 1 key per attribute."""
        return asdict(self)

    # --------------------------------------------------------------------------
    #  Helpers
    # --------------------------------------------------------------------------
    def _compute_ln_edi(self, x: np.ndarray) -> np.ndarray:
        """Return ln(EDI) at each value of `x`, by the mapping that the module describes."""
        ln_edi_at_a_b_bound, slope = self._compute_b_c_line(self.n_bisection_fevals)
        ln_edi_on_line = ln_edi_at_a_b_bound + slope * (x - _TIER_SHARE)
        # Each quadratic coefficient makes the EDI at its tier's outer end equal to the mapping's end; that outer end
        # lies `_TIER_SHARE` in x from the tier's bound with B or C.
        k_a = (np.log(self.edi_lower_end) - (ln_edi_at_a_b_bound - slope * _TIER_SHARE)) / _TIER_SHARE**2
        k_d = (np.log(self.edi_upper_end) - (ln_edi_at_a_b_bound + slope * 3 * _TIER_SHARE)) / _TIER_SHARE**2
        ln_edi_in_a = ln_edi_on_line + k_a * (x - _TIER_SHARE) ** 2
        ln_edi_in_d = ln_edi_on_line + k_d * (x - (1 - _TIER_SHARE)) ** 2
        return np.where(x < _TIER_SHARE, ln_edi_in_a, np.where(x > 1 - _TIER_SHARE, ln_edi_in_d, ln_edi_on_line))

    @staticmethod
    def _compute_b_c_line(n_bisection_fevals: int) -> tuple[float, float]:
        """Return the line of tiers B and C in ln(EDI): its value at the bound of A with B, and its slope in x.

        The line runs through the bound of A with B at x = 0.25 and the bound of C with D at x = 0.75. B and C span the
        same ratio of EDIs, so the line also passes through their common bound at x = 0.5.
        """
        ln_edi_at_a_b_bound = np.log(DifficultyTier.A.edi_range(n_bisection_fevals)[1])
        ln_edi_at_c_d_bound = np.log(DifficultyTier.C.edi_range(n_bisection_fevals)[1])
        return float(ln_edi_at_a_b_bound), float((ln_edi_at_c_d_bound - ln_edi_at_a_b_bound) / (2 * _TIER_SHARE))

    # --------------------------------------------------------------------------
    #  Factory methods
    # --------------------------------------------------------------------------
    @classmethod
    def from_edis(cls, edis: np.ndarray, *, n_bisection_fevals: int) -> Self:
        """Return the mapping whose ends are the smallest and the largest EDI of `edis`, each within its limit.

        ln(EDI) only increases with x while the slope of the mapping stays positive at both ends. The slope stays
        positive at both ends while the 2 conditions below hold, where `slope` is the slope in ln(EDI) of the line of
        tiers B and C, and the line's EDIs at x = 0 and x = 1 are those of that line extended beyond B and C:

        - the lower end lies below the line's EDI at x = 0 times `exp(slope/8)`;
        - the upper end lies above the line's EDI at x = 1 divided by `exp(slope/8)`.

        An end beyond its limit is set to the limit: the pool then holds no candidate near that end, and the bins
        there stay without candidates.

        Args:
            edis: The EDIs of all candidates of the run; at least 1.
            n_bisection_fevals: The `n_bisection_fevals` of the solves that gave the EDIs.
        """
        ln_edi_at_a_b_bound, slope = cls._compute_b_c_line(n_bisection_fevals)
        largest_lower_end = np.exp(ln_edi_at_a_b_bound - slope * _TIER_SHARE + slope / 8)
        smallest_upper_end = np.exp(ln_edi_at_a_b_bound + slope * 3 * _TIER_SHARE - slope / 8)
        return cls(
            edi_lower_end=float(min(np.min(edis), largest_lower_end)),
            edi_upper_end=float(max(np.max(edis), smallest_upper_end)),
            n_bisection_fevals=n_bisection_fevals,
        )

    @classmethod
    def from_json_values(cls, json_values: dict[str, Any]) -> Self:
        """Return the mapping that the output of `to_json_values` holds."""
        return cls(**json_values)
