"""`CharacterizationSettings` sets how much work goes into the candidates' feature vectors."""

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any, Self

from sunnbear._core.benchmark.mc_tuples import MCTuplesSize
from sunnbear._core.benchmark.suites.pipeline.snuffled_analysis import SnuffledAnalysisBudget


# ==================================================================================================
#  CharacterizationSettings
# ==================================================================================================
@dataclass(frozen=True, kw_only=True)
class CharacterizationSettings:
    """`CharacterizationSettings` sets how much work goes into a feature vector: its solves and its snuffled analyses.

    The settings change only how accurately the features are measured, never which features a vector holds.

    Attributes:
        solver_mc_size: The size of the Monte Carlo tuple set for the solves of the core solver configs.
        snuffled_mc_size: The size of the Monte Carlo tuple set for snuffled's analyses, 1 analysis per tuple.
        snuffled_budget: The budget of each snuffled analysis.
    """

    solver_mc_size: MCTuplesSize
    snuffled_mc_size: MCTuplesSize
    snuffled_budget: SnuffledAnalysisBudget

    def to_json_values(self) -> dict[str, int | str]:
        """Return the settings as JSON values: each tuple set size as a number, and the budget by its name."""
        return {
            "solver_mc_size": int(self.solver_mc_size),
            "snuffled_mc_size": int(self.snuffled_mc_size),
            "snuffled_budget": self.snuffled_budget.name,
        }

    # --------------------------------------------------------------------------
    #  Factory methods
    # --------------------------------------------------------------------------
    @classmethod
    def from_json_values(cls, json_values: Mapping[str, Any]) -> Self:
        """Return the settings rebuilt from the JSON values of `to_json_values`.

        Raises:
            ValueError: If a size is not 1 of `MCTuplesSize`.
            KeyError: If a value is missing, or the budget is not 1 of `SnuffledAnalysisBudget`.
        """
        return cls(
            solver_mc_size=MCTuplesSize(json_values["solver_mc_size"]),
            snuffled_mc_size=MCTuplesSize(json_values["snuffled_mc_size"]),
            snuffled_budget=SnuffledAnalysisBudget[json_values["snuffled_budget"]],
        )
